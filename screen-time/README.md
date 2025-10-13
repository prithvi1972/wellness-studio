# Screen Time Tracker

A comprehensive screen time tracking system with web dashboard, automatic data synchronization, and robust daemon management.

## 🚀 Features

- **Real-time Screen Time Tracking**: Logs screen activity every 5 minutes
- **Web Dashboard**: Interactive web interface with charts and data visualization
- **Single Instance Daemon**: Ensures exactly one daemon process is always running
- **Automatic Data Sync**: Git-based data synchronization with configurable intervals
- **Robust Management**: Comprehensive daemon control with health monitoring
- **Clean Architecture**: Well-organized codebase with design patterns and best practices

## 📁 Project Structure

```
screen-time/
├── daemon.py                    # Main daemon script with single instance enforcement
├── web_server.py               # FastAPI web server
├── screentime                  # Daemon management script
├── start_server.sh             # Full setup script for web server
├── start.sh                    # Quick start script for web server
├── config.env                  # Configuration file
├── requirements.txt            # Python dependencies
├── professional_dashboard.html # Main dashboard UI
├── professional_entries.html   # Entries page UI
├── com.prithvi.screentime.plist # macOS LaunchAgent configuration
├── data/
│   └── screen_time.db         # SQLite database (committed to git)
├── logs/                       # Log files (gitignored)
│   ├── daemon.log
│   ├── daemon.pid
│   └── web_server.log
├── README.md                   # This file
├── DAEMON_README.md           # Daemon-specific documentation
└── STARTUP_README.md          # Server startup documentation
```

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd wellness-studio/screen-time
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure settings** (optional):
   ```bash
   # Edit config.env to customize settings
   nano config.env
   ```

## 🚀 Quick Start

### Start the Daemon
```bash
# Start the screen time daemon
./screentime start

# Check daemon status
./screentime status

# Ensure daemon is running (start if not)
./screentime ensure
```

### Web Dashboard
```bash
# Option 1: Full setup (recommended)
./start_server.sh

# Option 2: Quick start
./start.sh

# Option 3: Manual start
python3 web_server.py --host 127.0.0.1 --port 8000

# Open browser to http://localhost:8000
```

## 📊 Usage

### Daemon Management

```bash
# Start daemon
./screentime start

# Stop daemon
./screentime stop

# Restart daemon
./screentime restart

# Check status
./screentime status

# Ensure daemon is running
./screentime ensure

# Kill all daemon processes (emergency)
./screentime kill-all
```

### Web Interface

- **Dashboard**: `http://localhost:8000` - Main dashboard with charts and statistics
- **Entries**: `http://localhost:8000/entries` - Detailed view of all screen time entries
- **API**: `http://localhost:8000/api/` - REST API endpoints for data access

### Monitoring

```bash
# Check daemon status
./screentime status

# View daemon logs
tail -f logs/daemon.log

# View web server logs
tail -f logs/web_server.log
```

## ⚙️ Configuration

Edit `config.env` to customize settings:

```bash
# Logging interval in seconds (300 = 5 minutes)
SCREEN_TIME_INTERVAL=300

# Auto-sync interval in hours
AUTO_SYNC_INTERVAL_HOURS=6

# Database path
DATABASE_PATH=data/screen_time.db

# Log level
LOG_LEVEL=INFO
```

## 🗄️ Database Schema

### screen_time_logs
- `id` - Primary key
- `timestamp` - Activity timestamp
- `session_start` - Session start time
- `session_end` - Session end time
- `duration_seconds` - Activity duration
- `activity_type` - Type of activity (default: 'screen_active')
- `created_at` - Record creation time

### runtime_config
- `id` - Primary key
- `config_key` - Configuration key
- `config_value` - Configuration value
- `description` - Configuration description
- `updated_at` - Last update time
- `created_at` - Creation time

## 🔧 Development

### Architecture

The project follows a clean, layered architecture:

- **Core Layer**: Database, models, configuration
- **Services Layer**: Business logic, data access, synchronization
- **Daemon Layer**: Background process management
- **Web Layer**: FastAPI server and UI components
- **CLI Layer**: Command-line interface

### Design Patterns

- **Singleton**: Configuration management
- **Repository**: Database operations
- **Strategy**: Sync and activity logging
- **Observer**: Daemon event handling
- **Command**: CLI operations
- **Facade**: Service layer abstraction
- **MVC**: Web interface organization

### Development Setup

```bash
# Install dependencies
pip3 install -r requirements.txt

# Start daemon
./screentime start

# Start web server
./start_server.sh
```

## 📚 Documentation

- **README.md**: This main documentation file
- **DAEMON_README.md**: Detailed daemon management documentation
- **STARTUP_README.md**: Web server startup and configuration guide

## 🚨 Troubleshooting

### Daemon Issues

```bash
# Check if daemon is running
./screentime status

# View daemon logs
tail -f logs/daemon.log

# Kill all daemon processes
./screentime kill-all

# Restart daemon
./screentime restart
```

### Database Issues

```bash
# Check database integrity
sqlite3 data/screen_time.db "PRAGMA integrity_check;"

# View recent entries
sqlite3 data/screen_time.db "SELECT * FROM screen_time_logs ORDER BY id DESC LIMIT 10;"

# Reset database (WARNING: deletes all data)
rm data/screen_time.db
```

### Web Server Issues

```bash
# Check web server logs
tail -f logs/web_server.log

# Test API endpoints
curl http://localhost:8000/api/stats/summary
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with Python, FastAPI, and SQLite
- Web interface uses Bootstrap and Chart.js
- Designed with clean architecture principles
- Implements robust daemon management patterns