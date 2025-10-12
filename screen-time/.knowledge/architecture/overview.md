# Screen Time Tracker - Architecture Overview

## 🏗️ System Architecture

The Screen Time Tracker follows a clean, layered architecture with clear separation of concerns and well-defined interfaces between components.

## 📁 Project Structure

```
screen-time/
├── daemon.py                 # Main daemon script (single instance)
├── screentime               # Daemon management script
├── monitor_daemon.sh        # Health monitoring script
├── config.env               # Configuration settings
├── requirements.txt         # Python dependencies
├── setup.py                 # Package installation
├── data/
│   └── screen_time.db      # SQLite database
├── logs/                    # Log files
├── src/                     # Source code (clean architecture)
│   └── screen_time/
│       ├── core/           # Core functionality
│       │   ├── config.py   # Configuration management
│       │   ├── database.py # Database operations
│       │   ├── models.py   # Data models
│       │   └── tracker.py  # Core tracking logic
│       ├── services/       # Business logic services
│       │   ├── data.py     # Data access service
│       │   ├── git.py      # Git operations
│       │   └── sync.py     # Synchronization service
│       ├── daemon/         # Daemon management
│       │   ├── daemon.py   # Daemon implementation
│       │   └── manager.py  # Daemon management
│       ├── web/            # Web server and UI
│       │   ├── server.py   # FastAPI server
│       │   ├── static/     # Static assets
│       │   └── templates/  # HTML templates
│       └── cli/            # Command line interface
│           └── main.py     # CLI entry point
└── .knowledge/             # Comprehensive documentation
```

## 🎯 Design Patterns

### 1. Singleton Pattern
**Used in**: Configuration management
**Purpose**: Ensure single configuration instance across the application
**Implementation**: `Config` class in `core/config.py`

### 2. Repository Pattern
**Used in**: Database operations
**Purpose**: Abstract database access and provide consistent interface
**Implementation**: `DatabaseManager` class in `core/database.py`

### 3. Strategy Pattern
**Used in**: Sync operations and activity logging
**Purpose**: Allow different sync strategies and logging approaches
**Implementation**: `SyncStrategy` classes in `services/sync.py`

### 4. Observer Pattern
**Used in**: Daemon event handling
**Purpose**: Notify observers of daemon events
**Implementation**: `DaemonObserver` interface in `daemon/daemon.py`

### 5. Command Pattern
**Used in**: CLI operations
**Purpose**: Encapsulate operations as objects
**Implementation**: CLI commands in `cli/main.py`

### 6. Facade Pattern
**Used in**: Service layer
**Purpose**: Provide simplified interface to complex subsystems
**Implementation**: `DataService` class in `services/data.py`

### 7. MVC Pattern
**Used in**: Web interface
**Purpose**: Separate concerns in web application
**Implementation**: FastAPI routes, Jinja2 templates, and JavaScript

## 🔄 Data Flow

### 1. Screen Activity Tracking
```
Daemon Process → ScreenTimeTracker → Database
     ↓
Log Entry Created
```

### 2. Web Dashboard Access
```
Web Browser → FastAPI Server → DataService → Database
     ↓
JSON Response → Charts & UI
```

### 3. Data Synchronization
```
SyncService → GitManager → Git Repository
     ↓
Data Committed & Pushed
```

### 4. Health Monitoring
```
Monitor Script → Management Script → Daemon Process
     ↓
Status Check & Auto-restart
```

## 🧩 Component Details

### Core Layer (`src/screen_time/core/`)

#### Configuration (`config.py`)
- **Purpose**: Centralized configuration management
- **Features**: Environment variable loading, validation, defaults
- **Pattern**: Singleton

#### Database (`database.py`)
- **Purpose**: Database connection and operation management
- **Features**: Connection pooling, transaction management, schema creation
- **Pattern**: Repository

#### Models (`models.py`)
- **Purpose**: Data structure definitions
- **Features**: Type hints, validation, serialization
- **Pattern**: Data Transfer Object

#### Tracker (`tracker.py`)
- **Purpose**: Core screen time tracking logic
- **Features**: Activity logging, session management
- **Pattern**: Service

### Services Layer (`src/screen_time/services/`)

#### Data Service (`data.py`)
- **Purpose**: Business logic for data operations
- **Features**: Aggregation, filtering, statistics
- **Pattern**: Facade

#### Git Service (`git.py`)
- **Purpose**: Git operations and repository management
- **Features**: Commit, push, status checking
- **Pattern**: Service

#### Sync Service (`sync.py`)
- **Purpose**: Data synchronization coordination
- **Features**: Time-based sync, change detection
- **Pattern**: Strategy

### Daemon Layer (`src/screen_time/daemon/`)

#### Daemon (`daemon.py`)
- **Purpose**: Background process implementation
- **Features**: Single instance enforcement, signal handling, logging
- **Pattern**: Observer

#### Manager (`manager.py`)
- **Purpose**: Daemon lifecycle management
- **Features**: Start/stop/restart, health checking
- **Pattern**: Manager

### Web Layer (`src/screen_time/web/`)

#### Server (`server.py`)
- **Purpose**: FastAPI web server
- **Features**: REST API, web dashboard, real-time updates
- **Pattern**: MVC

#### Static Assets (`static/`)
- **Purpose**: CSS, JavaScript, and other static files
- **Features**: Responsive design, interactive charts
- **Pattern**: MVC (View)

#### Templates (`templates/`)
- **Purpose**: HTML templates for web pages
- **Features**: Jinja2 templating, dynamic content
- **Pattern**: MVC (View)

### CLI Layer (`src/screen_time/cli/`)

#### Main (`main.py`)
- **Purpose**: Command-line interface entry point
- **Features**: Argument parsing, command dispatch
- **Pattern**: Command

## 🔒 Single Instance Enforcement

### PID File Locking
- **Mechanism**: Exclusive file locking using `fcntl.LOCK_EX`
- **Purpose**: Prevent multiple daemon instances
- **Implementation**: `_acquire_pid_file()` method

### Process Validation
- **Mechanism**: Check if PID is actually running
- **Purpose**: Detect stale processes
- **Implementation**: `_is_other_instance_running()` method

### Graceful Shutdown
- **Mechanism**: Signal handling and cleanup
- **Purpose**: Ensure proper resource cleanup
- **Implementation**: Signal handlers and `atexit` registration

## 📊 Database Design

### Tables

#### screen_time_logs
- **Purpose**: Store screen activity data
- **Key Fields**: id, timestamp, activity_type, duration_seconds
- **Indexes**: timestamp, activity_type

#### runtime_config
- **Purpose**: Store runtime configuration
- **Key Fields**: config_key, config_value, updated_at
- **Indexes**: config_key

### Relationships
- **One-to-Many**: Configuration can have multiple values over time
- **No Foreign Keys**: Simple, denormalized design for performance

## 🚀 Performance Considerations

### Database
- **SQLite**: Lightweight, file-based database
- **Indexes**: Optimized for common queries
- **Connection Pooling**: Efficient connection management

### Daemon
- **Sleep-based**: Minimal CPU usage between intervals
- **Single Instance**: Prevents resource conflicts
- **Logging**: Configurable log levels

### Web Server
- **FastAPI**: High-performance async framework
- **Static Files**: Efficient static file serving
- **Caching**: Browser caching for static assets

## 🔧 Configuration Management

### Environment Variables
- **SCREEN_TIME_INTERVAL**: Logging interval in seconds
- **AUTO_SYNC_INTERVAL_HOURS**: Sync interval in hours
- **DATABASE_PATH**: Database file path
- **LOG_LEVEL**: Logging verbosity

### Configuration File
- **config.env**: Human-readable configuration
- **Validation**: Type checking and range validation
- **Defaults**: Sensible default values

## 🧪 Testing Strategy

### Unit Tests
- **Core Components**: Database, configuration, models
- **Services**: Data access, sync, git operations
- **Daemon**: Process management, signal handling

### Integration Tests
- **End-to-End**: Full daemon lifecycle
- **Web API**: HTTP endpoints and responses
- **Database**: Data persistence and retrieval

### Monitoring
- **Health Checks**: Daemon status and responsiveness
- **Log Analysis**: Error detection and alerting
- **Performance**: Resource usage and response times

## 🔄 Deployment Considerations

### Development
- **Local Database**: SQLite for simplicity
- **Manual Start**: Scripts for development workflow
- **Debug Logging**: Verbose logging for troubleshooting

### Production
- **Process Management**: Systemd/LaunchAgent integration
- **Log Rotation**: Prevent log file growth
- **Monitoring**: Automated health checks
- **Backup**: Database and configuration backup

## 📈 Scalability

### Current Limitations
- **Single Database**: SQLite file-based storage
- **Single Instance**: One daemon process per machine
- **Local Storage**: No distributed storage

### Future Enhancements
- **Database Sharding**: Monthly/yearly database files
- **Distributed Daemon**: Multiple machine support
- **Cloud Storage**: Remote data synchronization
- **Microservices**: Separate services for different functions

## 🛡️ Security Considerations

### Data Protection
- **Local Storage**: Data stored locally on user's machine
- **No Network**: Daemon doesn't require network access
- **File Permissions**: Proper file system permissions

### Web Interface
- **Local Only**: Web server binds to localhost
- **No Authentication**: Simple local access
- **Input Validation**: Proper input sanitization

### Git Integration
- **SSH Keys**: Secure Git authentication
- **Private Repository**: User controls data visibility
- **Encrypted Transport**: HTTPS/SSH for Git operations