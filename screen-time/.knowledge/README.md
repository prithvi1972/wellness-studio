# Screen Time Tracker - Knowledge Base

This knowledge base contains comprehensive documentation about the Screen Time Tracker project, designed to provide context for LLMs and coding agents working on this codebase.

## 📚 Contents

### Architecture & Design
- **[Architecture Overview](architecture/overview.md)** - System design, patterns, and structure
- **[Refactoring Summary](REFACTORING_SUMMARY.md)** - Code organization and improvements

### API & Integration
- **[API Reference](api/reference.md)** - Complete API documentation
- **[Database Schema](database/schema.md)** - Database structure and relationships

### Development & Maintenance
- **[Development Guide](development/guide.md)** - Setup, testing, and contribution guidelines
- **[Troubleshooting](troubleshooting/common_issues.md)** - Common problems and solutions

### Operations & Deployment
- **[Daemon Management](operations/daemon.md)** - Daemon setup, monitoring, and maintenance
- **[Web Server](operations/web_server.md)** - Web interface setup and configuration

## 🎯 Quick Reference

### Key Files
- `daemon.py` - Main daemon script with single instance enforcement
- `screentime` - Daemon management script
- `src/screen_time/` - Refactored source code with clean architecture
- `config.env` - Configuration settings
- `data/screen_time.db` - SQLite database

### Key Commands
```bash
# Daemon management
./screentime start|stop|restart|status|ensure

# Web server
python -m src.screen_time.web.server

# Health monitoring
./monitor_daemon.sh
```

### Key Features
- **Single Instance Daemon**: Prevents multiple daemon processes
- **5-Minute Logging**: Configurable screen activity tracking
- **Web Dashboard**: Interactive charts and data visualization
- **Automatic Sync**: Git-based data synchronization
- **Robust Management**: Comprehensive daemon control

## 🏗️ Architecture Highlights

### Design Patterns
- **Singleton**: Configuration management
- **Repository**: Database operations
- **Strategy**: Sync and activity logging
- **Observer**: Daemon event handling
- **Command**: CLI operations
- **Facade**: Service layer abstraction
- **MVC**: Web interface organization

### Key Components
- **Core Layer**: Database, models, configuration
- **Services Layer**: Business logic, data access, synchronization
- **Daemon Layer**: Background process management
- **Web Layer**: FastAPI server and UI components
- **CLI Layer**: Command-line interface

## 🔧 Development Context

### Code Quality
- Clean, well-organized codebase
- Comprehensive error handling
- Type hints throughout
- Comprehensive logging
- Single responsibility principle

### Testing
- Unit tests for core functionality
- Integration tests for daemon
- Web server testing
- Database operation testing

### Maintenance
- Regular health monitoring
- Automatic daemon restart
- Log rotation and cleanup
- Database maintenance

## 📊 Data Flow

1. **Daemon** logs screen activity every 5 minutes
2. **Database** stores activity data in SQLite
3. **Web Server** provides API and dashboard
4. **Sync Service** periodically commits data to Git
5. **Monitoring** ensures daemon health

## 🚀 Getting Started

1. **Setup**: Follow main README installation steps
2. **Start Daemon**: `./screentime start`
3. **Start Web Server**: `python -m src.screen_time.web.server`
4. **Access Dashboard**: Open http://localhost:8000
5. **Monitor**: Use `./screentime status` and `./monitor_daemon.sh`

## 📝 Recent Changes

### Final Cleanup (Latest)
- Consolidated daemon scripts into single `daemon.py`
- Removed redundant files and scripts
- Updated all documentation
- Implemented single instance enforcement
- Cleaned up file structure and naming

### Refactoring
- Reorganized code into `src/` directory
- Implemented design patterns
- Created service layer architecture
- Added comprehensive error handling
- Improved code quality and maintainability

## 🤝 Contributing

When working on this codebase:
1. Review the architecture documentation
2. Follow the established patterns
3. Maintain code quality standards
4. Update documentation as needed
5. Test thoroughly before committing

## 📞 Support

For questions or issues:
1. Check the troubleshooting guide
2. Review the architecture documentation
3. Check daemon logs: `logs/daemon.log`
4. Check web server logs: `logs/web_server.log`
5. Use the management scripts for daemon control