"""UI module - Flask web interface for Local Docs Manager."""
import logging
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from typing import Dict, Any

import config
from database import DatabaseManager

logger = logging.getLogger(__name__)


def create_app(db_manager: DatabaseManager) -> Flask:
    """Create and configure Flask application.
    
    Args:
        db_manager: Database manager instance
        
    Returns:
        Configured Flask application
    """
    # Set template and static folders relative to project root
    template_dir = Path(__file__).parent.parent / 'templates'
    static_dir = Path(__file__).parent.parent / 'static'
    
    app = Flask(__name__, 
                template_folder=str(template_dir),
                static_folder=str(static_dir))
    app.config['SECRET_KEY'] = config.SECRET_KEY
    
    @app.route('/')
    def index():
        """Home page with statistics and recent items."""
        stats = db_manager.get_statistics()
        recent_repos = db_manager.get_all_repositories(limit=5)
        recent_notes = db_manager.get_all_notes(limit=5)
        
        return render_template(
            'index.html',
            stats=stats,
            recent_repos=recent_repos,
            recent_notes=recent_notes
        )
    
    @app.route('/repositories')
    def repositories():
        """List all repositories with optional filtering."""
        keyword = request.args.get('keyword', '').strip()
        topic = request.args.get('topic', '').strip()
        language = request.args.get('language', '').strip()
        
        if keyword or topic or language:
            repos = db_manager.search_repositories(
                keyword=keyword if keyword else None,
                topic=topic if topic else None,
                language=language if language else None
            )
        else:
            repos = db_manager.get_all_repositories(limit=100)
        
        return render_template('repositories.html', repositories=repos)
    
    @app.route('/notes')
    def notes():
        """List all notes with optional filtering."""
        keyword = request.args.get('keyword', '').strip()
        topic = request.args.get('topic', '').strip()
        
        if keyword or topic:
            notes_list = db_manager.search_notes(
                keyword=keyword if keyword else None,
                topic=topic if topic else None
            )
        else:
            notes_list = db_manager.get_all_notes(limit=100)
        
        return render_template('notes.html', notes=notes_list)
    
    @app.route('/files')
    def files():
        """List all tracked files."""
        files_list = db_manager.get_all_files()
        return render_template('files.html', files=files_list)
    
    @app.route('/search')
    def search():
        """Unified search across repositories and notes."""
        keyword = request.args.get('keyword', '').strip()
        search_type = request.args.get('type', 'all')
        
        repos = []
        notes_list = []
        
        if keyword:
            if search_type in ['all', 'repositories']:
                repos = db_manager.search_repositories(keyword=keyword)
            
            if search_type in ['all', 'notes']:
                notes_list = db_manager.search_notes(keyword=keyword)
        
        return render_template(
            'search.html',
            keyword=keyword,
            search_type=search_type,
            repositories=repos,
            notes=notes_list
        )
    
    @app.route('/api/stats')
    def api_stats():
        """API endpoint for statistics."""
        stats = db_manager.get_statistics()
        return jsonify(stats)
    
    @app.route('/api/repositories')
    def api_repositories():
        """API endpoint for repositories."""
        keyword = request.args.get('keyword')
        topic = request.args.get('topic')
        language = request.args.get('language')
        
        repos = db_manager.search_repositories(
            keyword=keyword,
            topic=topic,
            language=language
        )
        
        return jsonify([repo.to_dict() for repo in repos])
    
    @app.route('/api/notes')
    def api_notes():
        """API endpoint for notes."""
        keyword = request.args.get('keyword')
        topic = request.args.get('topic')
        
        notes_list = db_manager.search_notes(
            keyword=keyword,
            topic=topic
        )
        
        return jsonify([note.to_dict() for note in notes_list])
    
    return app


def run_server(db_manager: DatabaseManager) -> None:
    """Run Flask development server.
    
    Args:
        db_manager: Database manager instance
    """
    app = create_app(db_manager)
    logger.info(f"Starting Flask server on {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
