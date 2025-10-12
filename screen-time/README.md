# Screen Time Tracker

A comprehensive screen time tracking system with web dashboard, daemon service, and automated data synchronization.

## 🚀 Features

- **Continuous Logging** - Background daemon logs screen activity at configurable intervals
- **Web Dashboard** - Interactive charts and statistics with real-time updates
- **Auto-Sync** - Automatic Git synchronization of data
- **RESTful API** - Programmatic access to all data and statistics
- **Configurable** - Environment-based configuration system
- **Data Export** - JSON export functionality
- **CLI Tools** - Command-line interface for management

## 🏗️ Architecture

The system follows a layered architecture with clear separation of concerns:

- **Core Layer** - Database management, tracking logic, configuration
- **Services Layer** - Data service, sync service, Git integration  
- **Daemon Layer** - Background process with observer pattern
- **Web Layer** - FastAPI application with MVC structure
- **CLI Layer** - Command-line interface for management

### Design Patterns Used

- **Singleton** - Configuration management
- **Repository** - Database operations
- **Strategy** - Activity logging strategies
- **Observer** - Daemon event handling
- **Command** - CLI command execution
- **Facade** - Service layer abstraction
- **MVC** - Web interface structure

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Git (for auto-sync functionality)

### Install from Source

```bash
# Clone the repository
git clone https://github.com/prithvi1972/wellness-studio.git
cd wellness-studio/screen-time

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## ⚙️ Configuration

Create a `config.env` file or set environment variables:

```bash
# Logging interval in seconds (300 = 5 minutes)
SCREEN_TIME_INTERVAL=300

# Auto-sync interval in hours
AUTO_SYNC_INTERVAL_HOURS=6

# Web server configuration
WEB_HOST=127.0.0.1
WEB_PORT=8000

# Database configuration
DATABASE_PATH=data/screen_time.db
```

## 🚀 Quick Start

### 1. Start the Daemon

```bash
# Start daemon with default settings
screen-time daemon start

# Start with custom interval (5 minutes)
screen-time daemon start --interval 300

# Start as background daemon
screen-time daemon start --daemon

# Install as system service (auto-start on boot)
screen-time daemon install
```

### 2. Start the Web Server

```bash
# Start web server
screen-time web start

# Start on different host/port
screen-time web start --host 0.0.0.0 --port 8080

# Start in debug mode
screen-time web start --debug
```

### 3. Access the Dashboard

Open your browser and navigate to:
- **Dashboard**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Entries Table**: http://localhost:8000/entries

## 📊 Usage

### CLI Commands

```bash
# Daemon management
screen-time daemon start [--interval SECONDS] [--daemon] [--install]
screen-time daemon stop
screen-time daemon restart [--interval SECONDS]
screen-time daemon status
screen-time daemon install
screen-time daemon uninstall

# Web server management
screen-time web start [--host HOST] [--port PORT] [--debug]
screen-time web stop
screen-time web status
```

### API Usage

```python
import requests

# Get summary statistics
response = requests.get('http://localhost:8000/api/stats/summary?days=7')
stats = response.json()

# Log screen activity
response = requests.post('http://localhost:8000/api/log', 
                        json={'activity_type': 'screen_active', 'duration_seconds': 300})

# Get recent entries
response = requests.get('http://localhost:8000/api/entries?days=30&limit=50')
entries = response.json()
```

### cURL Examples

```bash
# Get summary stats
curl "http://localhost:8000/api/stats/summary?days=7"

# Log activity
curl -X POST "http://localhost:8000/api/log" \
     -H "Content-Type: application/json" \
     -d '{"activity_type": "screen_active", "duration_seconds": 300}'

# Get entries
curl "http://localhost:8000/api/entries?days=30&limit=50"
```

## 📁 Project Structure

```
screen-time/
├── src/screen_time/          # Main package
│   ├── core/                 # Core business logic
│   ├── services/             # Service layer
│   ├── daemon/               # Background daemon
│   ├── web/                  # Web interface
│   ├── cli/                  # Command-line interface
│   └── utils/                # Utility functions
├── data/                     # Database files
├── logs/                     # Log files
├── .knowledge/               # Knowledge base
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup
└── README.md                 # This file
```

## 🔧 Development

### Setup Development Environment

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/

# Lint code
flake8 src/

# Type checking
mypy src/
```

### Adding New Features

1. **New Activity Types**: Implement `ActivityStrategy` in `core/tracker.py`
2. **New API Endpoints**: Add to `web/api.py`
3. **New CLI Commands**: Add to `cli/` directory
4. **New Services**: Add to `services/` directory

## 📚 Documentation

Comprehensive documentation is available in the `.knowledge/` directory:

- [Architecture Overview](.knowledge/architecture/overview.md)
- [API Reference](.knowledge/api/reference.md)
- [Deployment Guide](.knowledge/deployment/guide.md)
- [Development Setup](.knowledge/development/setup.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🐛 Troubleshooting

### Common Issues

1. **Daemon won't start**: Check if port is already in use
2. **Database errors**: Verify database file permissions
3. **Git sync fails**: Check Git configuration and remote URL
4. **Web server errors**: Check host/port configuration

### Logs

Check log files for detailed error information:
- Daemon logs: `logs/daemon.log`
- Web server logs: `logs/web_server.log`

### Support

For issues and questions:
- Create an issue on GitHub
- Check the knowledge base documentation
- Review log files for error details

## 🎯 Roadmap

- [ ] Authentication and user management
- [ ] Mobile app integration
- [ ] Advanced analytics and insights
- [ ] Data backup and restore
- [ ] Multi-user support
- [ ] Plugin system for custom activity types
- [ ] Real-time notifications
- [ ] Data visualization improvements