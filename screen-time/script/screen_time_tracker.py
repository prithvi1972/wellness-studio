#!/usr/bin/env python3
"""
Screen Time Tracker

A Python script that tracks screen usage time by writing timestamps to a SQLite database.
The script can be run periodically to log screen activity and later used for visualization.

Usage:
    python screen_time_tracker.py [--log-interval SECONDS]
    
Example:
    python screen_time_tracker.py --log-interval 60  # Log every 60 seconds
"""

import sqlite3
import time
import datetime
import argparse
import os
import sys
from pathlib import Path

# Database configuration
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'screen_time.db')

class ScreenTimeTracker:
    def __init__(self, db_path=DB_PATH):
        """Initialize the screen time tracker with database path."""
        self.db_path = db_path
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Create the database and table if they don't exist."""
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create screen_time_logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS screen_time_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    session_start DATETIME,
                    session_end DATETIME,
                    duration_seconds INTEGER,
                    activity_type TEXT DEFAULT 'screen_active',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create index for better query performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON screen_time_logs(timestamp)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_activity_type 
                ON screen_time_logs(activity_type)
            ''')
            
            conn.commit()
    
    def log_screen_activity(self, activity_type='screen_active', duration_seconds=None):
        """Log screen activity to the database."""
        timestamp = datetime.datetime.now()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Insert the log entry
            cursor.execute('''
                INSERT INTO screen_time_logs 
                (timestamp, activity_type, duration_seconds)
                VALUES (?, ?, ?)
            ''', (timestamp, activity_type, duration_seconds))
            
            conn.commit()
            
        print(f"Logged screen activity: {activity_type} at {timestamp}")
    
    def get_screen_time_stats(self, days=7):
        """Get screen time statistics for the last N days."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get total screen time for the last N days
            cursor.execute('''
                SELECT 
                    DATE(timestamp) as date,
                    COUNT(*) as log_entries,
                    SUM(COALESCE(duration_seconds, 0)) as total_duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                AND activity_type = 'screen_active'
                GROUP BY DATE(timestamp)
                ORDER BY date DESC
            '''.format(days))
            
            return cursor.fetchall()
    
    def get_daily_summary(self, date=None):
        """Get a summary of screen time for a specific date."""
        if date is None:
            date = datetime.date.today()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_entries,
                    SUM(COALESCE(duration_seconds, 0)) as total_duration,
                    MIN(timestamp) as first_activity,
                    MAX(timestamp) as last_activity
                FROM screen_time_logs 
                WHERE DATE(timestamp) = ?
                AND activity_type = 'screen_active'
            ''', (date,))
            
            return cursor.fetchone()
    
    def cleanup_old_logs(self, days_to_keep=365):
        """Remove logs older than specified days to manage database size."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM screen_time_logs 
                WHERE timestamp < datetime('now', '-{} days')
            '''.format(days_to_keep))
            
            deleted_count = cursor.rowcount
            conn.commit()
            
        print(f"Cleaned up {deleted_count} old log entries")
        return deleted_count

def main():
    """Main function to run the screen time tracker."""
    parser = argparse.ArgumentParser(description='Track screen time usage')
    parser.add_argument('--log-interval', type=int, default=300, 
                       help='Interval in seconds between log entries (default: 300)')
    parser.add_argument('--stats', action='store_true', 
                       help='Show screen time statistics and exit')
    parser.add_argument('--days', type=int, default=7, 
                       help='Number of days to show stats for (default: 7)')
    parser.add_argument('--cleanup', type=int, metavar='DAYS', 
                       help='Clean up logs older than specified days')
    
    args = parser.parse_args()
    
    tracker = ScreenTimeTracker()
    
    if args.stats:
        # Show statistics
        print(f"\nScreen Time Statistics (Last {args.days} days):")
        print("-" * 50)
        
        stats = tracker.get_screen_time_stats(args.days)
        if stats:
            for date, entries, duration in stats:
                hours = duration / 3600 if duration else 0
                print(f"{date}: {entries} entries, {hours:.2f} hours")
        else:
            print("No data found for the specified period.")
        
        # Show today's summary
        today_summary = tracker.get_daily_summary()
        if today_summary and today_summary[0] > 0:
            entries, duration, first, last = today_summary
            hours = duration / 3600 if duration else 0
            print(f"\nToday's Summary:")
            print(f"Entries: {entries}, Duration: {hours:.2f} hours")
            print(f"First activity: {first}")
            print(f"Last activity: {last}")
        
        return
    
    if args.cleanup:
        # Clean up old logs
        deleted = tracker.cleanup_old_logs(args.cleanup)
        print(f"Cleaned up {deleted} old log entries")
        return
    
    # Continuous logging mode
    print(f"Starting screen time tracker...")
    print(f"Logging every {args.log_interval} seconds")
    print(f"Database: {tracker.db_path}")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            tracker.log_screen_activity()
            time.sleep(args.log_interval)
    except KeyboardInterrupt:
        print("\nScreen time tracker stopped.")

if __name__ == "__main__":
    main()
