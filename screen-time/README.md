# Screen Time Tracker

A Python-based screen time tracking system that logs screen usage data to a SQLite database and provides visualization capabilities.

## Features

- **Automatic Logging**: Continuously logs screen activity at configurable intervals
- **SQLite Database**: Stores all data in a local SQLite database for easy querying
- **Data Visualization**: Generate charts and graphs to analyze screen usage patterns
- **Statistics Reports**: Detailed reports with usage statistics
- **Scalable Design**: Database can be sharded monthly/yearly as it grows

## Project Structure

```
screen-time/
├── script/
│   ├── screen_time_tracker.py    # Main tracking script
│   ├── web_server.py             # FastAPI web server
│   ├── auto_sync.py              # Auto-sync script
│   ├── git_manager.py            # Git operations
│   ├── templates/
│   │   └── dashboard.html        # Web dashboard template
│   └── static/
│       ├── css/dashboard.css     # Dashboard styles
│       └── js/dashboard.js       # Dashboard JavaScript
├── data/
│   └── screen_time.db            # SQLite database (created automatically)
└── requirements.txt              # Python dependencies
```

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Tracking

Start tracking screen time (logs every 5 minutes by default):
```bash
python script/screen_time_tracker.py
```

Log every 60 seconds:
```bash
python script/screen_time_tracker.py --log-interval 60
```

### View Statistics

Show statistics for the last 7 days:
```bash
python script/screen_time_tracker.py --stats
```

Show statistics for the last 30 days:
```bash
python script/screen_time_tracker.py --stats --days 30
```

### Web Dashboard

Start the web server for interactive dashboard:
```bash
python script/web_server.py --host 0.0.0.0 --port 8000
```

Access the dashboard at: http://localhost:8000

**Web Features:**
- Interactive charts and visualizations
- Real-time data updates
- API endpoints for data access
- Mobile-responsive design
- Auto-refresh functionality

### Database Maintenance

Clean up logs older than 1 year:
```bash
python script/screen_time_tracker.py --cleanup 365
```

### Auto-Sync to Git

The system includes automatic data synchronization to git with configurable thresholds:

**Check sync status:**
```bash
python script/auto_sync.py --check
```

**Sync data if conditions are met:**
```bash
python script/auto_sync.py --sync
```

**Force sync (ignore time threshold):**
```bash
python script/auto_sync.py --force
```

**Enable auto-sync in tracker:**
```bash
python script/screen_time_tracker.py --auto-sync --sync-hours 6
```

**Custom sync threshold:**
```bash
python script/auto_sync.py --hours 12 --sync
```

## Database Schema

The SQLite database contains two main tables:

### screen_time_logs
Stores screen activity data:
```sql
CREATE TABLE screen_time_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    session_start DATETIME,
    session_end DATETIME,
    duration_seconds INTEGER,
    activity_type TEXT DEFAULT 'screen_active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### runtime_config
Stores runtime configuration and sync metadata:
```sql
CREATE TABLE runtime_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    config_key TEXT UNIQUE NOT NULL,
    config_value TEXT,
    description TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Generated Visualizations

The visualization script creates:

1. **Daily Screen Time Chart**: Shows screen time and log entries over time
2. **Hourly Distribution Chart**: Shows when you're most active during the day
3. **Weekly Summary Chart**: Average screen time by day of the week
4. **Statistics Report**: Detailed text report with usage statistics

## Automation

To run the tracker automatically, you can:

1. **Use cron (Linux/macOS)**:
```bash
# Add to crontab to run every 5 minutes
*/5 * * * * cd /path/to/screen-time && python script/screen_time_tracker.py --log-interval 300
```

2. **Use Task Scheduler (Windows)**:
   - Create a task that runs `python script/screen_time_tracker.py` every 5 minutes

3. **Run as a service**:
   - Use systemd, launchd, or Windows Service to run continuously

## Future Enhancements

- **Database Sharding**: Automatically create monthly/yearly database files
- **Web Dashboard**: Create a web interface for viewing data
- **Mobile App**: Companion app for mobile screen time tracking
- **Advanced Analytics**: Machine learning insights and usage patterns
- **Export Features**: Export data to CSV, JSON, or other formats

## Troubleshooting

### Database Not Found
If you get a "Database not found" error, make sure to run the tracker script first to create the database.

### Permission Issues
Ensure the script has write permissions to the `data/` directory.

### Missing Dependencies
Install all required packages:
```bash
pip install -r requirements.txt
```

## License

This project is open source and available under the MIT License.
