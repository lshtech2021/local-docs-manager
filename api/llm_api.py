"""LLM API integration module using OpenAI."""
import logging
from typing import Optional, List, Dict, Any

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

import config

logger = logging.getLogger(__name__)


class LLMApi:
    """LLM API client for summarization and keyword extraction."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize LLM API client.
        
        Args:
            api_key: OpenAI API key (optional)
        """
        self.api_key = api_key or config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
        self.client = None
        
        if not OPENAI_AVAILABLE:
            logger.warning("OpenAI library not available. LLM features will be disabled.")
            return
        
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("LLM API client initialized")
            except Exception as e:
                logger.error(f"Error initializing OpenAI client: {e}")
        else:
            logger.warning("No OpenAI API key provided. LLM features will be disabled.")
    
    def is_available(self) -> bool:
        """Check if LLM API is available.
        
        Returns:
            True if LLM API is configured and available
        """
        return self.client is not None
    
    def summarize_repository(self, repo_data: Dict[str, Any]) -> Optional[str]:
        """Summarize repository information.
        
        Args:
            repo_data: Repository metadata dictionary
            
        Returns:
            Summary text or None on error
        """
        if not self.is_available():
            return None
        
        try:
            prompt = f"""Provide a brief, technical summary (2-3 sentences) of this GitHub repository:

Repository: {repo_data.get('name', 'Unknown')}
Description: {repo_data.get('description', 'No description')}
Language: {repo_data.get('language', 'Unknown')}
Topics: {repo_data.get('topics', 'None')}

Summary:"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical documentation assistant that provides concise, accurate summaries."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            summary = response.choices[0].message.content.strip()
            logger.info(f"Generated summary for {repo_data.get('name', 'repository')}")
            return summary
        
        except Exception as e:
            logger.error(f"Error generating repository summary: {e}")
            return None
    
    def extract_keywords(self, content: str, max_keywords: int = 10) -> Optional[str]:
        """Extract keywords from content.
        
        Args:
            content: Text content to analyze
            max_keywords: Maximum number of keywords to extract
            
        Returns:
            Comma-separated keywords or None on error
        """
        if not self.is_available():
            return None
        
        try:
            # Truncate content if too long
            content_preview = content[:2000]
            
            prompt = f"""Extract the {max_keywords} most important keywords or key phrases from this text.
Return only the keywords separated by commas, without any explanation.

Text:
{content_preview}

Keywords:"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a keyword extraction assistant. Return only keywords separated by commas."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.5
            )
            
            keywords = response.choices[0].message.content.strip()
            logger.info(f"Extracted keywords from content")
            return keywords
        
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return None
    
    def categorize_content(self, content: str) -> Optional[str]:
        """Categorize content into a topic.
        
        Args:
            content: Text content to categorize
            
        Returns:
            Category/topic or None on error
        """
        if not self.is_available():
            return None
        
        try:
            # Truncate content if too long
            content_preview = content[:1500]
            
            prompt = f"""Categorize this text into a single, concise topic or category (1-3 words).
Examples: "Web Development", "Machine Learning", "DevOps", "Mobile Development", etc.

Text:
{content_preview}

Category:"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a content categorization assistant. Return only the category name."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=20,
                temperature=0.3
            )
            
            category = response.choices[0].message.content.strip()
            logger.info(f"Categorized content as: {category}")
            return category
        
        except Exception as e:
            logger.error(f"Error categorizing content: {e}")
            return None
    
    def enhance_note(self, note_data: Dict[str, str]) -> Dict[str, str]:
        """Enhance note data with LLM-generated improvements.
        
        Args:
            note_data: Note dictionary with topic, summary, keywords, content
            
        Returns:
            Enhanced note dictionary
        """
        if not self.is_available():
            return note_data
        
        enhanced = note_data.copy()
        
        # Extract keywords if not present or enhance existing
        if not enhanced.get('keywords') or enhanced['keywords'] == '':
            keywords = self.extract_keywords(enhanced.get('content', ''))
            if keywords:
                enhanced['keywords'] = keywords
        
        # Categorize if topic is generic
        if not enhanced.get('topic') or enhanced['topic'] == 'Untitled Note':
            category = self.categorize_content(enhanced.get('content', ''))
            if category:
                enhanced['topic'] = category
        
        # Enhance summary if empty
        if not enhanced.get('summary') and enhanced.get('content'):
            # Use content as basis for summary
            content_preview = enhanced['content'][:500]
            enhanced['summary'] = content_preview
        
        return enhanced
