# Screen Time Tracker - Knowledge Base

This knowledge base contains comprehensive documentation about the Screen Time Tracker system, designed to provide context for LLMs and coding agents.

## 📁 Structure

- **architecture/** - System architecture and design patterns
- **api/** - API documentation and endpoints
- **deployment/** - Deployment and configuration guides
- **development/** - Development setup and guidelines

## 🎯 Quick Overview

The Screen Time Tracker is a comprehensive system for monitoring and visualizing screen usage time. It consists of:

1. **Core Components** - Database management, tracking logic, configuration
2. **Services Layer** - Data service, sync service, Git integration
3. **Daemon System** - Background process for continuous logging
4. **Web Interface** - Dashboard and API for data visualization
5. **CLI Tools** - Command-line interface for management

## 🏗️ Architecture

### Design Patterns Used

- **Singleton** - Configuration management
- **Repository** - Database operations
- **Strategy** - Activity logging strategies
- **Observer** - Daemon event handling
- **Command** - CLI command execution
- **Facade** - Service layer abstraction
- **MVC** - Web interface structure

### Package Structure

```
src/screen_time/
├── core/           # Core business logic
├── services/       # Service layer
├── daemon/         # Background daemon
├── web/            # Web interface
├── cli/            # Command-line interface
└── utils/          # Utility functions
```

## 🔧 Key Features

- **Continuous Logging** - Background daemon logs screen activity
- **Web Dashboard** - Interactive charts and statistics
- **Auto-Sync** - Automatic Git synchronization
- **Configurable** - Environment-based configuration
- **RESTful API** - Programmatic access to data
- **Data Export** - JSON export functionality

## 📊 Data Model

### ScreenTimeEntry
- `id` - Primary key
- `timestamp` - When activity occurred
- `session_start` - Session start time
- `session_end` - Session end time
- `duration_seconds` - Activity duration
- `activity_type` - Type of activity
- `created_at` - Record creation time

### RuntimeConfig
- `id` - Primary key
- `config_key` - Configuration key
- `config_value` - Configuration value
- `description` - Human-readable description
- `updated_at` - Last update time
- `created_at` - Creation time

## 🚀 Getting Started

### Installation
```bash
cd screen-time
pip install -r requirements.txt
```

### Configuration
Set environment variables or edit `config.env`:
```bash
SCREEN_TIME_INTERVAL=300  # 5 minutes
AUTO_SYNC_INTERVAL_HOURS=6
WEB_HOST=127.0.0.1
WEB_PORT=8000
```

### Running
```bash
# Start daemon
python -m screen_time.cli.main daemon start

# Start web server
python -m screen_time.cli.main web start

# Check status
python -m screen_time.cli.main daemon status
```

## 📚 Documentation

- [Architecture Overview](architecture/overview.md)
- [API Reference](api/reference.md)
- [Deployment Guide](deployment/guide.md)
- [Development Setup](development/setup.md)
