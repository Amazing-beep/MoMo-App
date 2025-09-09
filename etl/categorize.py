"""
Data categorization module for SMS analysis
"""

import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from .config import Config

logger = logging.getLogger(__name__)

class DataCategorizer:
    """Categorize SMS data based on content and patterns"""
    
    def __init__(self):
        self.config = Config()
        self.categories = self._initialize_categories()
    
    def _initialize_categories(self) -> Dict[str, Dict[str, Any]]:
        """Initialize category definitions and patterns"""
        return {
            'financial': {
                'keywords': [
                    'transfer', 'payment', 'deposit', 'withdrawal', 'balance',
                    'account', 'bank', 'money', 'naira', 'credit', 'debit',
                    'transaction', 'fund', 'wallet', 'cash', 'atm'
                ],
                'patterns': [
                    r'\b(?:transfer|sent|received)\s+(?:of\s+)?(?:N|₦|naira)?\d+',
                    r'\b(?:balance|bal)\s*:?\s*(?:N|₦|naira)?\d+',
                    r'\b(?:account|acc)\s*:?\s*\d+',
                    r'\b(?:transaction|txn)\s*:?\s*\w+'
                ],
                'priority': 1
            },
            'promotional': {
                'keywords': [
                    'offer', 'promo', 'discount', 'sale', 'deal', 'win',
                    'prize', 'reward', 'bonus', 'free', 'gift', 'contest',
                    'subscription', 'unsubscribe', 'opt out', 'stop'
                ],
                'patterns': [
                    r'\b(?:offer|promo|discount|sale)\b',
                    r'\b(?:win|prize|reward|bonus|free|gift)\b',
                    r'\b(?:unsubscribe|opt\s+out|stop)\b'
                ],
                'priority': 2
            },
            'transactional': {
                'keywords': [
                    'otp', 'pin', 'code', 'verification', 'confirm',
                    'activate', 'login', 'password', 'security', 'alert',
                    'notification', 'update', 'change', 'reset'
                ],
                'patterns': [
                    r'\b(?:otp|pin|code)\s*:?\s*\d+',
                    r'\b(?:verification|confirm|activate)\b',
                    r'\b(?:login|password|security)\b'
                ],
                'priority': 3
            },
            'network': {
                'keywords': [
                    'airtime', 'data', 'bundle', 'recharge', 'topup',
                    'subscription', 'plan', 'mb', 'gb', 'internet',
                    'calls', 'sms', 'minutes'
                ],
                'patterns': [
                    r'\b(?:airtime|data|bundle|recharge)\b',
                    r'\b(?:mb|gb|internet)\b',
                    r'\b(?:calls|sms|minutes)\b'
                ],
                'priority': 4
            },
            'service': {
                'keywords': [
                    'service', 'support', 'help', 'assistance', 'query',
                    'complaint', 'issue', 'problem', 'resolve', 'fix',
                    'maintenance', 'downtime', 'update'
                ],
                'patterns': [
                    r'\b(?:service|support|help|assistance)\b',
                    r'\b(?:complaint|issue|problem)\b',
                    r'\b(?:maintenance|downtime|update)\b'
                ],
                'priority': 5
            },
            'spam': {
                'keywords': [
                    'urgent', 'immediate', 'act now', 'limited time',
                    'click here', 'call now', 'text back', 'reply',
                    'congratulations', 'you have won', 'claim now'
                ],
                'patterns': [
                    r'\b(?:urgent|immediate|act\s+now)\b',
                    r'\b(?:click\s+here|call\s+now|text\s+back)\b',
                    r'\b(?:congratulations|you\s+have\s+won|claim\s+now)\b'
                ],
                'priority': 6
            }
        }
    
    def categorize_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Categorize a single SMS record
        
        Args:
            record: SMS record dictionary
            
        Returns:
            Record with added category information
        """
        try:
            categorized = record.copy()
            
            # Extract text for analysis
            message = record.get('message', '').lower()
            sender = record.get('sender', '').lower()
            
            # Find matching categories
            matches = self._find_category_matches(message, sender)
            
            # Assign primary category
            if matches:
                primary_category = min(matches, key=lambda x: x['priority'])
                categorized['category'] = primary_category['name']
                categorized['category_confidence'] = primary_category['confidence']
                categorized['category_keywords'] = primary_category['matched_keywords']
            else:
                categorized['category'] = 'unknown'
                categorized['category_confidence'] = 0.0
                categorized['category_keywords'] = []
            
            # Add sentiment analysis
            categorized['sentiment'] = self._analyze_sentiment(message)
            
            # Add urgency level
            categorized['urgency'] = self._assess_urgency(message)
            
            # Add categorization timestamp
            categorized['categorized_at'] = datetime.now().isoformat()
            
            return categorized
            
        except Exception as e:
            logger.error(f"Error categorizing record: {str(e)}")
            return record
    
    def _find_category_matches(self, message: str, sender: str) -> List[Dict[str, Any]]:
        """Find categories that match the message content"""
        matches = []
        
        for category_name, category_data in self.categories.items():
            confidence = 0.0
            matched_keywords = []
            
            # Check keyword matches
            for keyword in category_data['keywords']:
                if keyword in message or keyword in sender:
                    confidence += 0.3
                    matched_keywords.append(keyword)
            
            # Check pattern matches
            for pattern in category_data['patterns']:
                if re.search(pattern, message, re.IGNORECASE):
                    confidence += 0.4
                    matched_keywords.append(f"pattern:{pattern}")
            
            # Normalize confidence
            confidence = min(confidence, 1.0)
            
            if confidence > 0.1:  # Minimum threshold
                matches.append({
                    'name': category_name,
                    'confidence': confidence,
                    'priority': category_data['priority'],
                    'matched_keywords': matched_keywords
                })
        
        return matches
    
    def _analyze_sentiment(self, message: str) -> str:
        """Simple sentiment analysis"""
        positive_words = ['good', 'great', 'excellent', 'thank', 'thanks', 'happy', 'success']
        negative_words = ['bad', 'terrible', 'error', 'failed', 'problem', 'issue', 'sorry']
        
        positive_count = sum(1 for word in positive_words if word in message)
        negative_count = sum(1 for word in negative_words if word in message)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _assess_urgency(self, message: str) -> str:
        """Assess urgency level of the message"""
        urgent_words = ['urgent', 'immediate', 'asap', 'emergency', 'critical', 'important']
        urgent_patterns = [
            r'\b(?:act\s+now|call\s+now|text\s+back)\b',
            r'\b(?:limited\s+time|expires\s+soon)\b'
        ]
        
        # Check for urgent words
        if any(word in message for word in urgent_words):
            return 'high'
        
        # Check for urgent patterns
        if any(re.search(pattern, message, re.IGNORECASE) for pattern in urgent_patterns):
            return 'high'
        
        # Check for exclamation marks
        if message.count('!') > 2:
            return 'medium'
        
        return 'low'
    
    def categorize_batch(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Categorize a batch of records
        
        Args:
            records: List of record dictionaries
            
        Returns:
            List of categorized records
        """
        categorized_records = []
        
        for record in records:
            try:
                categorized = self.categorize_record(record)
                categorized_records.append(categorized)
            except Exception as e:
                logger.error(f"Error categorizing record: {str(e)}")
                categorized_records.append(record)
        
        logger.info(f"Categorized {len(categorized_records)} records")
        return categorized_records
    
    def get_category_stats(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get statistics for categories in a batch of records"""
        stats = {}
        
        for record in records:
            category = record.get('category', 'unknown')
            stats[category] = stats.get(category, 0) + 1
        
        return stats
