"""
Database connection and utility functions
"""

import sqlite3
import logging
from typing import Dict, Any, List, Optional
from .schemas import SMSRecord, ProcessingStats

logger = logging.getLogger(__name__)

def get_db_connection(db_path: str = None) -> sqlite3.Connection:
    """
    Get database connection
    
    Args:
        db_path: Path to database file (optional)
        
    Returns:
        SQLite connection object
    """
    if db_path is None:
        from etl.config import Config
        config = Config()
        db_path = config.DATABASE_URL.replace('sqlite:///', '')
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        logger.error(f"Error connecting to database: {str(e)}")
        raise

def get_statistics() -> Dict[str, Any]:
    """
    Get processing statistics from database
    
    Returns:
        Dictionary with statistics
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Total records
        cursor.execute('SELECT COUNT(*) FROM sms_records')
        total_records = cursor.fetchone()[0]
        
        # Category breakdown
        cursor.execute('''
            SELECT category, COUNT(*) as count 
            FROM sms_records 
            GROUP BY category 
            ORDER BY count DESC
        ''')
        category_stats = dict(cursor.fetchall())
        
        # Sentiment breakdown
        cursor.execute('''
            SELECT sentiment, COUNT(*) as count 
            FROM sms_records 
            GROUP BY sentiment 
            ORDER BY count DESC
        ''')
        sentiment_stats = dict(cursor.fetchall())
        
        # Recent processing activity
        cursor.execute('''
            SELECT COUNT(*) FROM processing_logs 
            WHERE created_at >= date('now', '-7 days')
        ''')
        recent_files = cursor.fetchone()[0]
        
        # Processing success rate
        cursor.execute('''
            SELECT 
                SUM(records_successful) as successful,
                SUM(records_processed) as total
            FROM processing_logs
        ''')
        success_data = cursor.fetchone()
        success_rate = 0
        if success_data[1] and success_data[1] > 0:
            success_rate = (success_data[0] / success_data[1]) * 100
        
        conn.close()
        
        return {
            'total_records': total_records,
            'category_breakdown': category_stats,
            'sentiment_breakdown': sentiment_stats,
            'recent_files_processed': recent_files,
            'success_rate': round(success_rate, 2)
        }
        
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return {}

def get_records(limit: int = 100, offset: int = 0, category: str = None) -> List[Dict[str, Any]]:
    """
    Get SMS records from database
    
    Args:
        limit: Maximum number of records to return
        offset: Number of records to skip
        category: Filter by category (optional)
        
    Returns:
        List of record dictionaries
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if category:
            cursor.execute('''
                SELECT * FROM sms_records 
                WHERE category = ? 
                ORDER BY created_at DESC 
                LIMIT ? OFFSET ?
            ''', (category, limit, offset))
        else:
            cursor.execute('''
                SELECT * FROM sms_records 
                ORDER BY created_at DESC 
                LIMIT ? OFFSET ?
            ''', (limit, offset))
        
        rows = cursor.fetchall()
        records = [dict(row) for row in rows]
        
        conn.close()
        return records
        
    except Exception as e:
        logger.error(f"Error getting records: {str(e)}")
        return []

def get_processing_logs(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Get processing logs from database
    
    Args:
        limit: Maximum number of logs to return
        
    Returns:
        List of processing log dictionaries
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM processing_logs 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        logs = [dict(row) for row in rows]
        
        conn.close()
        return logs
        
    except Exception as e:
        logger.error(f"Error getting processing logs: {str(e)}")
        return []

def search_records(query: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Search records by message content
    
    Args:
        query: Search query
        limit: Maximum number of results
        
    Returns:
        List of matching records
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM sms_records 
            WHERE message LIKE ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (f'%{query}%', limit))
        
        rows = cursor.fetchall()
        records = [dict(row) for row in rows]
        
        conn.close()
        return records
        
    except Exception as e:
        logger.error(f"Error searching records: {str(e)}")
        return []

def get_category_analytics() -> Dict[str, Any]:
    """
    Get detailed analytics for categories
    
    Returns:
        Dictionary with category analytics
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Category distribution
        cursor.execute('''
            SELECT 
                category,
                COUNT(*) as count,
                AVG(category_confidence) as avg_confidence,
                COUNT(CASE WHEN sentiment = 'positive' THEN 1 END) as positive_count,
                COUNT(CASE WHEN sentiment = 'negative' THEN 1 END) as negative_count,
                COUNT(CASE WHEN sentiment = 'neutral' THEN 1 END) as neutral_count
            FROM sms_records 
            GROUP BY category 
            ORDER BY count DESC
        ''')
        
        category_analytics = []
        for row in cursor.fetchall():
            category_analytics.append({
                'category': row[0],
                'count': row[1],
                'avg_confidence': round(row[2] or 0, 2),
                'positive_count': row[3],
                'negative_count': row[4],
                'neutral_count': row[5]
            })
        
        # Urgency distribution
        cursor.execute('''
            SELECT urgency, COUNT(*) as count 
            FROM sms_records 
            GROUP BY urgency 
            ORDER BY count DESC
        ''')
        urgency_stats = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'category_analytics': category_analytics,
            'urgency_distribution': urgency_stats
        }
        
    except Exception as e:
        logger.error(f"Error getting category analytics: {str(e)}")
        return {}
