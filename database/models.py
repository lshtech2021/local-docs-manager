"""Database models for the Local Docs Manager application."""
import sqlite3
from datetime import datetime
from typing import Dict, Any, Optional


class Repository:
    """Model representing a GitHub repository."""
    
    def __init__(
        self,
        repo_id: Optional[int] = None,
        url: str = '',
        name: str = '',
        description: str = '',
        topics: str = '',
        stars: int = 0,
        language: str = '',
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None
    ):
        self.repo_id = repo_id
        self.url = url
        self.name = name
        self.description = description
        self.topics = topics
        self.stars = stars
        self.language = language
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert repository to dictionary."""
        return {
            'repo_id': self.repo_id,
            'url': self.url,
            'name': self.name,
            'description': self.description,
            'topics': self.topics,
            'stars': self.stars,
            'language': self.language,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def from_row(row: sqlite3.Row) -> 'Repository':
        """Create Repository from database row."""
        return Repository(
            repo_id=row['repo_id'],
            url=row['url'],
            name=row['name'],
            description=row['description'],
            topics=row['topics'],
            stars=row['stars'],
            language=row['language'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )


class Note:
    """Model representing a structured note."""
    
    def __init__(
        self,
        note_id: Optional[int] = None,
        topic: str = '',
        summary: str = '',
        keywords: str = '',
        source_file: str = '',
        content: str = '',
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None
    ):
        self.note_id = note_id
        self.topic = topic
        self.summary = summary
        self.keywords = keywords
        self.source_file = source_file
        self.content = content
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert note to dictionary."""
        return {
            'note_id': self.note_id,
            'topic': self.topic,
            'summary': self.summary,
            'keywords': self.keywords,
            'source_file': self.source_file,
            'content': self.content,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def from_row(row: sqlite3.Row) -> 'Note':
        """Create Note from database row."""
        return Note(
            note_id=row['note_id'],
            topic=row['topic'],
            summary=row['summary'],
            keywords=row['keywords'],
            source_file=row['source_file'],
            content=row['content'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )


class File:
    """Model representing a parsed file."""
    
    def __init__(
        self,
        file_id: Optional[int] = None,
        filepath: str = '',
        file_type: str = '',
        status: str = 'pending',
        error_message: str = '',
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None
    ):
        self.file_id = file_id
        self.filepath = filepath
        self.file_type = file_type
        self.status = status
        self.error_message = error_message
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert file to dictionary."""
        return {
            'file_id': self.file_id,
            'filepath': self.filepath,
            'file_type': self.file_type,
            'status': self.status,
            'error_message': self.error_message,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def from_row(row: sqlite3.Row) -> 'File':
        """Create File from database row."""
        return File(
            file_id=row['file_id'],
            filepath=row['filepath'],
            file_type=row['file_type'],
            status=row['status'],
            error_message=row['error_message'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
