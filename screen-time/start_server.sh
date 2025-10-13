#!/bin/bash

# Screen Time Web Server Startup Script
# This script starts the web server with proper environment setup

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo -e "${BLUE}🚀 Starting Screen Time Web Server...${NC}"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 is not installed or not in PATH${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}📦 Activating virtual environment...${NC}"
    source venv/bin/activate
    echo -e "${GREEN}✅ Virtual environment activated${NC}"
elif [ -d ".venv" ]; then
    echo -e "${YELLOW}📦 Activating virtual environment...${NC}"
    source .venv/bin/activate
    echo -e "${GREEN}✅ Virtual environment activated${NC}"
else
    echo -e "${YELLOW}⚠️  No virtual environment found, using system Python${NC}"
fi

# Check if required packages are installed
echo -e "${BLUE}🔍 Checking dependencies...${NC}"
python3 -c "import fastapi, uvicorn, sqlite3, jinja2" 2>/dev/null || {
    echo -e "${RED}❌ Required packages not found. Installing...${NC}"
    # Try pip3 first, then pip, then python3 -m pip
    if [ -f "requirements.txt" ]; then
        if command -v pip3 &> /dev/null; then
            pip3 install -r requirements.txt
        elif command -v pip &> /dev/null; then
            pip install -r requirements.txt
        else
            python3 -m pip install -r requirements.txt
        fi
    else
        if command -v pip3 &> /dev/null; then
            pip3 install fastapi uvicorn jinja2
        elif command -v pip &> /dev/null; then
            pip install fastapi uvicorn jinja2
        else
            python3 -m pip install fastapi uvicorn jinja2
        fi
    fi
    echo -e "${GREEN}✅ Dependencies installed${NC}"
}

# Check if database exists
if [ ! -f "data/screen_time.db" ]; then
    echo -e "${YELLOW}⚠️  Database not found. Creating...${NC}"
    mkdir -p data
    python3 -c "
import sqlite3
conn = sqlite3.connect('data/screen_time.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS screen_time_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME NOT NULL,
        session_start DATETIME,
        session_end DATETIME,
        duration_seconds INTEGER,
        activity_type TEXT DEFAULT 'screen_active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS runtime_config (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        config_key TEXT UNIQUE NOT NULL,
        config_value TEXT,
        description TEXT,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')
conn.commit()
conn.close()
print('Database created successfully')
"
    echo -e "${GREEN}✅ Database created${NC}"
fi

# Start the server
echo -e "${GREEN}🌐 Starting web server on http://127.0.0.1:8000${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}"
echo ""

# Start the server with proper error handling
python3 web_server.py --host 127.0.0.1 --port 8000
