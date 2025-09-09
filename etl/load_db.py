"""
Database loading module for processed SMS data
"""

import sqlite3
import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from .config import Config

logger = logging.getLogger(__name__)

class DatabaseLoader:
    """Load processed SMS data into database"""
    
    def __init__(self, db_path: Optional[str] = None):
        self.config = Config()
        self.db_path = db_path or self.config.DATABASE_URL.replace('sqlite:///', '')
        self._ensure_database_exists()
        self._create_tables()
    
    def _ensure_database_exists(self):
        """Ensure database file and directory exist"""
        db_path = Path(self.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create SMS records table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sms_records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        record_id TEXT UNIQUE NOT NULL,
                        sender TEXT NOT NULL,
                        recipient TEXT NOT NULL,
                        message TEXT,
                        timestamp TEXT,
                        category TEXT,
                        category_confidence REAL,
                        sentiment TEXT,
                        urgency TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                ''')
                
                # Create processing logs table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS processing_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_name TEXT NOT NULL,
                        records_processed INTEGER,
                        records_successful INTEGER,
                        records_failed INTEGER,
                        processing_time REAL,
                        status TEXT NOT NULL,
                        error_message TEXT,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                # Create category statistics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS category_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL,
                        count INTEGER NOT NULL,
                        date TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                # Create indexes for better performance
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_sms_record_id ON sms_records(record_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_sms_category ON sms_records(category)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_sms_timestamp ON sms_records(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_logs_file_name ON processing_logs(file_name)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_logs_created_at ON processing_logs(created_at)')
                
                conn.commit()
                logger.info("Database tables created successfully")
                
        except Exception as e:
            logger.error(f"Error creating database tables: {str(e)}")
            raise
    
    def load_records(self, records: List[Dict[str, Any]], file_name: str = None) -> Dict[str, int]:
        """
        Load processed records into database
        
        Args:
            records: List of processed SMS records
            file_name: Name of the source file (optional)
            
        Returns:
            Dictionary with loading statistics
        """
        try:
            successful = 0
            failed = 0
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                for record in records:
                    try:
                        self._insert_record(cursor, record)
                        successful += 1
                    except Exception as e:
                        logger.warning(f"Failed to insert record {record.get('record_id', 'unknown')}: {str(e)}")
                        failed += 1
                
                # Log processing statistics
                if file_name:
                    self._log_processing_stats(cursor, file_name, len(records), successful, failed)
                
                conn.commit()
            
            logger.info(f"Loaded {successful} records successfully, {failed} failed")
            return {
                'total': len(records),
                'successful': successful,
                'failed': failed
            }
            
        except Exception as e:
            logger.error(f"Error loading records: {str(e)}")
            raise
    
    def _insert_record(self, cursor, record: Dict[str, Any]):
        """Insert a single record into the database"""
        cursor.execute('''
            INSERT OR REPLACE INTO sms_records (
                record_id, sender, recipient, message, timestamp,
                category, category_confidence, sentiment, urgency,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            record.get('record_id'),
            record.get('sender'),
            record.get('recipient'),
            record.get('message'),
            record.get('timestamp'),
            record.get('category'),
            record.get('category_confidence'),
            record.get('sentiment'),
            record.get('urgency'),
            record.get('cleaned_at', datetime.now().isoformat()),
            datetime.now().isoformat()
        ))
    
    def _log_processing_stats(self, cursor, file_name: str, total: int, successful: int, failed: int):
        """Log processing statistics"""
        cursor.execute('''
            INSERT INTO processing_logs (
                file_name, records_processed, records_successful,
                records_failed, processing_time, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            file_name,
            total,
            successful,
            failed,
            0.0,  # Processing time would be calculated elsewhere
            'completed' if failed == 0 else 'partial',
            datetime.now().isoformat()
        ))
    
    def get_records(self, limit: int = 100, offset: int = 0, category: str = None) -> List[Dict[str, Any]]:
        """
        Retrieve records from database
        
        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip
            category: Filter by category (optional)
            
        Returns:
            List of record dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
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
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error retrieving records: {str(e)}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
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
                
                return {
                    'total_records': total_records,
                    'category_breakdown': category_stats,
                    'sentiment_breakdown': sentiment_stats,
                    'recent_files_processed': recent_files
                }
                
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {}
    
    def export_to_json(self, output_path: str, limit: int = None) -> bool:
        """
        Export records to JSON file
        
        Args:
            output_path: Path to output JSON file
            limit: Maximum number of records to export (optional)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            records = self.get_records(limit=limit or 10000)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Exported {len(records)} records to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting to JSON: {str(e)}")
            return False
