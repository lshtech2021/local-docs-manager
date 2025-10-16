"""Configuration module for the Local Docs Manager application."""
import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# GitHub API Configuration
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN', '')
GITHUB_API_BASE_URL = 'https://api.github.com'
GITHUB_API_RATE_LIMIT = 60  # requests per hour without token

# OpenAI API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_MODEL = 'gpt-3.5-turbo'

# Flask Configuration
SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
HOST = '0.0.0.0'
PORT = 5000

# Database Configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'local_docs.db'))

# Application Configuration
DOCS_FOLDER = Path(os.getenv('DOCS_FOLDER', str(BASE_DIR / 'data' / 'docs')))
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB default
ALLOWED_EXTENSIONS: List[str] = os.getenv('ALLOWED_EXTENSIONS', 'txt,md').split(',')

# Logging Configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Ensure directories exist
DOCS_FOLDER.mkdir(parents=True, exist_ok=True)
