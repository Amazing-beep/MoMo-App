"""
Flask API application for SMS XML processing
"""

import os
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from .db import get_db_connection, get_statistics
from .schemas import SMSRecord, ProcessingStats
from etl.run import ETLPipeline
from etl.config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, origins=['*'])
    
    # Load configuration
    config = Config()
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['MAX_CONTENT_LENGTH'] = config.get_file_size_bytes(config.MAX_FILE_SIZE)
    
    @app.route('/')
    def index():
        """Serve the main HTML page"""
        return send_from_directory('.', 'index.html')
    
    @app.route('/api/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'message': 'MoMo SMS XML Processing API is running'
        })
    
    @app.route('/api/stats')
    def get_stats():
        """Get processing statistics"""
        try:
            stats = get_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return jsonify({'error': 'Failed to get statistics'}), 500
    
    @app.route('/api/records')
    def get_records():
        """Get SMS records with optional filtering"""
        try:
            # Get query parameters
            limit = request.args.get('limit', 100, type=int)
            offset = request.args.get('offset', 0, type=int)
            category = request.args.get('category')
            
            # Validate parameters
            limit = min(limit, 1000)  # Cap at 1000 records
            offset = max(offset, 0)
            
            # Get records from database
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
            columns = [description[0] for description in cursor.description]
            
            records = []
            for row in rows:
                record = dict(zip(columns, row))
                records.append(record)
            
            conn.close()
            
            return jsonify({
                'records': records,
                'total': len(records),
                'limit': limit,
                'offset': offset
            })
            
        except Exception as e:
            logger.error(f"Error getting records: {str(e)}")
            return jsonify({'error': 'Failed to get records'}), 500
    
    @app.route('/api/upload', methods=['POST'])
    def upload_files():
        """Upload and process XML files"""
        try:
            if 'files' not in request.files:
                return jsonify({'error': 'No files provided'}), 400
            
            files = request.files.getlist('files')
            if not files or all(file.filename == '' for file in files):
                return jsonify({'error': 'No files selected'}), 400
            
            # Initialize ETL pipeline
            pipeline = ETLPipeline()
            
            results = []
            total_processed = 0
            total_successful = 0
            total_failed = 0
            
            for file in files:
                if file and file.filename.endswith('.xml'):
                    # Save file temporarily
                    temp_path = os.path.join(config.RAW_DATA_PATH, file.filename)
                    file.save(temp_path)
                    
                    # Process file
                    result = pipeline.process_file(temp_path)
                    results.append(result)
                    
                    total_processed += result['records_processed']
                    total_successful += result['records_successful']
                    total_failed += result['records_failed']
                    
                    # Clean up temp file
                    os.remove(temp_path)
            
            return jsonify({
                'message': 'Files processed successfully',
                'results': results,
                'summary': {
                    'total_processed': total_processed,
                    'total_successful': total_successful,
                    'total_failed': total_failed
                }
            })
            
        except Exception as e:
            logger.error(f"Error processing upload: {str(e)}")
            return jsonify({'error': 'Failed to process files'}), 500
    
    @app.route('/api/categories')
    def get_categories():
        """Get available categories and their counts"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT category, COUNT(*) as count 
                FROM sms_records 
                GROUP BY category 
                ORDER BY count DESC
            ''')
            
            categories = dict(cursor.fetchall())
            conn.close()
            
            return jsonify(categories)
            
        except Exception as e:
            logger.error(f"Error getting categories: {str(e)}")
            return jsonify({'error': 'Failed to get categories'}), 500
    
    @app.route('/api/export')
    def export_data():
        """Export data to JSON"""
        try:
            limit = request.args.get('limit', type=int)
            output_path = os.path.join(config.PROCESSED_DATA_PATH, 'export.json')
            
            pipeline = ETLPipeline()
            success = pipeline.export_data(output_path, limit)
            
            if success:
                return jsonify({
                    'message': 'Data exported successfully',
                    'file_path': output_path
                })
            else:
                return jsonify({'error': 'Failed to export data'}), 500
                
        except Exception as e:
            logger.error(f"Error exporting data: {str(e)}")
            return jsonify({'error': 'Failed to export data'}), 500
    
    @app.errorhandler(413)
    def too_large(e):
        """Handle file too large error"""
        return jsonify({'error': 'File too large'}), 413
    
    @app.errorhandler(404)
    def not_found(e):
        """Handle 404 errors"""
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        """Handle 500 errors"""
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    config = Config()
    app.run(host=config.API_HOST, port=config.API_PORT, debug=config.DEBUG)
