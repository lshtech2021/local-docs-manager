"""File parser module to scan and parse .txt and .md files."""
import re
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class FileParser:
    """Parser to scan and extract GitHub repository URLs from files."""
    
    # GitHub URL patterns
    GITHUB_URL_PATTERNS = [
        r'https?://github\.com/[\w\-]+/[\w\-\.]+',
        r'github\.com/[\w\-]+/[\w\-\.]+',
        r'git@github\.com:[\w\-]+/[\w\-\.]+\.git'
    ]
    
    def __init__(self):
        """Initialize file parser."""
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.GITHUB_URL_PATTERNS]
    
    def scan_directory(self, directory: Path, extensions: List[str] = None) -> List[Path]:
        """Scan directory for files with specific extensions.
        
        Args:
            directory: Path to directory to scan
            extensions: List of file extensions to include (default: ['txt', 'md'])
            
        Returns:
            List of file paths
        """
        if extensions is None:
            extensions = ['txt', 'md']
        
        files = []
        try:
            for ext in extensions:
                files.extend(directory.rglob(f'*.{ext}'))
            logger.info(f"Found {len(files)} files in {directory}")
        except Exception as e:
            logger.error(f"Error scanning directory {directory}: {e}")
        
        return files
    
    def parse_file(self, filepath: Path) -> Dict[str, List[Dict[str, str]]]:
        """Parse a file to extract GitHub URLs and context.
        
        Args:
            filepath: Path to file to parse
            
        Returns:
            Dictionary with 'repositories' list containing URL and description
        """
        repositories = []
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')
                
                for i, line in enumerate(lines):
                    # Find all GitHub URLs in the line
                    for pattern in self.compiled_patterns:
                        matches = pattern.finditer(line)
                        
                        for match in matches:
                            url = match.group(0)
                            # Normalize URL
                            url = self._normalize_url(url)
                            
                            # Extract description/title (look at surrounding lines)
                            description = self._extract_description(lines, i)
                            
                            repositories.append({
                                'url': url,
                                'description': description,
                                'source_file': str(filepath)
                            })
            
            logger.info(f"Extracted {len(repositories)} repositories from {filepath}")
        except Exception as e:
            logger.error(f"Error parsing file {filepath}: {e}")
        
        return {'repositories': repositories}
    
    def _normalize_url(self, url: str) -> str:
        """Normalize GitHub URL to standard HTTPS format.
        
        Args:
            url: Raw URL from text
            
        Returns:
            Normalized HTTPS URL
        """
        # Remove .git extension
        url = url.rstrip('.git')
        
        # Convert SSH to HTTPS
        if url.startswith('git@github.com:'):
            url = url.replace('git@github.com:', 'https://github.com/')
        
        # Ensure https://
        if not url.startswith('http'):
            url = 'https://' + url
        
        return url
    
    def _extract_description(self, lines: List[str], current_line: int) -> str:
        """Extract description/title from surrounding lines.
        
        Args:
            lines: All lines in the file
            current_line: Index of current line with URL
            
        Returns:
            Extracted description or empty string
        """
        description = ''
        
        # Look at current line first (might have text before/after URL)
        current = lines[current_line].strip()
        # Remove the URL from the line
        for pattern in self.compiled_patterns:
            current = pattern.sub('', current)
        current = current.strip(' -:•*')
        
        if current and len(current) > 3:
            description = current
        
        # If no description on current line, look at previous lines
        if not description and current_line > 0:
            prev_line = lines[current_line - 1].strip()
            # Check if previous line looks like a header or title
            if prev_line and not any(pattern.search(prev_line) for pattern in self.compiled_patterns):
                # Remove markdown headers
                prev_line = re.sub(r'^#+\s*', '', prev_line)
                prev_line = prev_line.strip(' -:•*')
                if len(prev_line) > 3:
                    description = prev_line
        
        return description[:500]  # Limit description length
    
    def parse_multiple_files(self, filepaths: List[Path]) -> List[Dict[str, any]]:
        """Parse multiple files and aggregate results.
        
        Args:
            filepaths: List of file paths to parse
            
        Returns:
            List of all extracted repositories
        """
        all_repositories = []
        
        for filepath in filepaths:
            result = self.parse_file(filepath)
            all_repositories.extend(result['repositories'])
        
        # Deduplicate by URL
        unique_repos = {}
        for repo in all_repositories:
            url = repo['url']
            if url not in unique_repos:
                unique_repos[url] = repo
            elif not unique_repos[url]['description'] and repo['description']:
                # Update if we found a description
                unique_repos[url] = repo
        
        logger.info(f"Total unique repositories found: {len(unique_repos)}")
        return list(unique_repos.values())
