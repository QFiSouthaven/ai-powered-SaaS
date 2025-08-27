#!/bin/bash

# 🚀 AI-Powered Project Management SaaS - WSL Launcher
# Robust startup script for WSL environment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="/mnt/e/Jeans"
VENV_DIR="$PROJECT_DIR/saas_venv"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# Logging function
log() {
    echo -e "${CYAN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# ASCII Art Header
print_header() {
    clear
    echo -e "${PURPLE}"
    cat << "EOF"
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🚀 AI-POWERED PROJECT MANAGEMENT SAAS 🚀                 ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  🤖 Multi-Agent AI System    🎮 Gamified Experience                        ║
║  🔮 Bottleneck Prediction    ⚡ Lightning Fast                             ║
║  🎯 Smart Optimization       🎨 Beautiful Interface                        ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

# Check prerequisites
check_prerequisites() {
    log "🔍 Checking prerequisites..."
    
    # Check if we're in WSL
    if ! grep -qi microsoft /proc/version; then
        error "This script is designed for WSL (Windows Subsystem for Linux)"
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        error "Python 3 is not installed. Please install Python 3.8+ first."
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1-2)
    log "✅ Python $PYTHON_VERSION detected"
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        error "Node.js is not installed. Please install Node.js 16+ first."
        exit 1
    fi
    
    NODE_VERSION=$(node --version)
    log "✅ Node.js $NODE_VERSION detected"
    
    # Check npm
    if ! command -v npm &> /dev/null; then
        error "npm is not installed. Please install npm first."
        exit 1
    fi
    
    success "All prerequisites met!"
}

# Setup virtual environment
setup_venv() {
    log "🔧 Setting up Python virtual environment..."
    
    cd "$PROJECT_DIR"
    
    if [ ! -d "$VENV_DIR" ]; then
        log "Creating virtual environment at $VENV_DIR"
        python3 -m venv "$VENV_DIR"
    else
        log "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    log "🔌 Activating virtual environment..."
    source "$VENV_DIR/bin/activate"
    
    # Upgrade pip
    log "📦 Upgrading pip..."
    pip install --upgrade pip
    
    success "Virtual environment ready!"
}

# Install Python dependencies
install_python_deps() {
    log "📦 Installing Python dependencies..."
    
    if [ -f "$PROJECT_DIR/requirements.txt" ]; then
        pip install -r "$PROJECT_DIR/requirements.txt"
        success "Python dependencies installed!"
    else
        warning "requirements.txt not found, skipping Python dependencies"
    fi
}

# Setup frontend
setup_frontend() {
    log "🎨 Setting up frontend..."
    
    if [ -d "$FRONTEND_DIR" ]; then
        cd "$FRONTEND_DIR"
        
        if [ ! -d "node_modules" ]; then
            log "Installing frontend dependencies..."
            npm install
        else
            log "Frontend dependencies already installed"
        fi
        
        success "Frontend ready!"
        cd "$PROJECT_DIR"
    else
        warning "Frontend directory not found, skipping frontend setup"
    fi
}

# Initialize database
init_database() {
    log "🗄️  Initializing database..."
    
    if [ -f "$PROJECT_DIR/database.py" ]; then
        python3 "$PROJECT_DIR/database.py"
        success "Database initialized!"
    else
        warning "database.py not found, skipping database initialization"
    fi
}

# Start backend server
start_backend() {
    log "🚀 Starting backend server..."
    
    cd "$PROJECT_DIR"
    
    # Check if uvicorn is available
    if ! command -v uvicorn &> /dev/null; then
        error "uvicorn not found. Installing..."
        pip install uvicorn
    fi
    
    # Start backend in background
    log "Starting FastAPI backend on http://localhost:8000"
    uvicorn api:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    
    # Wait a moment for backend to start
    sleep 3
    
    # Check if backend is running
    if kill -0 $BACKEND_PID 2>/dev/null; then
        success "Backend server started (PID: $BACKEND_PID)"
    else
        error "Failed to start backend server"
        exit 1
    fi
}

# Start frontend server
start_frontend() {
    log "🎨 Starting frontend server..."
    
    if [ -d "$FRONTEND_DIR" ]; then
        cd "$FRONTEND_DIR"
        
        log "Starting React frontend on http://localhost:3000"
        npm run dev &
        FRONTEND_PID=$!
        
        # Wait a moment for frontend to start
        sleep 3
        
        # Check if frontend is running
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            success "Frontend server started (PID: $FRONTEND_PID)"
        else
            warning "Frontend server may have failed to start"
        fi
        
        cd "$PROJECT_DIR"
    else
        warning "Frontend directory not found, skipping frontend startup"
    fi
}

# Open browser (if in WSL with Windows browser access)
open_browser() {
    log "🌐 Opening browser..."
    
    # Try to open browser in Windows (from WSL)
    if command -v powershell.exe &> /dev/null; then
        # Wait a bit more for servers to be ready
        sleep 5
        powershell.exe "Start-Process 'http://localhost:3000'" 2>/dev/null || true
        success "Browser should open automatically"
    else
        log "Manual browser access: http://localhost:3000"
    fi
}

# Display running info
show_info() {
    echo
    echo -e "${WHITE}╔══════════════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${WHITE}║                          🎉 APPLICATION READY! 🎉                          ║${NC}"
    echo -e "${WHITE}╠══════════════════════════════════════════════════════════════════════════════╣${NC}"
    echo -e "${WHITE}║                                                                              ║${NC}"
    echo -e "${WHITE}║  🌐 Frontend UI:    ${CYAN}http://localhost:3000${WHITE}  (Main Application)           ║${NC}"
    echo -e "${WHITE}║  🔧 Backend API:    ${CYAN}http://localhost:8000${WHITE}  (API Endpoints)              ║${NC}"
    echo -e "${WHITE}║  📚 API Docs:       ${CYAN}http://localhost:8000/docs${WHITE}  (Swagger UI)            ║${NC}"
    echo -e "${WHITE}║  📊 Monitoring:     ${CYAN}http://localhost:3000/monitoring${WHITE}  (Dashboard)        ║${NC}"
    echo -e "${WHITE}║                                                                              ║${NC}"
    echo -e "${WHITE}║  👤 Demo Login:     ${YELLOW}Username: demo  |  Password: demo123${WHITE}               ║${NC}"
    echo -e "${WHITE}║                                                                              ║${NC}"
    echo -e "${WHITE}║  🛑 To stop:        Press ${RED}Ctrl+C${WHITE} to shutdown all services               ║${NC}"
    echo -e "${WHITE}║                                                                              ║${NC}"
    echo -e "${WHITE}╚══════════════════════════════════════════════════════════════════════════════╝${NC}"
    echo
    
    echo -e "${GREEN}🚀 Features Available:${NC}"
    echo -e "  ✅ Multi-Agent AI System with Gemini Integration"
    echo -e "  ✅ Real-time Collaboration and WebSocket Support"
    echo -e "  ✅ Gamification with Points, Badges, and Leaderboards"
    echo -e "  ✅ Visual Strategy Game-like Dashboard"
    echo -e "  ✅ Project Optimization and Bottleneck Prediction"
    echo -e "  ✅ Comprehensive Monitoring and Error Handling"
    echo
}

# Cleanup function
cleanup() {
    echo
    log "🛑 Shutting down application..."
    
    if [ ! -z "$BACKEND_PID" ] && kill -0 $BACKEND_PID 2>/dev/null; then
        log "Stopping backend server (PID: $BACKEND_PID)"
        kill $BACKEND_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$FRONTEND_PID" ] && kill -0 $FRONTEND_PID 2>/dev/null; then
        log "Stopping frontend server (PID: $FRONTEND_PID)"
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    # Kill any remaining uvicorn or npm processes
    pkill -f "uvicorn.*api:app" 2>/dev/null || true
    pkill -f "npm run dev" 2>/dev/null || true
    
    success "Application shutdown complete!"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Main execution
main() {
    print_header
    
    log "🌟 Starting AI-Powered Project Management SaaS..."
    echo
    
    check_prerequisites
    setup_venv
    install_python_deps
    setup_frontend
    init_database
    
    echo
    log "🚀 Launching servers..."
    echo
    
    start_backend
    start_frontend
    open_browser
    
    show_info
    
    # Keep script running and wait for user interrupt
    log "Application is running. Press Ctrl+C to stop."
    
    while true; do
        sleep 1
        
        # Check if backend is still running
        if [ ! -z "$BACKEND_PID" ] && ! kill -0 $BACKEND_PID 2>/dev/null; then
            error "Backend server has stopped unexpectedly!"
            cleanup
        fi
    done
}

# Check if running from correct directory
if [ ! -f "$PROJECT_DIR/run_saas.py" ]; then
    error "Please run this script from the project root directory containing run_saas.py"
    error "Current directory: $(pwd)"
    error "Expected directory: $PROJECT_DIR"
    exit 1
fi

# Run main function
main "$@"