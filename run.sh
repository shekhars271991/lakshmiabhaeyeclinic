#!/bin/bash

# Lakshmi Abha Eye Care Wellness Center - Run Script
# This script starts MongoDB via Docker and runs the frontend and backend

set -e

echo "🏥 Starting Lakshmi Abha Eye Care Wellness Center..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}❌ Docker is not running. Please start Docker and try again.${NC}"
        exit 1
    fi
    echo -e "${GREEN}✅ Docker is running${NC}"
}

# Function to check if port is available
check_port() {
    local port=$1
    local service=$2
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${YELLOW}⚠️  Port $port is already in use (required for $service)${NC}"
        echo "Please stop the service using port $port and try again."
        exit 1
    fi
}

# Function to check if MongoDB container is running
check_mongodb_status() {
    if docker ps --format "table {{.Names}}" | grep -q "lakshmi_abha_mongodb"; then
        echo -e "${GREEN}✅ MongoDB container is already running${NC}"
        return 0
    else
        return 1
    fi
}

# Function to wait for MongoDB to be ready
wait_for_mongodb() {
    echo -e "${BLUE}⏳ Waiting for MongoDB to be ready...${NC}"
    max_attempts=30
    attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if docker exec lakshmi_abha_mongodb mongosh --quiet --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
            echo -e "${GREEN}✅ MongoDB is ready!${NC}"
            return 0
        fi
        
        attempt=$((attempt + 1))
        echo -e "${YELLOW}⏳ Attempt $attempt/$max_attempts - waiting for MongoDB...${NC}"
        sleep 2
    done
    
    echo -e "${RED}❌ MongoDB failed to start within the expected time${NC}"
    exit 1
}

# Function to install backend dependencies
setup_backend() {
    echo -e "${BLUE}📦 Setting up backend dependencies...${NC}"
    cd backend
    
    if [ ! -d "venv" ]; then
        echo -e "${YELLOW}🐍 Creating Python virtual environment...${NC}"
        python3 -m venv venv
    fi
    
    echo -e "${BLUE}🔧 Activating virtual environment and installing dependencies...${NC}"
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
    echo -e "${GREEN}✅ Backend dependencies installed${NC}"
}

# Function to install frontend dependencies
setup_frontend() {
    echo -e "${BLUE}📦 Setting up frontend dependencies...${NC}"
    cd frontend
    
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}📦 Installing Node.js dependencies...${NC}"
        npm install
    fi
    
    cd ..
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
}

# Function to create environment file for backend
create_env_file() {
    if [ ! -f "backend/.env" ]; then
        echo -e "${BLUE}⚙️  Creating backend environment file...${NC}"
        cat > backend/.env << EOF
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=lakshmi_abha_clinic
SECRET_KEY=your-secret-key-change-in-production-$(date +%s)
ADMIN_PASSWORD=admin123
CORS_ORIGINS=http://localhost:3000
EOF
        echo -e "${GREEN}✅ Environment file created${NC}"
    fi
}

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}🧹 Cleaning up...${NC}"
    
    # Kill background processes
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    echo -e "${GREEN}✅ Cleanup completed${NC}"
    exit 0
}

# Set up cleanup on script exit
trap cleanup SIGINT SIGTERM

# Main execution
main() {
    echo -e "${BLUE}🔍 Checking prerequisites...${NC}"
    
    # Check if Docker is running
    check_docker
    
    # Check if MongoDB container is already running
    mongodb_already_running=false
    if check_mongodb_status; then
        mongodb_already_running=true
    fi
    
    # Check if required ports are available (skip MongoDB port if container is already running)
    if [ "$mongodb_already_running" = false ]; then
        check_port 27017 "MongoDB"
    fi
    check_port 8000 "Backend API"
    check_port 3000 "Frontend"
    
    # Create environment file
    create_env_file
    
    # Install dependencies
    setup_backend
    setup_frontend
    
    echo -e "\n${BLUE}🚀 Starting services...${NC}"
    
    # Start MongoDB based on previous check
    if [ "$mongodb_already_running" = true ]; then
        echo -e "${BLUE}🗃️  Using existing MongoDB container...${NC}"
    else
        echo -e "${BLUE}🗃️  Starting MongoDB...${NC}"
        docker-compose up -d mongodb
    fi
    
    # Wait for MongoDB to be ready
    wait_for_mongodb
    
    # Start backend
    echo -e "${BLUE}🔧 Starting backend API (http://localhost:8000)...${NC}"
    cd backend
    source venv/bin/activate
    python main.py &
    BACKEND_PID=$!
    cd ..
    
    # Give backend time to start
    sleep 3
    
    # Start frontend
    echo -e "${BLUE}🌐 Starting frontend (http://localhost:3000)...${NC}"
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    
    # Display service information
    echo -e "\n${GREEN}🎉 All services are starting up!${NC}"
    echo -e "\n${BLUE}📋 Service Information:${NC}"
    echo -e "  🌐 Frontend: http://localhost:3000"
    echo -e "  🔧 Backend API: http://localhost:8000"
    echo -e "  🗃️  MongoDB: localhost:27017"
    echo -e "  📚 API Documentation: http://localhost:8000/docs"
    echo -e "\n${BLUE}🔐 Admin Credentials:${NC}"
    echo -e "  Password: admin123"
    echo -e "\n${YELLOW}💡 Tips:${NC}"
    echo -e "  • Access admin panel via the 'Admin' button on the homepage"
    echo -e "  • View API documentation at http://localhost:8000/docs"
    echo -e "  • Press Ctrl+C to stop all services"
    
    # Wait for user to stop services
    echo -e "\n${GREEN}✅ Services are running. Press Ctrl+C to stop.${NC}"
    wait
}

# Run main function
main 