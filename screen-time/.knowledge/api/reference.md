# API Reference

## Overview

The Screen Time Tracker provides a RESTful API for programmatic access to screen time data. The API is built with FastAPI and provides both JSON responses and web interface.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. The API is designed for local use only.

## Endpoints

### Statistics

#### GET /api/stats/summary
Get summary statistics for a specified period.

**Parameters:**
- `days` (int, optional): Number of days to analyze (default: 7)

**Response:**
```json
{
  "total_entries": 150,
  "total_hours": 12.5,
  "avg_daily_hours": 1.79,
  "max_daily_hours": 3.2,
  "min_daily_hours": 0.5,
  "days_analyzed": 7
}
```

#### GET /api/stats/daily
Get daily statistics for a specified period.

**Parameters:**
- `days` (int, optional): Number of days to analyze (default: 7)

**Response:**
```json
[
  {
    "date": "2025-10-12",
    "entries": 25,
    "duration_seconds": 7200,
    "duration_hours": 2.0
  }
]
```

#### GET /api/stats/hourly
Get hourly statistics for a specified period.

**Parameters:**
- `days` (int, optional): Number of days to analyze (default: 7)

**Response:**
```json
[
  {
    "hour": 9,
    "entries": 5,
    "duration_seconds": 1800,
    "duration_hours": 0.5
  }
]
```

#### GET /api/stats/weekly
Get weekly summary statistics.

**Parameters:**
- `days` (int, optional): Number of days to analyze (default: 30)

**Response:**
```json
[
  {
    "week_start": "2025-10-06",
    "entries": 150,
    "duration_seconds": 43200,
    "duration_hours": 12.0
  }
]
```

### Entries

#### GET /api/entries
Get screen time entries with pagination.

**Parameters:**
- `days` (int, optional): Number of days to retrieve (default: 30)
- `limit` (int, optional): Maximum number of entries (default: 100)

**Response:**
```json
[
  {
    "id": 1,
    "timestamp": "2025-10-12T21:30:00",
    "session_start": null,
    "session_end": null,
    "duration_seconds": 300,
    "activity_type": "screen_active",
    "created_at": "2025-10-12T21:30:00"
  }
]
```

#### GET /api/entries/{entry_id}
Get a specific entry by ID.

**Parameters:**
- `entry_id` (int): Entry ID

**Response:**
```json
{
  "id": 1,
  "timestamp": "2025-10-12T21:30:00",
  "session_start": null,
  "session_end": null,
  "duration_seconds": 300,
  "activity_type": "screen_active",
  "created_at": "2025-10-12T21:30:00"
}
```

#### DELETE /api/entries/{entry_id}
Delete a specific entry.

**Parameters:**
- `entry_id` (int): Entry ID

**Response:**
```json
{
  "status": "success",
  "message": "Entry deleted successfully"
}
```

### Activity Logging

#### POST /api/log
Log a new screen activity.

**Parameters:**
- `activity_type` (string, optional): Type of activity (default: "screen_active")
- `duration_seconds` (int, optional): Duration in seconds

**Response:**
```json
{
  "status": "success",
  "entry_id": 123,
  "message": "Activity logged successfully"
}
```

### Configuration

#### GET /api/config
Get current configuration.

**Response:**
```json
{
  "database": {
    "path": "data/screen_time.db",
    "backup_enabled": true,
    "backup_retention_days": 30
  },
  "daemon": {
    "interval_seconds": 300,
    "log_level": "INFO",
    "pid_file": "logs/daemon.pid",
    "log_file": "logs/daemon.log"
  },
  "web": {
    "host": "127.0.0.1",
    "port": 8000,
    "debug": false,
    "log_file": "logs/web_server.log"
  },
  "sync": {
    "interval_hours": 6,
    "auto_sync": true,
    "git_remote": "origin"
  }
}
```

### Synchronization

#### POST /api/sync
Trigger manual data synchronization.

**Response:**
```json
{
  "status": "success",
  "message": "Data synchronized successfully"
}
```

#### GET /api/sync/status
Get synchronization status.

**Response:**
```json
{
  "last_sync": "2025-10-12T15:30:00",
  "has_uncommitted_changes": false,
  "git_status": "",
  "remote_url": "https://github.com/user/repo.git",
  "sync_interval_hours": 6,
  "auto_sync_enabled": true
}
```

## Web Interface

### GET /
Main dashboard page with interactive charts and statistics.

### GET /entries
Entries page with detailed table view of all screen time entries.

## Error Handling

All API endpoints return appropriate HTTP status codes:

- `200 OK` - Success
- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

Error responses include a JSON object with error details:

```json
{
  "status": "error",
  "message": "Error description",
  "details": "Additional error information"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production use.

## CORS

CORS is not configured by default. Add CORS middleware if the API needs to be accessed from different domains.

## Examples

### Python Client

```python
import requests

# Get summary stats
response = requests.get('http://localhost:8000/api/stats/summary?days=7')
stats = response.json()

# Log activity
response = requests.post('http://localhost:8000/api/log', 
                        json={'activity_type': 'screen_active', 'duration_seconds': 300})

# Get entries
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

# Delete entry
curl -X DELETE "http://localhost:8000/api/entries/123"
```
