# Screen Time Daemon Setup

This document explains how to set up and manage the Screen Time Tracker as a continuously running background service.

## 🚀 Quick Start

### 1. Start the Daemon
```bash
cd /Users/prithvi.anand/wellness-studio/screen-time
python script/manage_daemon.py start --interval 60
```

### 2. Install as System Service (Auto-start on boot)
```bash
python script/manage_daemon.py install
```

## 📋 Management Commands

### Basic Commands
```bash
# Start daemon (with custom interval)
python script/manage_daemon.py start --interval 30

# Stop daemon
python script/manage_daemon.py stop

# Restart daemon
python script/manage_daemon.py restart --interval 60

# Check status
python script/manage_daemon.py status
```

### Service Management
```bash
# Install as macOS service (auto-start on boot)
python script/manage_daemon.py install

# Uninstall service
python script/manage_daemon.py uninstall
```

## 🔧 Configuration

### Daemon Settings
- **Logging Interval**: How often to log screen activity (default: 60 seconds)
- **PID File**: `/Users/prithvi.anand/wellness-studio/screen-time/logs/daemon.pid`
- **Log File**: `/Users/prithvi.anand/wellness-studio/screen-time/logs/daemon.log`

### Service Settings
- **Service File**: `~/Library/LaunchAgents/com.prithvi.screentime.plist`
- **Auto-start**: Enabled (starts on system boot)
- **Keep Alive**: Enabled (restarts if crashed)

## 📊 Monitoring

### Check Daemon Status
```bash
python script/manage_daemon.py status
```

### View Logs
```bash
tail -f /Users/prithvi.anand/wellness-studio/screen-time/logs/daemon.log
```

### Check Database
```bash
sqlite3 data/screen_time.db "SELECT COUNT(*) FROM screen_time_logs;"
sqlite3 data/screen_time.db "SELECT * FROM screen_time_logs ORDER BY timestamp DESC LIMIT 5;"
```

## 🛠️ Troubleshooting

### Daemon Won't Start
1. Check if port is already in use
2. Verify Python dependencies are installed
3. Check log file for errors

### Service Won't Load
1. Check plist file syntax: `plutil -lint ~/Library/LaunchAgents/com.prithvi.screentime.plist`
2. Reload service: `launchctl load ~/Library/LaunchAgents/com.prithvi.screentime.plist`
3. Check system logs: `log show --predicate 'process == "launchd"' --last 1h`

### Database Issues
1. Check database file permissions
2. Verify data directory exists
3. Check for disk space

## 🔄 Auto-Sync Integration

The daemon works with the auto-sync system:
- Data is logged every 30-60 seconds
- Auto-sync checks for changes every 6 hours
- Changes are automatically committed to Git

## 📁 File Structure

```
screen-time/
├── script/
│   ├── daemon.py              # Main daemon process
│   ├── manage_daemon.py       # Management script
│   └── screen_time_tracker.py # Core tracking logic
├── data/
│   └── screen_time.db         # SQLite database
├── logs/
│   ├── daemon.log            # Daemon logs
│   └── daemon.pid            # Process ID file
└── com.prithvi.screentime.plist # macOS service file
```

## 🎯 Usage Examples

### Development Mode (30-second intervals)
```bash
python script/manage_daemon.py start --interval 30
```

### Production Mode (1-minute intervals)
```bash
python script/manage_daemon.py start --interval 60
python script/manage_daemon.py install
```

### Temporary Stop
```bash
python script/manage_daemon.py stop
```

### Permanent Removal
```bash
python script/manage_daemon.py stop
python script/manage_daemon.py uninstall
```
