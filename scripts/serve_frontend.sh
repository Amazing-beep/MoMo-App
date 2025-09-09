#!/bin/bash

# Frontend Server Script
# This script serves the frontend and starts the API server

set -e  # Exit on any error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_FILE="$PROJECT_ROOT/data/logs/etl.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] INFO:${NC} $1" | tee -a "$LOG_FILE"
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

# Function to check if port is available
check_port() {
    local port="$1"
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 1  # Port is in use
    else
        return 0  # Port is available
    fi
}

# Function to find available port
find_available_port() {
    local start_port="$1"
    local port="$start_port"
    
    while ! check_port "$port"; do
        port=$((port + 1))
        if [ $port -gt $((start_port + 100)) ]; then
            error "Could not find available port starting from $start_port"
            exit 1
        fi
    done
    
    echo "$port"
}

# Function to start API server
start_api_server() {
    local port="$1"
    
    log "Starting API server on port $port..."
    
    # Change to project root directory
    cd "$PROJECT_ROOT"
    
    # Set environment variables
    export FLASK_APP="api.app:create_app"
    export FLASK_ENV="development"
    export API_PORT="$port"
    
    # Start Flask app
    $PYTHON_CMD -m flask run --host=0.0.0.0 --port="$port" &
    
    local api_pid=$!
    echo "$api_pid" > "$PROJECT_ROOT/api_server.pid"
    
    # Wait a moment for server to start
    sleep 3
    
    # Check if server is running
    if kill -0 $api_pid 2>/dev/null; then
        log "API server started successfully (PID: $api_pid)"
        info "API server running at: http://localhost:$port"
        info "API documentation at: http://localhost:$port/api/health"
    else
        error "Failed to start API server"
        exit 1
    fi
}

# Function to start simple HTTP server for frontend
start_frontend_server() {
    local port="$1"
    
    log "Starting frontend server on port $port..."
    
    # Change to project root directory
    cd "$PROJECT_ROOT"
    
    # Start simple HTTP server
    if command -v python3 &> /dev/null; then
        python3 -m http.server "$port" &
    else
        python -m http.server "$port" &
    fi
    
    local frontend_pid=$!
    echo "$frontend_pid" > "$PROJECT_ROOT/frontend_server.pid"
    
    # Wait a moment for server to start
    sleep 2
    
    # Check if server is running
    if kill -0 $frontend_pid 2>/dev/null; then
        log "Frontend server started successfully (PID: $frontend_pid)"
        info "Frontend running at: http://localhost:$port"
        info "Open http://localhost:$port in your browser to access the application"
    else
        error "Failed to start frontend server"
        exit 1
    fi
}

# Function to stop servers
stop_servers() {
    log "Stopping servers..."
    
    # Stop API server
    if [ -f "$PROJECT_ROOT/api_server.pid" ]; then
        local api_pid=$(cat "$PROJECT_ROOT/api_server.pid")
        if kill -0 $api_pid 2>/dev/null; then
            kill $api_pid
            log "API server stopped (PID: $api_pid)"
        fi
        rm -f "$PROJECT_ROOT/api_server.pid"
    fi
    
    # Stop frontend server
    if [ -f "$PROJECT_ROOT/frontend_server.pid" ]; then
        local frontend_pid=$(cat "$PROJECT_ROOT/frontend_server.pid")
        if kill -0 $frontend_pid 2>/dev/null; then
            kill $frontend_pid
            log "Frontend server stopped (PID: $frontend_pid)"
        fi
        rm -f "$PROJECT_ROOT/frontend_server.pid"
    fi
}

# Function to setup
setup() {
    log "Setting up frontend server environment..."
    check_python
    check_venv
    
    # Ensure directories exist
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

# Function to show help
show_help() {
    echo "Frontend Server Script"
    echo "======================"
    echo ""
    echo "Usage: $0 [options]"
    echo ""
    echo "Options:"
    echo "  --help, -h              Show this help message"
    echo "  --api-port PORT         API server port (default: 8000)"
    echo "  --frontend-port PORT    Frontend server port (default: 3000)"
    echo "  --api-only              Start only API server"
    echo "  --frontend-only         Start only frontend server"
    echo "  --stop                  Stop running servers"
    echo "  --setup                 Setup directories and install dependencies"
    echo ""
    echo "Examples:"
    echo "  $0"
    echo "  $0 --api-port 8001 --frontend-port 3001"
    echo "  $0 --api-only"
    echo "  $0 --stop"
}

# Function to handle cleanup on exit
cleanup() {
    log "Cleaning up..."
    stop_servers
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Main script logic
main() {
    # Parse command line arguments
    API_PORT=""
    FRONTEND_PORT=""
    API_ONLY=false
    FRONTEND_ONLY=false
    STOP=false
    SETUP=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --help|-h)
                show_help
                exit 0
                ;;
            --api-port)
                API_PORT="$2"
                shift 2
                ;;
            --frontend-port)
                FRONTEND_PORT="$2"
                shift 2
                ;;
            --api-only)
                API_ONLY=true
                shift
                ;;
            --frontend-only)
                FRONTEND_ONLY=true
                shift
                ;;
            --stop)
                STOP=true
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
                error "Unknown argument: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Stop mode
    if [ "$STOP" = true ]; then
        stop_servers
        exit 0
    fi
    
    # Setup mode
    if [ "$SETUP" = true ]; then
        setup
        exit 0
    fi
    
    # Check Python
    check_python
    
    # Check virtual environment
    check_venv
    
    # Set default ports
    API_PORT=${API_PORT:-8000}
    FRONTEND_PORT=${FRONTEND_PORT:-3000}
    
    # Find available ports
    API_PORT=$(find_available_port "$API_PORT")
    if [ "$FRONTEND_ONLY" = false ]; then
        FRONTEND_PORT=$(find_available_port "$FRONTEND_PORT")
    fi
    
    # Start servers
    if [ "$FRONTEND_ONLY" = false ]; then
        start_api_server "$API_PORT"
    fi
    
    if [ "$API_ONLY" = false ]; then
        start_frontend_server "$FRONTEND_PORT"
    fi
    
    # Keep script running
    if [ "$API_ONLY" = true ] || [ "$FRONTEND_ONLY" = true ]; then
        log "Server started. Press Ctrl+C to stop."
        wait
    else
        log "Both servers started. Press Ctrl+C to stop."
        wait
    fi
}

# Run main function with all arguments
main "$@"
