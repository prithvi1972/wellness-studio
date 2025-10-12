#!/usr/bin/env python3
"""
Screen Time Web Server

A FastAPI web server that provides a web UI for viewing screen time data
and statistics from the SQLite database.

Usage:
    python web_server.py [--host HOST] [--port PORT]
    
Example:
    python web_server.py --host 0.0.0.0 --port 8000
"""

import os
import sys
import argparse
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

# Add script directory to path for imports
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

# Configure logging
log_file = os.path.join(script_dir, '..', 'logs', 'web_server.log')
os.makedirs(os.path.dirname(log_file), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

from fastapi import FastAPI, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

from screen_time_tracker import ScreenTimeTracker

# Initialize FastAPI app
app = FastAPI(
    title="Screen Time Tracker",
    description="Web interface for screen time tracking and analytics",
    version="1.0.0"
)

# Setup templates and static files
templates = Jinja2Templates(directory=os.path.join(script_dir, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(script_dir, "static")), name="static")

# Initialize tracker
tracker = ScreenTimeTracker()

class WebDataService:
    """Service class for handling data operations for the web interface."""
    
    def __init__(self, tracker: ScreenTimeTracker):
        self.tracker = tracker
    
    def get_daily_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get daily statistics for the last N days."""
        logger.info(f"WebDataService.get_daily_stats called with days={days}")
        stats = self.tracker.get_screen_time_stats(days)
        logger.info(f"Raw stats from tracker: {stats}")
        result = []
        
        for date, entries, duration in stats:
            result.append({
                'date': date,
                'entries': entries,
                'duration_hours': duration / 3600 if duration else 0,
                'duration_seconds': duration or 0
            })
        
        logger.info(f"Processed daily stats: {result}")
        return result
    
    def get_hourly_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get hourly statistics for the last N days."""
        import sqlite3
        
        with sqlite3.connect(self.tracker.db_path) as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT 
                    strftime('%H', timestamp) as hour,
                    COUNT(*) as entries,
                    SUM(COALESCE(duration_seconds, 0)) as duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                AND activity_type = 'screen_active'
                GROUP BY strftime('%H', timestamp)
                ORDER BY hour
            '''.format(days)
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            # Create a complete 24-hour list
            hourly_data = [{'hour': i, 'entries': 0, 'duration_hours': 0, 'duration_seconds': 0} for i in range(24)]
            
            for hour, entries, duration in results:
                hourly_data[int(hour)] = {
                    'hour': int(hour),
                    'entries': entries,
                    'duration_hours': duration / 3600 if duration else 0,
                    'duration_seconds': duration or 0
                }
            
            return hourly_data
    
    def get_weekly_summary(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get weekly summary statistics."""
        import sqlite3
        import pandas as pd
        
        with sqlite3.connect(self.tracker.db_path) as conn:
            query = '''
                SELECT 
                    DATE(timestamp) as date,
                    strftime('%w', timestamp) as day_of_week,
                    COUNT(*) as entries,
                    SUM(COALESCE(duration_seconds, 0)) as duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                AND activity_type = 'screen_active'
                GROUP BY DATE(timestamp), strftime('%w', timestamp)
                ORDER BY date
            '''.format(days)
            
            df = pd.read_sql_query(query, conn)
            
            if df.empty:
                return []
            
            df['date'] = pd.to_datetime(df['date'])
            df['day_name'] = df['day_of_week'].map({
                '0': 'Sunday', '1': 'Monday', '2': 'Tuesday', '3': 'Wednesday',
                '4': 'Thursday', '5': 'Friday', '6': 'Saturday'
            })
            df['duration_hours'] = df['duration_seconds'] / 3600
            
            # Group by day of week and calculate averages
            weekly_data = df.groupby('day_name')['duration_hours'].mean().reindex([
                'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
            ]).fillna(0)
            
            result = []
            for day, hours in weekly_data.items():
                result.append({
                    'day': day,
                    'avg_hours': round(hours, 2),
                    'avg_seconds': round(hours * 3600, 0)
                })
            
            return result
    
    def get_summary_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get summary statistics."""
        daily_stats = self.get_daily_stats(days)
        
        if not daily_stats:
            return {
                'total_entries': 0,
                'total_hours': 0,
                'avg_daily_hours': 0,
                'max_daily_hours': 0,
                'min_daily_hours': 0,
                'days_analyzed': 0
            }
        
        total_entries = sum(stat['entries'] for stat in daily_stats)
        total_hours = sum(stat['duration_hours'] for stat in daily_stats)
        hours_list = [stat['duration_hours'] for stat in daily_stats]
        
        return {
            'total_entries': total_entries,
            'total_hours': round(total_hours, 2),
            'avg_daily_hours': round(total_hours / len(daily_stats), 2) if daily_stats else 0,
            'max_daily_hours': round(max(hours_list), 2) if hours_list else 0,
            'min_daily_hours': round(min(hours_list), 2) if hours_list else 0,
            'days_analyzed': len(daily_stats)
        }

# Initialize data service
data_service = WebDataService(tracker)

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, days: int = 7):
    """Main dashboard page."""
    logger.info(f"Dashboard request received - days: {days}")
    
    try:
        summary_stats = data_service.get_summary_stats(days)
        logger.info(f"Summary stats retrieved: {summary_stats}")
        
        daily_stats = data_service.get_daily_stats(days)
        logger.info(f"Daily stats retrieved: {len(daily_stats)} entries")
        
        hourly_stats = data_service.get_hourly_stats(days)
        logger.info(f"Hourly stats retrieved: {len(hourly_stats)} entries")
        
        weekly_summary = data_service.get_weekly_summary(days)
        logger.info(f"Weekly summary retrieved: {len(weekly_summary)} entries")
        
        return templates.TemplateResponse("dashboard.html", {
            "request": request,
            "summary_stats": summary_stats,
            "daily_stats": daily_stats,
            "hourly_stats": hourly_stats,
            "weekly_summary": weekly_summary,
            "days": days
        })
    except Exception as e:
        logger.error(f"Error in dashboard: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Dashboard error: {str(e)}")

@app.get("/entries", response_class=HTMLResponse)
async def entries_page(request: Request, days: int = 30, limit: int = 100):
    """Entries page showing all screen time entries."""
    logger.info(f"Entries page request - days: {days}, limit: {limit}")
    
    try:
        # Get entries data
        entries_data = await get_all_entries(days, limit)
        
        return templates.TemplateResponse("entries.html", {
            "request": request,
            "entries": entries_data,
            "days": days,
            "limit": limit
        })
    except Exception as e:
        logger.error(f"Error in entries page: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Entries page error: {str(e)}")

@app.get("/api/stats/summary")
async def get_summary_stats(days: int = 7):
    """Get summary statistics as JSON."""
    logger.info(f"API request: get_summary_stats - days: {days}")
    try:
        result = data_service.get_summary_stats(days)
        logger.info(f"Summary stats API response: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in get_summary_stats: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/daily")
async def get_daily_stats(days: int = 7):
    """Get daily statistics as JSON."""
    logger.info(f"API request: get_daily_stats - days: {days}")
    try:
        result = data_service.get_daily_stats(days)
        logger.info(f"Daily stats API response: {len(result)} entries")
        return result
    except Exception as e:
        logger.error(f"Error in get_daily_stats: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/hourly")
async def get_hourly_stats(days: int = 7):
    """Get hourly statistics as JSON."""
    logger.info(f"API request: get_hourly_stats - days: {days}")
    try:
        result = data_service.get_hourly_stats(days)
        logger.info(f"Hourly stats API response: {len(result)} entries")
        return result
    except Exception as e:
        logger.error(f"Error in get_hourly_stats: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/weekly")
async def get_weekly_summary(days: int = 30):
    """Get weekly summary as JSON."""
    logger.info(f"API request: get_weekly_summary - days: {days}")
    try:
        result = data_service.get_weekly_summary(days)
        logger.info(f"Weekly summary API response: {len(result)} entries")
        return result
    except Exception as e:
        logger.error(f"Error in get_weekly_summary: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/log")
async def log_activity(activity_type: str = "screen_active", duration_seconds: Optional[int] = None):
    """Log screen activity via API."""
    logger.info(f"API request: log_activity - type: {activity_type}, duration: {duration_seconds}")
    try:
        tracker.log_screen_activity(activity_type, duration_seconds)
        logger.info("Activity logged successfully")
        return {"status": "success", "message": "Activity logged successfully"}
    except Exception as e:
        logger.error(f"Error logging activity: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/entries")
async def get_all_entries(days: int = 30, limit: int = 100):
    """Get all screen time entries as JSON."""
    logger.info(f"API request: get_all_entries - days: {days}, limit: {limit}")
    try:
        import sqlite3
        
        with sqlite3.connect(tracker.db_path) as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT 
                    id,
                    timestamp,
                    activity_type,
                    duration_seconds,
                    created_at
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                ORDER BY timestamp DESC
                LIMIT ?
            '''.format(days)
            
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            entries = []
            for row in results:
                entries.append({
                    'id': row[0],
                    'timestamp': row[1],
                    'activity_type': row[2],
                    'duration_seconds': row[3],
                    'duration_hours': row[3] / 3600 if row[3] else 0,
                    'created_at': row[4]
                })
            
            logger.info(f"All entries API response: {len(entries)} entries")
            return entries
    except Exception as e:
        logger.error(f"Error in get_all_entries: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/entries/{entry_id}")
async def delete_entry(entry_id: int):
    """Delete a specific screen time entry."""
    logger.info(f"API request: delete_entry - entry_id: {entry_id}")
    try:
        import sqlite3
        
        with sqlite3.connect(tracker.db_path) as conn:
            cursor = conn.cursor()
            
            # Check if entry exists
            cursor.execute('SELECT id FROM screen_time_logs WHERE id = ?', (entry_id,))
            if not cursor.fetchone():
                raise HTTPException(status_code=404, detail="Entry not found")
            
            # Delete the entry
            cursor.execute('DELETE FROM screen_time_logs WHERE id = ?', (entry_id,))
            conn.commit()
            
            logger.info(f"Entry {entry_id} deleted successfully")
            return {"status": "success", "message": "Entry deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting entry {entry_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    """Get runtime configuration."""
    return {
        "last_sync_time": tracker.get_last_sync_time(),
        "database_path": tracker.db_path
    }

@app.post("/api/sync")
async def trigger_sync():
    """Trigger manual data sync."""
    logger.info("API request: trigger_sync")
    try:
        from auto_sync import AutoSyncManager
        auto_sync = AutoSyncManager()
        success = auto_sync.sync_data(force=True)
        if success:
            logger.info("Data sync completed successfully")
            return {"status": "success", "message": "Data synced successfully"}
        else:
            logger.warning("Data sync failed")
            return {"status": "error", "message": "Sync failed"}
    except Exception as e:
        logger.error(f"Error in trigger_sync: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

def main():
    """Main function to run the web server."""
    parser = argparse.ArgumentParser(description='Screen Time Web Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind to (default: 8000)')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload for development')
    
    args = parser.parse_args()
    
    print(f"Starting Screen Time Web Server...")
    print(f"Server will be available at: http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop")
    
    uvicorn.run(
        "web_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )

if __name__ == "__main__":
    main()
