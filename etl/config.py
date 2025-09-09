"""
Configuration module for ETL processing
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for ETL processing"""
    
    # Database configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/db.sqlite3')
    
    # File paths
    RAW_DATA_PATH = os.getenv('RAW_DATA_PATH', 'data/raw/')
    PROCESSED_DATA_PATH = os.getenv('PROCESSED_DATA_PATH', 'data/processed/')
    LOG_PATH = os.getenv('LOG_PATH', 'data/logs/')
    DEAD_LETTER_PATH = os.path.join(os.getenv('LOG_PATH', 'data/logs/'), 'dead_letter/')
    
    # Processing configuration
    MAX_FILE_SIZE = os.getenv('MAX_FILE_SIZE', '10MB')
    SUPPORTED_FORMATS = os.getenv('SUPPORTED_FORMATS', 'xml').split(',')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # API configuration
    API_HOST = os.getenv('API_HOST', 'localhost')
    API_PORT = int(os.getenv('API_PORT', '8000'))
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    @classmethod
    def ensure_directories(cls):
        """Ensure all required directories exist"""
        directories = [
            cls.RAW_DATA_PATH,
            cls.PROCESSED_DATA_PATH,
            cls.LOG_PATH,
            cls.DEAD_LETTER_PATH
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_file_size_bytes(cls, size_str):
        """Convert size string to bytes"""
        size_str = size_str.upper()
        if size_str.endswith('KB'):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith('MB'):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith('GB'):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)
