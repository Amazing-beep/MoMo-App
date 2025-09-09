#!/bin/bash

# ETL Pipeline Runner Script
# This script runs the ETL pipeline to process SMS XML data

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

# Function to install dependencies
install_dependencies() {
    log "Installing dependencies..."
    if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
        $PYTHON_CMD -m pip install -r "$PROJECT_ROOT/requirements.txt" --quiet
        log "Dependencies installed successfully"
    else
        error "requirements.txt not found"
        exit 1
    fi
}

# Function to ensure directories exist
ensure_directories() {
    log "Ensuring required directories exist..."
    mkdir -p "$PROJECT_ROOT/data/raw"
    mkdir -p "$PROJECT_ROOT/data/processed"
    mkdir -p "$PROJECT_ROOT/data/logs"
    mkdir -p "$PROJECT_ROOT/data/logs/dead_letter"
    log "Directories created successfully"
}

# Function to run ETL pipeline
run_etl() {
    local input_path="$1"
    
    if [ -z "$input_path" ]; then
        error "No input path provided"
        echo "Usage: $0 <input_file_or_directory>"
        exit 1
    fi
    
    if [ ! -e "$input_path" ]; then
        error "Input path does not exist: $input_path"
        exit 1
    fi
    
    log "Starting ETL pipeline with input: $input_path"
    
    # Change to project root directory
    cd "$PROJECT_ROOT"
    
    # Run the ETL pipeline
    $PYTHON_CMD -m etl.run "$input_path"
    
    if [ $? -eq 0 ]; then
        log "ETL pipeline completed successfully"
    else
        error "ETL pipeline failed"
        exit 1
    fi
}

# Function to show help
show_help() {
    echo "ETL Pipeline Runner"
    echo "=================="
    echo ""
    echo "Usage: $0 <input_file_or_directory> [options]"
    echo ""
    echo "Arguments:"
    echo "  input_file_or_directory  Path to XML file or directory containing XML files"
    echo ""
    echo "Options:"
    echo "  --help, -h              Show this help message"
    echo "  --install-deps          Install dependencies before running"
    echo "  --setup                 Setup directories and install dependencies"
    echo ""
    echo "Examples:"
    echo "  $0 data/raw/sms_data.xml"
    echo "  $0 data/raw/"
    echo "  $0 --setup"
}

# Main script logic
main() {
    # Parse command line arguments
    INSTALL_DEPS=false
    SETUP=false
    INPUT_PATH=""
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --help|-h)
                show_help
                exit 0
                ;;
            --install-deps)
                INSTALL_DEPS=true
                shift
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
                INPUT_PATH="$1"
                shift
                ;;
        esac
    done
    
    # Setup mode
    if [ "$SETUP" = true ]; then
        log "Setting up ETL pipeline..."
        check_python
        ensure_directories
        install_dependencies
        log "Setup completed successfully"
        exit 0
    fi
    
    # Check Python
    check_python
    
    # Check virtual environment
    check_venv
    
    # Install dependencies if requested
    if [ "$INSTALL_DEPS" = true ]; then
        install_dependencies
    fi
    
    # Ensure directories exist
    ensure_directories
    
    # Run ETL pipeline
    run_etl "$INPUT_PATH"
}

# Run main function with all arguments
main "$@"
