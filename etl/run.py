"""
Main ETL pipeline runner
"""

import logging
import sys
from pathlib import Path
from typing import List, Dict, Any
from .parse_xml import XMLParser
from .clean_normalize import DataCleaner
from .categorize import DataCategorizer
from .load_db import DatabaseLoader
from .config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/etl.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class ETLPipeline:
    """Main ETL pipeline for processing SMS XML data"""
    
    def __init__(self):
        self.config = Config()
        self.config.ensure_directories()
        
        self.parser = XMLParser()
        self.cleaner = DataCleaner()
        self.categorizer = DataCategorizer()
        self.loader = DatabaseLoader()
        
        logger.info("ETL Pipeline initialized")
    
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process a single XML file through the complete ETL pipeline
        
        Args:
            file_path: Path to the XML file
            
        Returns:
            Dictionary with processing results
        """
        try:
            logger.info(f"Starting processing of file: {file_path}")
            
            # Step 1: Parse XML
            raw_records = self.parser.parse_file(file_path)
            logger.info(f"Parsed {len(raw_records)} records from XML")
            
            if not raw_records:
                logger.warning(f"No records found in file: {file_path}")
                return {
                    'file_path': file_path,
                    'status': 'no_data',
                    'records_processed': 0,
                    'records_successful': 0,
                    'records_failed': 0
                }
            
            # Step 2: Clean and normalize
            cleaned_records = self.cleaner.clean_batch(raw_records)
            logger.info(f"Cleaned {len(cleaned_records)} records")
            
            # Step 3: Categorize
            categorized_records = self.categorizer.categorize_batch(cleaned_records)
            logger.info(f"Categorized {len(categorized_records)} records")
            
            # Step 4: Load to database
            load_stats = self.loader.load_records(categorized_records, file_path)
            logger.info(f"Loaded {load_stats['successful']} records to database")
            
            return {
                'file_path': file_path,
                'status': 'completed',
                'records_processed': len(raw_records),
                'records_successful': load_stats['successful'],
                'records_failed': load_stats['failed']
            }
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return {
                'file_path': file_path,
                'status': 'failed',
                'error': str(e),
                'records_processed': 0,
                'records_successful': 0,
                'records_failed': 0
            }
    
    def process_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Process all XML files in a directory
        
        Args:
            directory_path: Path to directory containing XML files
            
        Returns:
            List of processing results for each file
        """
        try:
            directory = Path(directory_path)
            if not directory.exists():
                logger.error(f"Directory does not exist: {directory_path}")
                return []
            
            xml_files = list(directory.glob('*.xml'))
            if not xml_files:
                logger.warning(f"No XML files found in directory: {directory_path}")
                return []
            
            logger.info(f"Found {len(xml_files)} XML files to process")
            
            results = []
            for xml_file in xml_files:
                result = self.process_file(str(xml_file))
                results.append(result)
            
            # Log summary
            total_processed = sum(r['records_processed'] for r in results)
            total_successful = sum(r['records_successful'] for r in results)
            total_failed = sum(r['records_failed'] for r in results)
            
            logger.info(f"Processing complete. Total: {total_processed}, "
                       f"Successful: {total_successful}, Failed: {total_failed}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing directory {directory_path}: {str(e)}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get processing statistics from database"""
        return self.loader.get_statistics()
    
    def export_data(self, output_path: str, limit: int = None) -> bool:
        """Export processed data to JSON"""
        return self.loader.export_to_json(output_path, limit)

def main():
    """Main function for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ETL Pipeline for SMS XML Processing')
    parser.add_argument('input', help='Input file or directory path')
    parser.add_argument('--output', help='Output JSON file path (optional)')
    parser.add_argument('--limit', type=int, help='Limit number of records to export')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = ETLPipeline()
    
    # Process input
    input_path = Path(args.input)
    if input_path.is_file():
        results = [pipeline.process_file(str(input_path))]
    elif input_path.is_dir():
        results = pipeline.process_directory(str(input_path))
    else:
        logger.error(f"Input path does not exist: {args.input}")
        return
    
    # Export if requested
    if args.output:
        pipeline.export_data(args.output, args.limit)
    
    # Print summary
    print("\nProcessing Summary:")
    print("=" * 50)
    for result in results:
        print(f"File: {result['file_path']}")
        print(f"Status: {result['status']}")
        print(f"Records: {result['records_processed']} total, "
              f"{result['records_successful']} successful, "
              f"{result['records_failed']} failed")
        print("-" * 50)

if __name__ == '__main__':
    main()
