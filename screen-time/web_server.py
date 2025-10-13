#!/usr/bin/env python3
"""
Simple Web Server for Screen Time Tracker
"""

import os
import sys
import logging
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'screen_time.db')

# Setup logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
log_file = log_dir / "web_server.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Screen Time Tracker Dashboard",
    description="A web interface to visualize and manage screen time data.",
    version="1.0.0",
)

# Setup static files and templates
script_dir = Path(__file__).parent
static_dir = script_dir / "src" / "screen_time" / "web" / "static"
templates_dir = script_dir / "src" / "screen_time" / "web" / "templates"

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

def get_db_connection():
    """Get database connection"""
    return sqlite3.connect(DB_PATH)

def get_summary_stats(days: int = 7) -> Dict[str, Any]:
    """Get summary statistics"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Get date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Total entries
        cursor.execute("""
            SELECT COUNT(*) FROM screen_time_logs 
            WHERE datetime(timestamp) >= datetime(?)
        """, (start_date.isoformat(),))
        total_entries = cursor.fetchone()[0]
        
        # Total hours (each entry = 5 minutes = 300 seconds)
        total_seconds = total_entries * 300  # 5 minutes per entry
        total_hours = total_seconds / 3600
        
        # Daily stats
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as entries
            FROM screen_time_logs 
            WHERE datetime(timestamp) >= datetime(?)
            GROUP BY DATE(timestamp)
            ORDER BY date
        """, (start_date.isoformat(),))
        
        daily_data = []
        for row in cursor.fetchall():
            entries = row[1]
            hours = (entries * 300) / 3600  # 5 minutes per entry
            daily_data.append({
                'date': row[0],
                'entries': entries,
                'hours': round(hours, 2),
                'duration_hours': round(hours, 2)
            })
        
        return {
            'total_entries': total_entries,
            'total_hours': round(total_hours, 2),
            'avg_daily_hours': round(total_hours / days, 2) if days > 0 else 0,
            'max_daily_hours': max([d['hours'] for d in daily_data], default=0),
            'min_daily_hours': min([d['hours'] for d in daily_data], default=0),
            'days_analyzed': days,
            'daily_data': daily_data
        }

def get_daily_stats(days: int = 7) -> List[Dict[str, Any]]:
    """Get daily statistics"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        cursor.execute("""
            SELECT DATE(timestamp) as date, 
                   COUNT(*) as entries
            FROM screen_time_logs 
            WHERE datetime(timestamp) >= datetime(?)
            GROUP BY DATE(timestamp)
            ORDER BY date
        """, (start_date.isoformat(),))
        
        daily_stats = []
        for row in cursor.fetchall():
            entries = row[1]
            hours = (entries * 300) / 3600  # 5 minutes per entry
            daily_stats.append({
                'date': row[0],
                'entries': entries,
                'hours': round(hours, 2),
                'duration_hours': round(hours, 2)
            })
        
        return daily_stats

def get_hourly_stats(days: int = 7) -> List[Dict[str, Any]]:
    """Get hourly statistics - returns average entries per hour across all days"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get total entries per hour and count of days with data
        cursor.execute("""
            SELECT strftime('%H', timestamp) as hour, 
                   COUNT(*) as total_entries,
                   COUNT(DISTINCT DATE(timestamp)) as days_with_data
            FROM screen_time_logs 
            WHERE datetime(timestamp) >= datetime(?)
            GROUP BY strftime('%H', timestamp)
            ORDER BY hour
        """, (start_date.isoformat(),))
        
        hourly_stats = []
        for row in cursor.fetchall():
            hour = int(row[0])
            total_entries = row[1]
            days_with_data = row[2]
            
            # Calculate average entries per day for this hour
            avg_entries = total_entries / days_with_data if days_with_data > 0 else 0
            
            hourly_stats.append({
                'hour': hour,
                'entries': round(avg_entries, 2),
                'total_entries': total_entries,
                'days_with_data': days_with_data
            })
        
        return hourly_stats

def get_daily_hourly_stats(date: str) -> List[Dict[str, Any]]:
    """Get hourly statistics for a specific date"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT strftime('%H', timestamp) as hour, 
                   COUNT(*) as entries
            FROM screen_time_logs 
            WHERE DATE(timestamp) = ?
            GROUP BY strftime('%H', timestamp)
            ORDER BY hour
        """, (date,))
        
        hourly_stats = []
        for row in cursor.fetchall():
            hourly_stats.append({
                'hour': int(row[0]),
                'entries': row[1]
            })
        
        return hourly_stats

def get_all_entries(days: int = 30, limit: int = 100) -> List[Dict[str, Any]]:
    """Get all entries"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        query = """
            SELECT id, timestamp, activity_type, duration_seconds
            FROM screen_time_logs 
            WHERE datetime(timestamp) >= datetime(?)
            ORDER BY timestamp DESC
        """
        
        if limit > 0:
            query += f" LIMIT {limit}"
        
        cursor.execute(query, (start_date.isoformat(),))
        
        entries = []
        for row in cursor.fetchall():
            entries.append({
                'id': row[0],
                'timestamp': row[1],
                'activity_type': row[2],
                'duration_seconds': row[3] or 0,
                'duration_hours': round((row[3] or 0) / 3600, 2)
            })
        
        return entries

# Routes
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, days: int = 7):
    """Main dashboard page"""
    try:
        summary = get_summary_stats(days)
        daily_stats = get_daily_stats(days)
        hourly_stats = get_hourly_stats(days)
        
        # Return professional dashboard
        with open("professional_dashboard.html", "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        raise HTTPException(status_code=500, detail=f"Dashboard error: {e}")

@app.get("/entries", response_class=HTMLResponse)
async def entries_page(request: Request, days: int = 30, limit: int = 100):
    """Entries page"""
    try:
        entries = get_all_entries(days, limit)
        
        # Return professional entries page
        with open("professional_entries.html", "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except Exception as e:
        logger.error(f"Entries page error: {e}")
        raise HTTPException(status_code=500, detail=f"Entries page error: {e}")

# API Routes
@app.get("/api/stats/summary")
async def api_summary_stats(days: int = 7):
    """Get summary statistics API"""
    try:
        return get_summary_stats(days)
    except Exception as e:
        logger.error(f"API summary stats error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/daily")
async def api_daily_stats(days: int = 7):
    """Get daily statistics API"""
    try:
        return get_daily_stats(days)
    except Exception as e:
        logger.error(f"API daily stats error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/hourly")
async def api_hourly_stats(days: int = 7, date: str = None):
    """Get hourly statistics API"""
    try:
        if date:
            # Get hourly stats for specific date
            return get_daily_hourly_stats(date)
        else:
            # Get aggregated hourly stats
            return get_hourly_stats(days)
    except Exception as e:
        logger.error(f"API hourly stats error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/entries")
async def api_entries(days: int = 30, limit: int = 100):
    """Get all entries API"""
    try:
        entries = get_all_entries(days, limit)
        return {"entries": entries}
    except Exception as e:
        logger.error(f"API entries error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/entries/{entry_id}")
async def delete_entry(entry_id: int):
    """Delete an entry"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM screen_time_logs WHERE id = ?", (entry_id,))
            conn.commit()
            
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Entry not found")
            
            return {"status": "success", "message": "Entry deleted successfully"}
    except Exception as e:
        logger.error(f"Delete entry error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def main():
    """Main function to run the server"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Screen Time Tracker Web Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind to')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload')
    
    args = parser.parse_args()
    
    logger.info(f"Starting web server on {args.host}:{args.port}")
    
    uvicorn.run(
        "web_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )

if __name__ == "__main__":
    main()
