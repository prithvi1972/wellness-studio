# 🚀 Screen Time Server Startup Guide

## Quick Start

### Option 1: Full Setup Script (Recommended)
```bash
./start_server.sh
```
This script will:
- ✅ Check for Python installation
- ✅ Activate virtual environment (if exists)
- ✅ Install missing dependencies
- ✅ Create database if needed
- ✅ Start the web server

### Option 2: Quick Start Script
```bash
./start.sh
```
This script will:
- ✅ Activate virtual environment (if exists)
- ✅ Start the web server directly

### Option 3: Manual Start
```bash
# Activate virtual environment (if you have one)
source venv/bin/activate  # or source .venv/bin/activate

# Install dependencies (if needed)
pip install fastapi uvicorn

# Start the server
python3 web_server.py --host 127.0.0.1 --port 8000
```

## 🌐 Access the Application

Once the server is running, open your browser and navigate to:

- **Main Dashboard**: http://localhost:8000/
- **All Entries**: http://localhost:8000/entries

## 🛠️ Troubleshooting

### Port Already in Use
If you get "address already in use" error:
```bash
# Kill existing processes
pkill -f "web_server.py"

# Or use a different port
python3 web_server.py --host 127.0.0.1 --port 8001
```

### Missing Dependencies
```bash
pip install fastapi uvicorn
```

### Database Issues
The script will automatically create the database if it doesn't exist.

## 📁 File Structure
```
screen-time/
├── start_server.sh      # Full setup script
├── start.sh            # Quick start script
├── web_server.py       # Main server file
├── data/
│   └── screen_time.db  # SQLite database
└── README.md
```

## 🔧 Environment Variables

You can set these environment variables before starting:

```bash
export SCREEN_TIME_INTERVAL=300  # Logging interval in seconds (default: 300)
export SCREEN_TIME_HOST=0.0.0.0  # Server host (default: 127.0.0.1)
export SCREEN_TIME_PORT=8000     # Server port (default: 8000)
```

## 📝 Logs

The server will show logs in the terminal. For production use, consider redirecting logs to a file:

```bash
./start_server.sh > server.log 2>&1 &
```
