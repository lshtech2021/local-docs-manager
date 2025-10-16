"""GitHub API integration module."""
import re
import time
import logging
import requests
from typing import Dict, Optional, Any
from datetime import datetime, timedelta

import config

logger = logging.getLogger(__name__)


class GitHubAPI:
    """GitHub API client with rate limiting and error handling."""
    
    def __init__(self, token: Optional[str] = None):
        """Initialize GitHub API client.
        
        Args:
            token: GitHub personal access token (optional)
        """
        self.token = token or config.GITHUB_TOKEN
        self.base_url = config.GITHUB_API_BASE_URL
        self.session = requests.Session()
        
        # Set up headers
        self.session.headers.update({
            'Accept': 'application/vnd.github.v3+json'
        })
        
        if self.token:
            self.session.headers.update({
                'Authorization': f'token {self.token}'
            })
        
        # Rate limiting
        self.rate_limit_remaining = None
        self.rate_limit_reset = None
    
    def _check_rate_limit(self) -> None:
        """Check and handle rate limiting."""
        if self.rate_limit_remaining is not None and self.rate_limit_remaining < 5:
            if self.rate_limit_reset:
                wait_time = (self.rate_limit_reset - datetime.now()).total_seconds()
                if wait_time > 0:
                    logger.warning(f"Rate limit approaching. Waiting {wait_time:.0f} seconds...")
                    time.sleep(wait_time + 1)
    
    def _update_rate_limit(self, response: requests.Response) -> None:
        """Update rate limit information from response headers.
        
        Args:
            response: HTTP response object
        """
        if 'X-RateLimit-Remaining' in response.headers:
            self.rate_limit_remaining = int(response.headers['X-RateLimit-Remaining'])
        
        if 'X-RateLimit-Reset' in response.headers:
            reset_timestamp = int(response.headers['X-RateLimit-Reset'])
            self.rate_limit_reset = datetime.fromtimestamp(reset_timestamp)
    
    def _parse_repo_url(self, url: str) -> Optional[Dict[str, str]]:
        """Parse GitHub repository URL to extract owner and repo name.
        
        Args:
            url: GitHub repository URL
            
        Returns:
            Dictionary with 'owner' and 'repo' or None if invalid
        """
        # Pattern: https://github.com/owner/repo
        pattern = r'github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$'
        match = re.search(pattern, url)
        
        if match:
            return {
                'owner': match.group(1),
                'repo': match.group(2)
            }
        return None
    
    def fetch_repository_metadata(self, url: str) -> Optional[Dict[str, Any]]:
        """Fetch repository metadata from GitHub API.
        
        Args:
            url: GitHub repository URL
            
        Returns:
            Dictionary with repository metadata or None on error
        """
        parsed = self._parse_repo_url(url)
        if not parsed:
            logger.warning(f"Invalid GitHub URL: {url}")
            return None
        
        owner = parsed['owner']
        repo = parsed['repo']
        
        self._check_rate_limit()
        
        try:
            api_url = f"{self.base_url}/repos/{owner}/{repo}"
            response = self.session.get(api_url, timeout=10)
            
            self._update_rate_limit(response)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract relevant metadata
                metadata = {
                    'url': url,
                    'name': data.get('full_name', f"{owner}/{repo}"),
                    'description': data.get('description', ''),
                    'topics': ', '.join(data.get('topics', [])),
                    'stars': data.get('stargazers_count', 0),
                    'language': data.get('language', ''),
                    'homepage': data.get('homepage', ''),
                    'fork': data.get('fork', False),
                    'archived': data.get('archived', False),
                    'created_at': data.get('created_at', ''),
                    'updated_at': data.get('updated_at', ''),
                    'pushed_at': data.get('pushed_at', ''),
                }
                
                logger.info(f"Fetched metadata for {owner}/{repo}")
                return metadata
            
            elif response.status_code == 404:
                logger.warning(f"Repository not found: {owner}/{repo}")
                return None
            
            elif response.status_code == 403:
                logger.error("Rate limit exceeded or access forbidden")
                return None
            
            else:
                logger.error(f"GitHub API error {response.status_code}: {response.text}")
                return None
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching repository {url}: {e}")
            return None
    
    def fetch_multiple_repositories(
        self, 
        urls: list, 
        delay: float = 0.5
    ) -> Dict[str, Optional[Dict[str, Any]]]:
        """Fetch metadata for multiple repositories.
        
        Args:
            urls: List of GitHub repository URLs
            delay: Delay between requests in seconds
            
        Returns:
            Dictionary mapping URLs to their metadata
        """
        results = {}
        
        for i, url in enumerate(urls):
            logger.info(f"Fetching {i+1}/{len(urls)}: {url}")
            metadata = self.fetch_repository_metadata(url)
            results[url] = metadata
            
            # Add delay to avoid rate limiting
            if i < len(urls) - 1:
                time.sleep(delay)
        
        return results
    
    def get_rate_limit_status(self) -> Dict[str, Any]:
        """Get current rate limit status.
        
        Returns:
            Dictionary with rate limit information
        """
        try:
            response = self.session.get(f"{self.base_url}/rate_limit", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'core': data['resources']['core'],
                    'search': data['resources']['search'],
                }
            else:
                return {}
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching rate limit status: {e}")
            return {}
