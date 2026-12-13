#!/bin/bash

# AgentConnect Setup Script
# This script sets up and runs the complete AgentConnect application

set -e

echo "=== AgentConnect Setup ==="
echo ""

# Check for required tools
echo "Checking for required tools..."
command -v python3 >/dev/null 2>&1 || { echo "Python 3 is required but not installed."; exit 1; }
command -v node >/dev/null 2>&1 || { echo "Node.js is required but not installed."; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "npm is required but not installed."; exit 1; }
command -v psql >/dev/null 2>&1 || { echo "PostgreSQL client is required but not installed."; exit 1; }

echo "All required tools found!"
echo ""

# Setup directory structure
echo "Setting up directory structure..."
mkdir -p backend
mkdir -p frontend
echo "Directories created."
echo ""

# Setup Backend
echo "=== Setting up Backend ==="
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created."
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r ../backend/requirements.txt
echo "Python dependencies installed."

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp ../backend/.env.example .env
    echo "Please edit .env with your configuration:"
    echo "  - DATABASE_URL: PostgreSQL connection string"
    echo "  - GEMINI_API_KEY: Google Gemini API key"
    cat .env
fi

# Run database migrations
echo "Running database migrations..."
flask db init || true
flask db migrate -m "Initial migration" || true
flask db upgrade || true

# Seed sample data
echo "Seeding sample data..."
python seeds/seed_data.py

echo "Backend setup complete!"
echo ""

# Setup Frontend
echo "=== Setting up Frontend ==="
cd ../frontend

# Install npm dependencies
echo "Installing npm dependencies..."
npm install

# Build frontend
echo "Building frontend..."
npm run build

echo "Frontend setup complete!"
echo ""

# Start Backend
echo "=== Starting Backend ==="
cd ../backend
source venv/bin/activate
echo "Starting Flask backend server on http://localhost:5000..."
flask run --host=0.0.0.0 --port=5000
