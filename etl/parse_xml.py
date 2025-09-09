"""
XML parsing module for SMS data extraction
"""

import xml.etree.ElementTree as ET
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from .config import Config

logger = logging.getLogger(__name__)

class XMLParser:
    """Parser for SMS XML files"""
    
    def __init__(self):
        self.config = Config()
        self.supported_formats = self.config.SUPPORTED_FORMATS
    
    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Parse an XML file and extract SMS data
        
        Args:
            file_path: Path to the XML file
            
        Returns:
            List of dictionaries containing SMS data
        """
        try:
            file_path = Path(file_path)
            
            # Validate file format
            if file_path.suffix.lower() not in [f'.{fmt}' for fmt in self.supported_formats]:
                raise ValueError(f"Unsupported file format: {file_path.suffix}")
            
            # Parse XML
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Extract SMS records
            sms_records = self._extract_sms_records(root)
            
            logger.info(f"Successfully parsed {len(sms_records)} records from {file_path}")
            return sms_records
            
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {str(e)}")
            raise
    
    def _extract_sms_records(self, root: ET.Element) -> List[Dict[str, Any]]:
        """
        Extract SMS records from XML root element
        
        Args:
            root: XML root element
            
        Returns:
            List of SMS record dictionaries
        """
        records = []
        
        # Common SMS XML structures to handle
        sms_elements = root.findall('.//sms') or root.findall('.//message') or root.findall('.//record')
        
        for sms_element in sms_elements:
            record = self._extract_sms_data(sms_element)
            if record:
                records.append(record)
        
        return records
    
    def _extract_sms_data(self, sms_element: ET.Element) -> Optional[Dict[str, Any]]:
        """
        Extract data from a single SMS element
        
        Args:
            sms_element: XML element containing SMS data
            
        Returns:
            Dictionary with SMS data or None if invalid
        """
        try:
            record = {}
            
            # Extract common SMS fields
            fields = [
                'id', 'sender', 'recipient', 'message', 'timestamp',
                'date', 'time', 'type', 'status', 'operator'
            ]
            
            for field in fields:
                element = sms_element.find(field)
                if element is not None:
                    record[field] = element.text or element.get('value', '')
                else:
                    # Try attributes
                    record[field] = sms_element.get(field, '')
            
            # Ensure required fields exist
            if not record.get('id') and not record.get('sender'):
                return None
                
            return record
            
        except Exception as e:
            logger.warning(f"Error extracting SMS data: {str(e)}")
            return None
    
    def validate_xml(self, file_path: str) -> bool:
        """
        Validate XML file structure
        
        Args:
            file_path: Path to XML file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            ET.parse(file_path)
            return True
        except ET.ParseError as e:
            logger.error(f"XML validation failed for {file_path}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Error validating XML {file_path}: {str(e)}")
            return False
