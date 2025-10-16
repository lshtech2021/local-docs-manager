"""Database manager for the Local Docs Manager application."""
import sqlite3
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime

from database.models import Repository, Note, File

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database operations."""
    
    def __init__(self, db_path: str):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self._initialize_db()
    
    def _initialize_db(self) -> None:
        """Create database tables if they don't exist."""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            cursor = self.conn.cursor()
            
            # Create repositories table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS repositories (
                    repo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    topics TEXT,
                    stars INTEGER DEFAULT 0,
                    language TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Create notes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    summary TEXT,
                    keywords TEXT,
                    source_file TEXT NOT NULL,
                    content TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Create files table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filepath TEXT UNIQUE NOT NULL,
                    file_type TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    error_message TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_repos_name ON repositories(name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_topic ON notes(topic)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_status ON files(status)")
            
            self.conn.commit()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    # Repository operations
    def add_repository(self, repo: Repository) -> int:
        """Add a repository to the database.
        
        Args:
            repo: Repository object to add
            
        Returns:
            ID of the added repository
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO repositories 
                (url, name, description, topics, stars, language, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                repo.url, repo.name, repo.description, repo.topics,
                repo.stars, repo.language, repo.created_at, repo.updated_at
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Error adding repository: {e}")
            raise
    
    def get_repository_by_url(self, url: str) -> Optional[Repository]:
        """Get repository by URL.
        
        Args:
            url: Repository URL
            
        Returns:
            Repository object or None if not found
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM repositories WHERE url = ?", (url,))
            row = cursor.fetchone()
            return Repository.from_row(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Error fetching repository: {e}")
            return None
    
    def search_repositories(
        self, 
        keyword: Optional[str] = None, 
        topic: Optional[str] = None,
        language: Optional[str] = None
    ) -> List[Repository]:
        """Search repositories by keyword, topic, or language.
        
        Args:
            keyword: Search keyword
            topic: Filter by topic
            language: Filter by language
            
        Returns:
            List of matching repositories
        """
        try:
            cursor = self.conn.cursor()
            query = "SELECT * FROM repositories WHERE 1=1"
            params = []
            
            if keyword:
                query += " AND (name LIKE ? OR description LIKE ?)"
                params.extend([f"%{keyword}%", f"%{keyword}%"])
            
            if topic:
                query += " AND topics LIKE ?"
                params.append(f"%{topic}%")
            
            if language:
                query += " AND language = ?"
                params.append(language)
            
            query += " ORDER BY stars DESC"
            
            cursor.execute(query, params)
            return [Repository.from_row(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error searching repositories: {e}")
            return []
    
    def get_all_repositories(self, limit: int = 100) -> List[Repository]:
        """Get all repositories.
        
        Args:
            limit: Maximum number of repositories to return
            
        Returns:
            List of repositories
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM repositories ORDER BY stars DESC LIMIT ?", (limit,))
            return [Repository.from_row(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error fetching repositories: {e}")
            return []
    
    # Note operations
    def add_note(self, note: Note) -> int:
        """Add a note to the database.
        
        Args:
            note: Note object to add
            
        Returns:
            ID of the added note
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO notes 
                (topic, summary, keywords, source_file, content, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                note.topic, note.summary, note.keywords, note.source_file,
                note.content, note.created_at, note.updated_at
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Error adding note: {e}")
            raise
    
    def search_notes(
        self, 
        keyword: Optional[str] = None,
        topic: Optional[str] = None
    ) -> List[Note]:
        """Search notes by keyword or topic.
        
        Args:
            keyword: Search keyword
            topic: Filter by topic
            
        Returns:
            List of matching notes
        """
        try:
            cursor = self.conn.cursor()
            query = "SELECT * FROM notes WHERE 1=1"
            params = []
            
            if keyword:
                query += " AND (topic LIKE ? OR summary LIKE ? OR keywords LIKE ? OR content LIKE ?)"
                params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])
            
            if topic:
                query += " AND topic LIKE ?"
                params.append(f"%{topic}%")
            
            query += " ORDER BY created_at DESC"
            
            cursor.execute(query, params)
            return [Note.from_row(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error searching notes: {e}")
            return []
    
    def get_all_notes(self, limit: int = 100) -> List[Note]:
        """Get all notes.
        
        Args:
            limit: Maximum number of notes to return
            
        Returns:
            List of notes
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM notes ORDER BY created_at DESC LIMIT ?", (limit,))
            return [Note.from_row(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error fetching notes: {e}")
            return []
    
    # File operations
    def add_file(self, file: File) -> int:
        """Add a file record to the database.
        
        Args:
            file: File object to add
            
        Returns:
            ID of the added file
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO files 
                (filepath, file_type, status, error_message, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                file.filepath, file.file_type, file.status,
                file.error_message, file.created_at, file.updated_at
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Error adding file: {e}")
            raise
    
    def update_file_status(self, filepath: str, status: str, error_message: str = '') -> None:
        """Update file processing status.
        
        Args:
            filepath: Path to the file
            status: New status (pending, processed, error)
            error_message: Error message if status is 'error'
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE files 
                SET status = ?, error_message = ?, updated_at = ?
                WHERE filepath = ?
            """, (status, error_message, datetime.now().isoformat(), filepath))
            self.conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error updating file status: {e}")
    
    def get_all_files(self) -> List[File]:
        """Get all file records.
        
        Returns:
            List of files
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM files ORDER BY created_at DESC")
            return [File.from_row(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error fetching files: {e}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics.
        
        Returns:
            Dictionary with counts and statistics
        """
        try:
            cursor = self.conn.cursor()
            
            cursor.execute("SELECT COUNT(*) as count FROM repositories")
            repo_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM notes")
            note_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM files")
            file_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM files WHERE status = 'processed'")
            processed_count = cursor.fetchone()['count']
            
            return {
                'repositories': repo_count,
                'notes': note_count,
                'files': file_count,
                'processed_files': processed_count
            }
        except sqlite3.Error as e:
            logger.error(f"Error fetching statistics: {e}")
            return {}
    
    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
