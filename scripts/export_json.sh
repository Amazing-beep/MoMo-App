#!/bin/bash

# JSON Export Script
# This script exports processed SMS data to JSON format

set -e  # Exit on any error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_FILE="$PROJECT_ROOT/data/logs/etl.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1" | tee -a "$LOG_FILE"
}

# Function to check if Python is available
check_python() {
    if ! command -v python3 &> /dev/null; then
        if ! command -v python &> /dev/null; then
            error "Python is not installed or not in PATH"
            exit 1
        else
            PYTHON_CMD="python"
        fi
    else
        PYTHON_CMD="python3"
    fi
    log "Using Python command: $PYTHON_CMD"
}

# Function to check if virtual environment exists
check_venv() {
    if [ -d "$PROJECT_ROOT/venv" ]; then
        log "Activating virtual environment..."
        source "$PROJECT_ROOT/venv/bin/activate" 2>/dev/null || source "$PROJECT_ROOT/venv/Scripts/activate" 2>/dev/null
    else
        warning "No virtual environment found. Using system Python."
    fi
}

# Function to export data
export_data() {
    local output_file="$1"
    local limit="$2"
    
    # Default output file if not specified
    if [ -z "$output_file" ]; then
        output_file="$PROJECT_ROOT/data/processed/export_$(date +'%Y%m%d_%H%M%S').json"
    fi
    
    log "Exporting data to: $output_file"
    
    # Change to project root directory
    cd "$PROJECT_ROOT"
    
    # Create export script
    cat > temp_export.py << EOF
import sys
import os
sys.path.append('.')

from etl.run import ETLPipeline

def main():
    pipeline = ETLPipeline()
    success = pipeline.export_data('$output_file', $limit)
    
    if success:
        print("Export completed successfully")
        print(f"Output file: $output_file")
        
        # Get file size
        if os.path.exists('$output_file'):
            size = os.path.getsize('$output_file')
            print(f"File size: {size:,} bytes")
    else:
        print("Export failed")
        sys.exit(1)

if __name__ == '__main__':
    main()
EOF
    
    # Run export script
    $PYTHON_CMD temp_export.py
    
    # Clean up temp script
    rm -f temp_export.py
    
    if [ $? -eq 0 ]; then
        log "Data export completed successfully"
    else
        error "Data export failed"
        exit 1
    fi
}

# Function to show help
show_help() {
    echo "JSON Export Script"
    echo "=================="
    echo ""
    echo "Usage: $0 [options]"
    echo ""
    echo "Options:"
    echo "  --help, -h              Show this help message"
    echo "  --output FILE           Output JSON file path (default: auto-generated)"
    echo "  --limit NUMBER          Limit number of records to export (default: all)"
    echo "  --setup                 Setup directories and install dependencies"
    echo ""
    echo "Examples:"
    echo "  $0"
    echo "  $0 --output data/export.json"
    echo "  $0 --limit 1000"
    echo "  $0 --output data/export.json --limit 1000"
}

# Function to setup
setup() {
    log "Setting up export environment..."
    check_python
    check_venv
    
    # Ensure directories exist
    mkdir -p "$PROJECT_ROOT/data/processed"
    mkdir -p "$PROJECT_ROOT/data/logs"
    
    # Install dependencies
    if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
        log "Installing dependencies..."
        $PYTHON_CMD -m pip install -r "$PROJECT_ROOT/requirements.txt" --quiet
        log "Dependencies installed successfully"
    else
        error "requirements.txt not found"
        exit 1
    fi
    
    log "Setup completed successfully"
}

# Main script logic
main() {
    # Parse command line arguments
    OUTPUT_FILE=""
    LIMIT=""
    SETUP=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --help|-h)
                show_help
                exit 0
                ;;
            --output)
                OUTPUT_FILE="$2"
                shift 2
                ;;
            --limit)
                LIMIT="$2"
                shift 2
                ;;
            --setup)
                SETUP=true
                shift
                ;;
            -*)
                error "Unknown option: $1"
                show_help
                exit 1
                ;;
            *)
                error "Unknown argument: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Setup mode
    if [ "$SETUP" = true ]; then
        setup
        exit 0
    fi
    
    # Check Python
    check_python
    
    # Check virtual environment
    check_venv
    
    # Export data
    export_data "$OUTPUT_FILE" "$LIMIT"
}

# Run main function with all arguments
main "$@"
