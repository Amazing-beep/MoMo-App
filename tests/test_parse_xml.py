"""
Tests for XML parsing functionality
"""

import unittest
import tempfile
import os
from pathlib import Path
import xml.etree.ElementTree as ET

# Add project root to path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from etl.parse_xml import XMLParser

class TestXMLParser(unittest.TestCase):
    """Test cases for XMLParser class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.parser = XMLParser()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_xml(self, content: str, filename: str = "test.xml") -> str:
        """Create a temporary XML file for testing"""
        file_path = os.path.join(self.temp_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    
    def test_parse_valid_xml(self):
        """Test parsing valid XML with SMS data"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms>
                <id>1</id>
                <sender>+2348012345678</sender>
                <recipient>+2348098765432</recipient>
                <message>Hello, this is a test message</message>
                <timestamp>2024-01-01 12:00:00</timestamp>
                <type>text</type>
            </sms>
            <sms>
                <id>2</id>
                <sender>+2348012345679</sender>
                <recipient>+2348098765433</recipient>
                <message>Another test message</message>
                <timestamp>2024-01-01 12:01:00</timestamp>
                <type>text</type>
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        records = self.parser.parse_file(file_path)
        
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['id'], '1')
        self.assertEqual(records[0]['sender'], '+2348012345678')
        self.assertEqual(records[0]['recipient'], '+2348098765432')
        self.assertEqual(records[0]['message'], 'Hello, this is a test message')
    
    def test_parse_xml_with_attributes(self):
        """Test parsing XML with attributes"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms id="1" sender="+2348012345678" recipient="+2348098765432">
                <message>Test message with attributes</message>
                <timestamp>2024-01-01 12:00:00</timestamp>
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        records = self.parser.parse_file(file_path)
        
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['id'], '1')
        self.assertEqual(records[0]['sender'], '+2348012345678')
        self.assertEqual(records[0]['recipient'], '+2348098765432')
    
    def test_parse_empty_xml(self):
        """Test parsing XML with no SMS records"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        records = self.parser.parse_file(file_path)
        
        self.assertEqual(len(records), 0)
    
    def test_parse_invalid_xml(self):
        """Test parsing invalid XML"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms>
                <id>1</id>
                <sender>+2348012345678</sender>
                <!-- Missing closing tag -->
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        
        with self.assertRaises(Exception):
            self.parser.parse_file(file_path)
    
    def test_parse_nonexistent_file(self):
        """Test parsing non-existent file"""
        file_path = os.path.join(self.temp_dir, "nonexistent.xml")
        
        with self.assertRaises(Exception):
            self.parser.parse_file(file_path)
    
    def test_parse_unsupported_format(self):
        """Test parsing unsupported file format"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w') as f:
            f.write("This is not XML")
        
        with self.assertRaises(ValueError):
            self.parser.parse_file(file_path)
    
    def test_validate_xml_valid(self):
        """Test XML validation with valid XML"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms>
                <id>1</id>
                <sender>+2348012345678</sender>
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        is_valid = self.parser.validate_xml(file_path)
        
        self.assertTrue(is_valid)
    
    def test_validate_xml_invalid(self):
        """Test XML validation with invalid XML"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms>
                <id>1</id>
                <sender>+2348012345678</sender>
                <!-- Missing closing tag -->
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        is_valid = self.parser.validate_xml(file_path)
        
        self.assertFalse(is_valid)
    
    def test_extract_sms_data_missing_required_fields(self):
        """Test extraction with missing required fields"""
        # Create XML with SMS element missing required fields
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <sms_data>
            <sms>
                <message>Test message without sender or recipient</message>
            </sms>
        </sms_data>'''
        
        file_path = self.create_test_xml(xml_content)
        records = self.parser.parse_file(file_path)
        
        # Should return empty list since no valid records
        self.assertEqual(len(records), 0)
    
    def test_parse_xml_with_different_structure(self):
        """Test parsing XML with different element structure"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
        <messages>
            <message>
                <id>1</id>
                <from>+2348012345678</from>
                <to>+2348098765432</to>
                <text>Test message with different structure</text>
                <date>2024-01-01 12:00:00</date>
            </message>
        </messages>'''
        
        file_path = self.create_test_xml(xml_content)
        records = self.parser.parse_file(file_path)
        
        # Should still extract some data even with different structure
        self.assertEqual(len(records), 1)
        # Note: The parser might not find 'from' and 'to' as they're not in the expected fields list

if __name__ == '__main__':
    unittest.main()
