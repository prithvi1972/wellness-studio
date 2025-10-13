#!/bin/bash

# Quick start script for Screen Time Web Server
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Check if dependencies are installed
python3 -c "import fastapi, uvicorn, jinja2" 2>/dev/null || {
    echo "Installing missing dependencies..."
    if command -v pip3 &> /dev/null; then
        pip3 install fastapi uvicorn jinja2
    else
        python3 -m pip install fastapi uvicorn jinja2
    fi
}

# Start the server
python3 web_server.py --host 127.0.0.1 --port 8000
