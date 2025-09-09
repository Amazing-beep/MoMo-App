"""
Data cleaning and normalization module
"""

import re
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from .config import Config

logger = logging.getLogger(__name__)

class DataCleaner:
    """Data cleaning and normalization utilities"""
    
    def __init__(self):
        self.config = Config()
    
    def clean_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean and normalize a single SMS record
        
        Args:
            record: Raw SMS record dictionary
            
        Returns:
            Cleaned and normalized record
        """
        try:
            cleaned = record.copy()
            
            # Clean text fields
            cleaned = self._clean_text_fields(cleaned)
            
            # Normalize phone numbers
            cleaned = self._normalize_phone_numbers(cleaned)
            
            # Standardize timestamps
            cleaned = self._standardize_timestamps(cleaned)
            
            # Remove empty fields
            cleaned = self._remove_empty_fields(cleaned)
            
            # Add metadata
            cleaned['cleaned_at'] = datetime.now().isoformat()
            cleaned['record_id'] = self._generate_record_id(cleaned)
            
            return cleaned
            
        except Exception as e:
            logger.error(f"Error cleaning record: {str(e)}")
            return record
    
    def _clean_text_fields(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Clean text fields in the record"""
        text_fields = ['message', 'sender', 'recipient', 'type', 'status']
        
        for field in text_fields:
            if field in record and record[field]:
                # Remove extra whitespace
                record[field] = re.sub(r'\s+', ' ', str(record[field]).strip())
                
                # Remove special characters if needed
                if field == 'message':
                    # Keep message content as is, just clean whitespace
                    pass
                else:
                    # Remove non-alphanumeric characters for other fields
                    record[field] = re.sub(r'[^\w\s-]', '', record[field])
        
        return record
    
    def _normalize_phone_numbers(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize phone number formats"""
        phone_fields = ['sender', 'recipient']
        
        for field in phone_fields:
            if field in record and record[field]:
                phone = str(record[field])
                # Remove all non-digit characters
                digits_only = re.sub(r'\D', '', phone)
                
                # Add country code if missing (assuming +234 for Nigeria)
                if len(digits_only) == 10 and not phone.startswith('+'):
                    digits_only = '234' + digits_only
                elif len(digits_only) == 11 and phone.startswith('0'):
                    digits_only = '234' + digits_only[1:]
                
                record[field] = '+' + digits_only if digits_only else phone
        
        return record
    
    def _standardize_timestamps(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Standardize timestamp formats"""
        timestamp_fields = ['timestamp', 'date', 'time']
        
        for field in timestamp_fields:
            if field in record and record[field]:
                try:
                    # Try to parse and standardize the timestamp
                    timestamp_str = str(record[field])
                    
                    # Common timestamp formats
                    formats = [
                        '%Y-%m-%d %H:%M:%S',
                        '%Y-%m-%dT%H:%M:%S',
                        '%d/%m/%Y %H:%M:%S',
                        '%d-%m-%Y %H:%M:%S',
                        '%Y-%m-%d',
                        '%d/%m/%Y'
                    ]
                    
                    parsed_time = None
                    for fmt in formats:
                        try:
                            parsed_time = datetime.strptime(timestamp_str, fmt)
                            break
                        except ValueError:
                            continue
                    
                    if parsed_time:
                        record[field] = parsed_time.isoformat()
                    else:
                        # If parsing fails, keep original value
                        logger.warning(f"Could not parse timestamp: {timestamp_str}")
                        
                except Exception as e:
                    logger.warning(f"Error processing timestamp {field}: {str(e)}")
        
        return record
    
    def _remove_empty_fields(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Remove empty or None fields"""
        return {k: v for k, v in record.items() if v is not None and v != ''}
    
    def _generate_record_id(self, record: Dict[str, Any]) -> str:
        """Generate a unique record ID"""
        import hashlib
        
        # Use sender, recipient, and timestamp to generate ID
        id_string = f"{record.get('sender', '')}{record.get('recipient', '')}{record.get('timestamp', '')}"
        return hashlib.md5(id_string.encode()).hexdigest()[:12]
    
    def validate_record(self, record: Dict[str, Any]) -> bool:
        """
        Validate a cleaned record
        
        Args:
            record: Cleaned record dictionary
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required fields
            required_fields = ['record_id', 'sender', 'recipient']
            for field in required_fields:
                if not record.get(field):
                    return False
            
            # Validate phone number format
            phone_pattern = r'^\+\d{10,15}$'
            if not re.match(phone_pattern, record.get('sender', '')):
                return False
            if not re.match(phone_pattern, record.get('recipient', '')):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating record: {str(e)}")
            return False
    
    def clean_batch(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Clean a batch of records
        
        Args:
            records: List of raw record dictionaries
            
        Returns:
            List of cleaned and validated records
        """
        cleaned_records = []
        
        for record in records:
            try:
                cleaned = self.clean_record(record)
                if self.validate_record(cleaned):
                    cleaned_records.append(cleaned)
                else:
                    logger.warning(f"Record validation failed: {record.get('id', 'unknown')}")
            except Exception as e:
                logger.error(f"Error processing record: {str(e)}")
        
        logger.info(f"Cleaned {len(cleaned_records)} out of {len(records)} records")
        return cleaned_records
