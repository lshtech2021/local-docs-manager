#!/usr/bin/env python3
"""Main entry point for Local Docs Manager application."""
import sys
import logging
import argparse
from pathlib import Path

import config
from database import DatabaseManager, Repository, Note, File
from parsers import FileParser, NotesParser
from api import GitHubAPI, LLMApi
from ui import run_server

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)


def scan_and_parse(db_manager: DatabaseManager, use_llm: bool = False) -> None:
    """Scan documents folder and parse files.
    
    Args:
        db_manager: Database manager instance
        use_llm: Whether to use LLM for enhancement
    """
    logger.info(f"Scanning directory: {config.DOCS_FOLDER}")
    
    # Initialize parsers
    file_parser = FileParser()
    notes_parser = NotesParser()
    
    # Scan for files
    files = file_parser.scan_directory(config.DOCS_FOLDER, config.ALLOWED_EXTENSIONS)
    
    if not files:
        logger.warning("No files found to parse")
        return
    
    logger.info(f"Found {len(files)} files to process")
    
    # Process each file
    for filepath in files:
        logger.info(f"Processing: {filepath}")
        
        # Add file record
        file_record = File(
            filepath=str(filepath),
            file_type=filepath.suffix.lstrip('.'),
            status='pending'
        )
        
        try:
            db_manager.add_file(file_record)
            
            # Parse repositories
            repo_data = file_parser.parse_file(filepath)
            if repo_data['repositories']:
                logger.info(f"Found {len(repo_data['repositories'])} repositories in {filepath.name}")
            
            # Parse notes
            note_data = notes_parser.parse_note_file(filepath)
            if note_data:
                logger.info(f"Found {len(note_data)} notes in {filepath.name}")
            
            # Save repositories to database
            for repo in repo_data['repositories']:
                # Check if already exists
                existing = db_manager.get_repository_by_url(repo['url'])
                if not existing:
                    repo_obj = Repository(
                        url=repo['url'],
                        name=repo['url'].split('/')[-1],
                        description=repo.get('description', '')
                    )
                    db_manager.add_repository(repo_obj)
            
            # Initialize LLM if requested
            llm_api = None
            if use_llm:
                llm_api = LLMApi()
                if not llm_api.is_available():
                    logger.warning("LLM API not available, skipping enhancement")
                    llm_api = None
            
            # Save notes to database
            for note in note_data:
                # Enhance with LLM if available
                if llm_api:
                    note = llm_api.enhance_note(note)
                
                note_obj = Note(
                    topic=note.get('topic', 'Untitled'),
                    summary=note.get('summary', ''),
                    keywords=note.get('keywords', ''),
                    source_file=note.get('source_file', str(filepath)),
                    content=note.get('content', '')
                )
                db_manager.add_note(note_obj)
            
            # Mark file as processed
            db_manager.update_file_status(str(filepath), 'processed')
            
        except Exception as e:
            logger.error(f"Error processing {filepath}: {e}")
            db_manager.update_file_status(str(filepath), 'error', str(e))
    
    logger.info("Scanning and parsing completed")


def fetch_github_metadata(db_manager: DatabaseManager) -> None:
    """Fetch GitHub metadata for repositories in database.
    
    Args:
        db_manager: Database manager instance
    """
    logger.info("Fetching GitHub metadata for repositories")
    
    github_api = GitHubAPI()
    repos = db_manager.get_all_repositories(limit=1000)
    
    logger.info(f"Processing {len(repos)} repositories")
    
    for i, repo in enumerate(repos, 1):
        logger.info(f"[{i}/{len(repos)}] Fetching metadata for: {repo.url}")
        
        try:
            metadata = github_api.fetch_repository_metadata(repo.url)
            
            if metadata:
                # Update repository with fetched metadata
                repo.name = metadata.get('name', repo.name)
                repo.description = metadata.get('description', repo.description)
                repo.topics = metadata.get('topics', repo.topics)
                repo.stars = metadata.get('stars', repo.stars)
                repo.language = metadata.get('language', repo.language)
                
                db_manager.add_repository(repo)
                logger.info(f"Updated metadata for {repo.name}")
            else:
                logger.warning(f"Could not fetch metadata for {repo.url}")
        
        except Exception as e:
            logger.error(f"Error fetching metadata for {repo.url}: {e}")
    
    logger.info("GitHub metadata fetch completed")


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description='Local Docs Manager - Manage your documentation and GitHub repositories'
    )
    
    parser.add_argument(
        'command',
        choices=['scan', 'fetch', 'server', 'stats'],
        help='Command to run'
    )
    
    parser.add_argument(
        '--llm',
        action='store_true',
        help='Use LLM for content enhancement (requires OpenAI API key)'
    )
    
    args = parser.parse_args()
    
    # Initialize database
    logger.info(f"Initializing database: {config.DATABASE_PATH}")
    db_manager = DatabaseManager(config.DATABASE_PATH)
    
    try:
        if args.command == 'scan':
            # Scan and parse local files
            scan_and_parse(db_manager, use_llm=args.llm)
        
        elif args.command == 'fetch':
            # Fetch GitHub metadata
            fetch_github_metadata(db_manager)
        
        elif args.command == 'server':
            # Start web server
            run_server(db_manager)
        
        elif args.command == 'stats':
            # Show statistics
            stats = db_manager.get_statistics()
            print("\n=== Local Docs Manager Statistics ===")
            print(f"Total Repositories: {stats['repositories']}")
            print(f"Total Notes: {stats['notes']}")
            print(f"Total Files: {stats['files']}")
            print(f"Processed Files: {stats['processed_files']}")
            print("=" * 38)
    
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        sys.exit(0)
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)
    
    finally:
        db_manager.close()


if __name__ == '__main__':
    main()
