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
├── daemon.py                 # Main daemon script with single instance enforcement
├── screentime               # Daemon management script
├── monitor_daemon.sh        # Health monitoring script
├── config.env               # Configuration file
├── requirements.txt         # Python dependencies
├── setup.py                 # Package installation
├── data/
│   └── screen_time.db      # SQLite database
├── logs/                    # Log files
├── src/                     # Source code (refactored architecture)
│   └── screen_time/
│       ├── core/           # Core functionality
│       ├── services/       # Business logic services
│       ├── daemon/         # Daemon management
│       ├── web/            # Web server and UI
│       └── cli/            # Command line interface
└── .knowledge/             # Comprehensive documentation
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
# Start the web server
python -m src.screen_time.web.server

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
# Run health check
./monitor_daemon.sh

# Add to crontab for automatic monitoring (every 5 minutes)
crontab -e
# Add: */5 * * * * /path/to/screen-time/monitor_daemon.sh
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

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_daemon.py
```

## 📚 Documentation

Comprehensive documentation is available in the `.knowledge/` directory:

- **Architecture Overview**: System design and patterns
- **API Reference**: Complete API documentation
- **Refactoring Summary**: Code organization and improvements
- **Usage Examples**: Common use cases and workflows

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