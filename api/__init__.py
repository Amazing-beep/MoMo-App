"""
API Module for MoMo SMS XML Processing App

This module provides RESTful API endpoints for the SMS processing application.
"""

__version__ = "1.0.0"
__author__ = "MoMo App Team"

from .app import create_app
from .db import get_db_connection
from .schemas import SMSRecord, ProcessingStats

__all__ = [
    'create_app',
    'get_db_connection',
    'SMSRecord',
    'ProcessingStats'
]
