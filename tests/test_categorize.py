"""
Tests for data categorization functionality
"""

import unittest

# Add project root to path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from etl.categorize import DataCategorizer

class TestDataCategorizer(unittest.TestCase):
    """Test cases for DataCategorizer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.categorizer = DataCategorizer()
    
    def test_categorize_financial_message(self):
        """Test categorization of financial messages"""
        record = {
            'id': '1',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'You have received a transfer of N5000 from John Doe. Your new balance is N15000.',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'financial')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('transfer', categorized['category_keywords'])
        self.assertIn('balance', categorized['category_keywords'])
    
    def test_categorize_promotional_message(self):
        """Test categorization of promotional messages"""
        record = {
            'id': '2',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Special offer! Get 50% off on all items. Limited time only. Click here to claim your discount.',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'promotional')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('offer', categorized['category_keywords'])
        self.assertIn('discount', categorized['category_keywords'])
    
    def test_categorize_transactional_message(self):
        """Test categorization of transactional messages"""
        record = {
            'id': '3',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Your OTP code is 123456. Use this code to complete your transaction. Do not share this code.',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'transactional')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('otp', categorized['category_keywords'])
        self.assertIn('code', categorized['category_keywords'])
    
    def test_categorize_network_message(self):
        """Test categorization of network messages"""
        record = {
            'id': '4',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Your airtime recharge of N1000 was successful. You have 2GB data bundle remaining.',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'network')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('airtime', categorized['category_keywords'])
        self.assertIn('data', categorized['category_keywords'])
    
    def test_categorize_service_message(self):
        """Test categorization of service messages"""
        record = {
            'id': '5',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'We are experiencing technical difficulties with our service. We apologize for any inconvenience caused.',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'service')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('service', categorized['category_keywords'])
        self.assertIn('technical', categorized['category_keywords'])
    
    def test_categorize_spam_message(self):
        """Test categorization of spam messages"""
        record = {
            'id': '6',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'URGENT! You have won N1,000,000! Click here immediately to claim your prize! Act now!',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'spam')
        self.assertGreater(categorized['category_confidence'], 0.5)
        self.assertIn('urgent', categorized['category_keywords'])
        self.assertIn('win', categorized['category_keywords'])
    
    def test_categorize_unknown_message(self):
        """Test categorization of unknown messages"""
        record = {
            'id': '7',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Hello, how are you doing today?',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        self.assertEqual(categorized['category'], 'unknown')
        self.assertEqual(categorized['category_confidence'], 0.0)
        self.assertEqual(categorized['category_keywords'], [])
    
    def test_analyze_sentiment(self):
        """Test sentiment analysis"""
        test_cases = [
            {
                'message': 'Thank you for the great service!',
                'expected': 'positive'
            },
            {
                'message': 'This is terrible, I hate it!',
                'expected': 'negative'
            },
            {
                'message': 'Hello, how are you?',
                'expected': 'neutral'
            },
            {
                'message': 'Good morning, have a nice day!',
                'expected': 'positive'
            },
            {
                'message': 'Error occurred, please try again.',
                'expected': 'negative'
            }
        ]
        
        for case in test_cases:
            with self.subTest(case=case):
                record = {
                    'id': '1',
                    'sender': '+2348012345678',
                    'recipient': '+2348098765432',
                    'message': case['message']
                }
                
                categorized = self.categorizer.categorize_record(record)
                self.assertEqual(categorized['sentiment'], case['expected'])
    
    def test_assess_urgency(self):
        """Test urgency assessment"""
        test_cases = [
            {
                'message': 'URGENT! Please respond immediately!',
                'expected': 'high'
            },
            {
                'message': 'This is important and needs attention.',
                'expected': 'high'
            },
            {
                'message': 'Please call now for more information.',
                'expected': 'high'
            },
            {
                'message': 'Limited time offer! Act now!',
                'expected': 'high'
            },
            {
                'message': 'Hello!!! How are you?',
                'expected': 'medium'
            },
            {
                'message': 'Regular message with no urgency.',
                'expected': 'low'
            }
        ]
        
        for case in test_cases:
            with self.subTest(case=case):
                record = {
                    'id': '1',
                    'sender': '+2348012345678',
                    'recipient': '+2348098765432',
                    'message': case['message']
                }
                
                categorized = self.categorizer.categorize_record(record)
                self.assertEqual(categorized['urgency'], case['expected'])
    
    def test_categorize_batch(self):
        """Test batch categorization"""
        records = [
            {
                'id': '1',
                'sender': '+2348012345678',
                'recipient': '+2348098765432',
                'message': 'You received N5000 transfer',
                'timestamp': '2024-01-01T12:00:00'
            },
            {
                'id': '2',
                'sender': '+2348012345678',
                'recipient': '+2348098765432',
                'message': 'Special offer 50% off',
                'timestamp': '2024-01-01T12:00:00'
            },
            {
                'id': '3',
                'sender': '+2348012345678',
                'recipient': '+2348098765432',
                'message': 'Your OTP is 123456',
                'timestamp': '2024-01-01T12:00:00'
            }
        ]
        
        categorized_records = self.categorizer.categorize_batch(records)
        
        self.assertEqual(len(categorized_records), 3)
        
        # Check that all records have been categorized
        for record in categorized_records:
            self.assertIn('category', record)
            self.assertIn('category_confidence', record)
            self.assertIn('sentiment', record)
            self.assertIn('urgency', record)
            self.assertIn('categorized_at', record)
    
    def test_get_category_stats(self):
        """Test category statistics generation"""
        records = [
            {
                'id': '1',
                'category': 'financial',
                'message': 'Transfer received'
            },
            {
                'id': '2',
                'category': 'financial',
                'message': 'Balance updated'
            },
            {
                'id': '3',
                'category': 'promotional',
                'message': 'Special offer'
            },
            {
                'id': '4',
                'category': 'unknown',
                'message': 'Hello'
            }
        ]
        
        stats = self.categorizer.get_category_stats(records)
        
        expected_stats = {
            'financial': 2,
            'promotional': 1,
            'unknown': 1
        }
        
        self.assertEqual(stats, expected_stats)
    
    def test_category_priority(self):
        """Test that categories are assigned based on priority"""
        # Create a message that could match multiple categories
        record = {
            'id': '1',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Transfer of N5000 successful. Special offer: Get 20% off on your next transaction!',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        categorized = self.categorizer.categorize_record(record)
        
        # Should prioritize financial over promotional
        self.assertEqual(categorized['category'], 'financial')
        self.assertGreater(categorized['category_confidence'], 0.5)

if __name__ == '__main__':
    unittest.main()
