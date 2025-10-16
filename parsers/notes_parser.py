"""Notes parser module to structure freeform notes."""
import re
import logging
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class NotesParser:
    """Parser to structure freeform notes into organized format."""
    
    def __init__(self):
        """Initialize notes parser."""
        pass
    
    def parse_note_file(self, filepath: Path) -> List[Dict[str, str]]:
        """Parse a note file and extract structured information.
        
        Args:
            filepath: Path to note file
            
        Returns:
            List of structured notes
        """
        notes = []
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Split by common note delimiters (markdown headers, blank lines, etc.)
            sections = self._split_into_sections(content)
            
            for section in sections:
                if not section.strip():
                    continue
                
                note = self._extract_note_structure(section, str(filepath))
                if note:
                    notes.append(note)
            
            logger.info(f"Extracted {len(notes)} notes from {filepath}")
        except Exception as e:
            logger.error(f"Error parsing note file {filepath}: {e}")
        
        return notes
    
    def _split_into_sections(self, content: str) -> List[str]:
        """Split content into logical sections.
        
        Args:
            content: Full file content
            
        Returns:
            List of content sections
        """
        # Split by markdown headers (# or ##)
        sections = re.split(r'\n(?=#{1,2}\s)', content)
        
        # If no headers, split by double newlines
        if len(sections) == 1:
            sections = re.split(r'\n\s*\n', content)
        
        return [s.strip() for s in sections if s.strip()]
    
    def _extract_note_structure(self, section: str, source_file: str) -> Optional[Dict[str, str]]:
        """Extract structured information from a note section.
        
        Args:
            section: Section of text
            source_file: Source file path
            
        Returns:
            Dictionary with topic, summary, keywords, source_file, and content
        """
        lines = section.split('\n')
        
        # Extract topic (first line or header)
        topic = self._extract_topic(lines)
        if not topic:
            return None
        
        # Extract summary (first paragraph or significant content)
        summary = self._extract_summary(lines)
        
        # Extract keywords
        keywords = self._extract_keywords(section)
        
        return {
            'topic': topic,
            'summary': summary,
            'keywords': keywords,
            'source_file': source_file,
            'content': section
        }
    
    def _extract_topic(self, lines: List[str]) -> str:
        """Extract topic from lines.
        
        Args:
            lines: Lines of text
            
        Returns:
            Topic string
        """
        if not lines:
            return ''
        
        # First line, removing markdown formatting
        topic = lines[0].strip()
        topic = re.sub(r'^#+\s*', '', topic)  # Remove markdown headers
        topic = re.sub(r'\*\*(.+?)\*\*', r'\1', topic)  # Remove bold
        topic = re.sub(r'\*(.+?)\*', r'\1', topic)  # Remove italic
        
        # Limit length
        return topic[:200] if topic else 'Untitled Note'
    
    def _extract_summary(self, lines: List[str]) -> str:
        """Extract summary from lines.
        
        Args:
            lines: Lines of text
            
        Returns:
            Summary string
        """
        # Skip the first line (topic) and find first substantial paragraph
        content_lines = []
        for i, line in enumerate(lines[1:], 1):
            line = line.strip()
            if line and not line.startswith('#'):
                content_lines.append(line)
                # Get first few lines as summary
                if len(' '.join(content_lines)) > 200:
                    break
        
        summary = ' '.join(content_lines)
        return summary[:500] if summary else ''
    
    def _extract_keywords(self, content: str) -> str:
        """Extract keywords from content.
        
        Args:
            content: Full content text
            
        Returns:
            Comma-separated keywords
        """
        # Simple keyword extraction - can be enhanced with NLP
        keywords = []
        
        # Look for common patterns
        # 1. Words in bold or italic
        bold_words = re.findall(r'\*\*(.+?)\*\*', content)
        italic_words = re.findall(r'\*(.+?)\*', content)
        
        keywords.extend(bold_words)
        keywords.extend(italic_words)
        
        # 2. Capitalized words (potential topics/names)
        capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', content)
        keywords.extend(capitalized[:5])  # Limit to first 5
        
        # 3. Common programming terms
        tech_terms = re.findall(
            r'\b(?:API|SDK|GitHub|Python|JavaScript|TypeScript|React|Vue|Angular|Node|Django|Flask|Docker|Kubernetes|AWS|Azure|GCP)\b',
            content,
            re.IGNORECASE
        )
        keywords.extend(tech_terms)
        
        # Deduplicate and clean
        unique_keywords = []
        seen = set()
        for kw in keywords:
            kw_clean = kw.strip().lower()
            if kw_clean and kw_clean not in seen and len(kw_clean) > 2:
                unique_keywords.append(kw.strip())
                seen.add(kw_clean)
        
        return ', '.join(unique_keywords[:10])  # Limit to 10 keywords
    
    def parse_multiple_files(self, filepaths: List[Path]) -> List[Dict[str, str]]:
        """Parse multiple note files.
        
        Args:
            filepaths: List of file paths to parse
            
        Returns:
            List of all structured notes
        """
        all_notes = []
        
        for filepath in filepaths:
            notes = self.parse_note_file(filepath)
            all_notes.extend(notes)
        
        logger.info(f"Total notes extracted: {len(all_notes)}")
        return all_notes
