# Screen Time Daemon Management

This document provides comprehensive information about the Screen Time Daemon system, including setup, management, and troubleshooting.

## 🚀 Overview

The Screen Time Daemon is a robust, single-instance background process that tracks screen activity and logs it to a SQLite database. It features:

- **Single Instance Enforcement**: Prevents multiple daemon processes from running simultaneously
- **Configurable Intervals**: Logs activity every 5 minutes by default (configurable)
- **Robust Management**: Comprehensive control with health monitoring
- **Automatic Cleanup**: Handles PID files and process cleanup gracefully

## 📁 Files

- `daemon.py` - Main daemon script with single instance enforcement
- `screentime` - Management script for daemon control
- `monitor_daemon.sh` - Health monitoring script
- `config.env` - Configuration file
- `logs/daemon.log` - Daemon log file
- `logs/daemon.pid` - Process ID file

## 🛠️ Quick Start

### Start Daemon
```bash
./screentime start
```

### Check Status
```bash
./screentime status
```

### Stop Daemon
```bash
./screentime stop
```

### Restart Daemon
```bash
./screentime restart
```

## 📋 Management Commands

| Command | Description |
|---------|-------------|
| `start` | Start the daemon (fails if already running) |
| `stop` | Stop the daemon gracefully |
| `restart` | Stop and start the daemon |
| `status` | Show daemon status and recent logs |
| `ensure` | Ensure daemon is running (start if not) |
| `kill-all` | Kill all daemon processes (emergency) |

## ⚙️ Configuration

Edit `config.env` to customize daemon behavior:

```bash
# Logging interval in seconds (300 = 5 minutes)
SCREEN_TIME_INTERVAL=300

# Auto-sync interval in hours
AUTO_SYNC_INTERVAL_HOURS=6

# Database path
DATABASE_PATH=data/screen_time.db

# Log level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO
```

## 🔒 Single Instance Enforcement

The daemon uses multiple mechanisms to ensure only one instance runs:

### PID File Locking
- Creates an exclusive lock on the PID file
- Prevents multiple instances from starting
- Automatically detects and removes stale PID files

### Process Validation
- Verifies the PID is actually running
- Checks for zombie or orphaned processes
- Cleans up stale process references

### Graceful Shutdown
- Handles SIGTERM and SIGINT signals
- Performs cleanup on exit
- Removes PID files automatically

## 📊 Monitoring

### Health Check
```bash
# Run health check
./monitor_daemon.sh

# Check daemon status
./screentime status
```

### Log Monitoring
```bash
# View real-time logs
tail -f logs/daemon.log

# View recent logs
tail -20 logs/daemon.log

# Search logs
grep "ERROR" logs/daemon.log
```

### Process Monitoring
```bash
# Check if daemon is running
ps aux | grep daemon.py

# Check PID file
cat logs/daemon.pid
```

## 🚨 Troubleshooting

### Daemon Won't Start

**Problem**: Daemon fails to start with "Another instance is running" error

**Solution**:
```bash
# Check for stale processes
ps aux | grep daemon.py

# Kill all daemon processes
./screentime kill-all

# Try starting again
./screentime start
```

### Daemon Stops Unexpectedly

**Problem**: Daemon stops running without apparent reason

**Solution**:
```bash
# Check logs for errors
tail -50 logs/daemon.log

# Check system resources
top
df -h

# Restart daemon
./screentime restart
```

### Multiple Daemon Processes

**Problem**: Multiple daemon processes are running

**Solution**:
```bash
# Kill all daemon processes
./screentime kill-all

# Start fresh
./screentime start
```

### Database Issues

**Problem**: Daemon can't write to database

**Solution**:
```bash
# Check database permissions
ls -la data/screen_time.db

# Check disk space
df -h

# Test database
sqlite3 data/screen_time.db "SELECT COUNT(*) FROM screen_time_logs;"
```

## 🔄 Automatic Monitoring

### Crontab Setup
Add to crontab for automatic monitoring:

```bash
# Edit crontab
crontab -e

# Add monitoring every 5 minutes
*/5 * * * * /path/to/screen-time/monitor_daemon.sh

# Add monitoring every hour
0 * * * * /path/to/screen-time/monitor_daemon.sh
```

### Systemd Service (Linux)
Create a systemd service file:

```ini
[Unit]
Description=Screen Time Daemon
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/screen-time
ExecStart=/path/to/screen-time/daemon.py --daemon
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### LaunchAgent (macOS)
Use the provided plist file:

```bash
# Copy plist to LaunchAgents
cp com.prithvi.screentime.plist ~/Library/LaunchAgents/

# Load the service
launchctl load ~/Library/LaunchAgents/com.prithvi.screentime.plist

# Check status
launchctl list | grep screentime
```

## 📈 Performance

### Resource Usage
- **CPU**: Minimal (sleeps between logging intervals)
- **Memory**: ~10-20MB typical usage
- **Disk**: Logs and database grow over time
- **Network**: Only for web server and sync operations

### Optimization Tips
- Use appropriate logging levels
- Monitor disk space for logs and database
- Set up log rotation if needed
- Consider database archiving for long-term storage

## 🔧 Development

### Running in Development Mode
```bash
# Run daemon in foreground (no fork)
python daemon.py --interval 60

# Run with debug logging
LOG_LEVEL=DEBUG python daemon.py
```

### Testing Daemon
```bash
# Test daemon start/stop
./screentime start
sleep 10
./screentime stop

# Test single instance enforcement
./screentime start
./screentime start  # Should fail
```

## 📚 Additional Resources

- [Main README](README.md) - Project overview and setup
- [Architecture Documentation](.knowledge/architecture/overview.md) - System design
- [API Reference](.knowledge/api/reference.md) - Web API documentation
- [Refactoring Summary](.knowledge/REFACTORING_SUMMARY.md) - Code organization

## 🤝 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the logs in `logs/daemon.log`
3. Check the main project documentation
4. Create an issue in the repository