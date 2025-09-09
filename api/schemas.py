"""
Data schemas and models for the API
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass

@dataclass
class SMSRecord:
    """SMS record data model"""
    record_id: str
    sender: str
    recipient: str
    message: Optional[str] = None
    timestamp: Optional[str] = None
    category: Optional[str] = None
    category_confidence: Optional[float] = None
    sentiment: Optional[str] = None
    urgency: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'record_id': self.record_id,
            'sender': self.sender,
            'recipient': self.recipient,
            'message': self.message,
            'timestamp': self.timestamp,
            'category': self.category,
            'category_confidence': self.category_confidence,
            'sentiment': self.sentiment,
            'urgency': self.urgency,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SMSRecord':
        """Create from dictionary"""
        return cls(
            record_id=data.get('record_id', ''),
            sender=data.get('sender', ''),
            recipient=data.get('recipient', ''),
            message=data.get('message'),
            timestamp=data.get('timestamp'),
            category=data.get('category'),
            category_confidence=data.get('category_confidence'),
            sentiment=data.get('sentiment'),
            urgency=data.get('urgency'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

@dataclass
class ProcessingStats:
    """Processing statistics data model"""
    total_records: int
    category_breakdown: Dict[str, int]
    sentiment_breakdown: Dict[str, int]
    recent_files_processed: int
    success_rate: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'total_records': self.total_records,
            'category_breakdown': self.category_breakdown,
            'sentiment_breakdown': self.sentiment_breakdown,
            'recent_files_processed': self.recent_files_processed,
            'success_rate': self.success_rate
        }

@dataclass
class ProcessingResult:
    """Processing result data model"""
    file_path: str
    status: str
    records_processed: int
    records_successful: int
    records_failed: int
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'file_path': self.file_path,
            'status': self.status,
            'records_processed': self.records_processed,
            'records_successful': self.records_successful,
            'records_failed': self.records_failed,
            'error': self.error
        }

@dataclass
class CategoryAnalytics:
    """Category analytics data model"""
    category: str
    count: int
    avg_confidence: float
    positive_count: int
    negative_count: int
    neutral_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'category': self.category,
            'count': self.count,
            'avg_confidence': self.avg_confidence,
            'positive_count': self.positive_count,
            'negative_count': self.negative_count,
            'neutral_count': self.neutral_count
        }

@dataclass
class UploadResponse:
    """Upload response data model"""
    message: str
    results: List[ProcessingResult]
    summary: Dict[str, int]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'message': self.message,
            'results': [result.to_dict() for result in self.results],
            'summary': self.summary
        }

@dataclass
class RecordsResponse:
    """Records response data model"""
    records: List[SMSRecord]
    total: int
    limit: int
    offset: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'records': [record.to_dict() for record in self.records],
            'total': self.total,
            'limit': self.limit,
            'offset': self.offset
        }

# Validation functions
def validate_phone_number(phone: str) -> bool:
    """Validate phone number format"""
    import re
    pattern = r'^\+\d{10,15}$'
    return bool(re.match(pattern, phone))

def validate_category(category: str) -> bool:
    """Validate category value"""
    valid_categories = [
        'financial', 'promotional', 'transactional', 
        'network', 'service', 'spam', 'unknown'
    ]
    return category in valid_categories

def validate_sentiment(sentiment: str) -> bool:
    """Validate sentiment value"""
    valid_sentiments = ['positive', 'negative', 'neutral']
    return sentiment in valid_sentiments

def validate_urgency(urgency: str) -> bool:
    """Validate urgency value"""
    valid_urgency_levels = ['low', 'medium', 'high']
    return urgency in valid_urgency_levels
