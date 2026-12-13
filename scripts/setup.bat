@echo off
REM AgentConnect Setup Script for Windows
REM This script sets up and runs the complete AgentConnect application

echo === AgentConnect Setup ===
echo.

REM Check for required tools
where python >nul 2>nul || (echo Python 3 is required but not installed. && exit /b 1)
where node >nul 2>nul || (echo Node.js is required but not installed. && exit /b 1)
where npm >nul 2>nul || (echo npm is required but not installed. && exit /b 1)
where psql >nul 2>nul || (echo PostgreSQL client is required but not installed. && exit /b 1)

echo All required tools found!
echo.

REM Setup directory structure
echo Setting up directory structure...
if not exist "backend" mkdir backend
if not exist "frontend" mkdir frontend
if not exist "database" mkdir database
echo Directories created.
echo.

REM Setup Backend
echo === Setting up Backend ===
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
    echo Virtual environment created.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install Python dependencies
echo Installing Python dependencies...
pip install --upgrade pip
pip install -r ..\backend\requirements.txt
echo Python dependencies installed.

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo Creating .env file...
    copy ..\backend\.env.example .env
    echo Please edit .env with your configuration:
    echo   - DATABASE_URL: PostgreSQL connection string
    echo   - GEMINI_API_KEY: Google Gemini API key
    type .env
)

REM Run database migrations
echo Running database migrations...
flask db init 2>nul
flask db migrate -m "Initial migration" 2>nul
flask db upgrade 2>nul

REM Seed sample data
echo Seeding sample data...
python seeds\seed_data.py

echo Backend setup complete!
echo.

REM Setup Frontend
echo === Setting up Frontend ===
cd ..\frontend

REM Install npm dependencies
echo Installing npm dependencies...
npm install

REM Build frontend
echo Building frontend...
npm run build

echo Frontend setup complete!
echo.

REM Start Backend
echo === Starting Backend ===
cd ..\backend
call venv\Scripts\activate.bat
echo Starting Flask backend server on http://localhost:5000...
flask run --host=0.0.0.0 --port=5000
