"""
Tests for data cleaning and normalization functionality
"""

import unittest
from datetime import datetime

# Add project root to path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from etl.clean_normalize import DataCleaner

class TestDataCleaner(unittest.TestCase):
    """Test cases for DataCleaner class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.cleaner = DataCleaner()
    
    def test_clean_record_basic(self):
        """Test basic record cleaning"""
        record = {
            'id': '1',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': '  Hello, this is a test message  ',
            'timestamp': '2024-01-01 12:00:00',
            'type': 'text'
        }
        
        cleaned = self.cleaner.clean_record(record)
        
        self.assertEqual(cleaned['id'], '1')
        self.assertEqual(cleaned['sender'], '+2348012345678')
        self.assertEqual(cleaned['recipient'], '+2348098765432')
        self.assertEqual(cleaned['message'], 'Hello, this is a test message')
        self.assertIn('cleaned_at', cleaned)
        self.assertIn('record_id', cleaned)
    
    def test_clean_text_fields(self):
        """Test text field cleaning"""
        record = {
            'sender': '  +2348012345678  ',
            'recipient': '+2348098765432',
            'message': '  Hello    world   with   extra   spaces  ',
            'type': 'text@#$%'
        }
        
        cleaned = self.cleaner.clean_record(record)
        
        self.assertEqual(cleaned['sender'], '+2348012345678')
        self.assertEqual(cleaned['message'], 'Hello world with extra spaces')
        self.assertEqual(cleaned['type'], 'text')
    
    def test_normalize_phone_numbers(self):
        """Test phone number normalization"""
        test_cases = [
            {
                'input': {'sender': '08012345678', 'recipient': '08098765432'},
                'expected_sender': '+2348012345678',
                'expected_recipient': '+2348098765432'
            },
            {
                'input': {'sender': '2348012345678', 'recipient': '2348098765432'},
                'expected_sender': '+2348012345678',
                'expected_recipient': '+2348098765432'
            },
            {
                'input': {'sender': '+2348012345678', 'recipient': '+2348098765432'},
                'expected_sender': '+2348012345678',
                'expected_recipient': '+2348098765432'
            }
        ]
        
        for case in test_cases:
            with self.subTest(case=case):
                cleaned = self.cleaner.clean_record(case['input'])
                self.assertEqual(cleaned['sender'], case['expected_sender'])
                self.assertEqual(cleaned['recipient'], case['expected_recipient'])
    
    def test_standardize_timestamps(self):
        """Test timestamp standardization"""
        test_cases = [
            {
                'input': {'timestamp': '2024-01-01 12:00:00'},
                'expected': '2024-01-01T12:00:00'
            },
            {
                'input': {'timestamp': '01/01/2024 12:00:00'},
                'expected': '2024-01-01T12:00:00'
            },
            {
                'input': {'timestamp': '2024-01-01'},
                'expected': '2024-01-01T00:00:00'
            }
        ]
        
        for case in test_cases:
            with self.subTest(case=case):
                cleaned = self.cleaner.clean_record(case['input'])
                self.assertEqual(cleaned['timestamp'], case['expected'])
    
    def test_remove_empty_fields(self):
        """Test removal of empty fields"""
        record = {
            'id': '1',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Test message',
            'empty_field': '',
            'none_field': None,
            'valid_field': 'value'
        }
        
        cleaned = self.cleaner.clean_record(record)
        
        self.assertIn('id', cleaned)
        self.assertIn('sender', cleaned)
        self.assertIn('recipient', cleaned)
        self.assertIn('message', cleaned)
        self.assertIn('valid_field', cleaned)
        self.assertNotIn('empty_field', cleaned)
        self.assertNotIn('none_field', cleaned)
    
    def test_generate_record_id(self):
        """Test record ID generation"""
        record1 = {
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        record2 = {
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        record3 = {
            'sender': '+2348012345679',
            'recipient': '+2348098765432',
            'timestamp': '2024-01-01T12:00:00'
        }
        
        cleaned1 = self.cleaner.clean_record(record1)
        cleaned2 = self.cleaner.clean_record(record2)
        cleaned3 = self.cleaner.clean_record(record3)
        
        # Same input should generate same ID
        self.assertEqual(cleaned1['record_id'], cleaned2['record_id'])
        
        # Different input should generate different ID
        self.assertNotEqual(cleaned1['record_id'], cleaned3['record_id'])
        
        # ID should be 12 characters long
        self.assertEqual(len(cleaned1['record_id']), 12)
    
    def test_validate_record_valid(self):
        """Test record validation with valid record"""
        record = {
            'record_id': 'abc123def456',
            'sender': '+2348012345678',
            'recipient': '+2348098765432',
            'message': 'Test message'
        }
        
        is_valid = self.cleaner.validate_record(record)
        self.assertTrue(is_valid)
    
    def test_validate_record_invalid(self):
        """Test record validation with invalid record"""
        test_cases = [
            # Missing record_id
            {
                'sender': '+2348012345678',
                'recipient': '+2348098765432'
            },
            # Missing sender
            {
                'record_id': 'abc123def456',
                'recipient': '+2348098765432'
            },
            # Missing recipient
            {
                'record_id': 'abc123def456',
                'sender': '+2348012345678'
            },
            # Invalid phone number format
            {
                'record_id': 'abc123def456',
                'sender': '08012345678',
                'recipient': '+2348098765432'
            },
            # Invalid phone number format
            {
                'record_id': 'abc123def456',
                'sender': '+2348012345678',
                'recipient': '08098765432'
            }
        ]
        
        for case in test_cases:
            with self.subTest(case=case):
                is_valid = self.cleaner.validate_record(case)
                self.assertFalse(is_valid)
    
    def test_clean_batch(self):
        """Test batch cleaning"""
        records = [
            {
                'id': '1',
                'sender': '08012345678',
                'recipient': '08098765432',
                'message': '  Test message 1  '
            },
            {
                'id': '2',
                'sender': '+2348012345679',
                'recipient': '+2348098765433',
                'message': 'Test message 2'
            },
            {
                'id': '3',
                'sender': '08012345680',
                'recipient': '08098765434',
                'message': 'Test message 3'
            }
        ]
        
        cleaned_records = self.cleaner.clean_batch(records)
        
        self.assertEqual(len(cleaned_records), 3)
        
        # Check that all records have been cleaned
        for record in cleaned_records:
            self.assertIn('record_id', record)
            self.assertIn('cleaned_at', record)
            self.assertTrue(record['sender'].startswith('+'))
            self.assertTrue(record['recipient'].startswith('+'))
    
    def test_clean_batch_with_invalid_records(self):
        """Test batch cleaning with some invalid records"""
        records = [
            {
                'id': '1',
                'sender': '08012345678',
                'recipient': '08098765432',
                'message': 'Valid message'
            },
            {
                'id': '2',
                'sender': 'invalid_phone',
                'recipient': '08098765433',
                'message': 'Invalid sender'
            },
            {
                'id': '3',
                'sender': '08012345680',
                'recipient': 'invalid_phone',
                'message': 'Invalid recipient'
            }
        ]
        
        cleaned_records = self.cleaner.clean_batch(records)
        
        # Should only return valid records
        self.assertLessEqual(len(cleaned_records), len(records))
        
        # All returned records should be valid
        for record in cleaned_records:
            self.assertTrue(self.cleaner.validate_record(record))

if __name__ == '__main__':
    unittest.main()
