"""
Database management using Repository pattern
"""

import sqlite3
import os
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from contextlib import contextmanager

from .models import ScreenTimeEntry, RuntimeConfig, DailyStats, HourlyStats, SummaryStats
from .config import Config


class DatabaseManager:
    """
    Repository pattern implementation for database operations
    Handles all database interactions for screen time tracking
    """
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.db_path = self.config.get_database_path()
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Create database and tables if they don't exist"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with self._get_connection() as conn:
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
            
            # Create runtime_config table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS runtime_config (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    config_key TEXT UNIQUE NOT NULL,
                    config_value TEXT,
                    description TEXT,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON screen_time_logs(timestamp)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_activity_type 
                ON screen_time_logs(activity_type)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_config_key 
                ON runtime_config(config_key)
            ''')
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    # Screen Time Entry Operations
    def create_entry(self, entry: ScreenTimeEntry) -> int:
        """Create a new screen time entry"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO screen_time_logs 
                (timestamp, session_start, session_end, duration_seconds, activity_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                entry.timestamp,
                entry.session_start,
                entry.session_end,
                entry.duration_seconds,
                entry.activity_type
            ))
            conn.commit()
            return cursor.lastrowid
    
    def get_entry(self, entry_id: int) -> Optional[ScreenTimeEntry]:
        """Get a screen time entry by ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM screen_time_logs WHERE id = ?
            ''', (entry_id,))
            row = cursor.fetchone()
            
            if row:
                return self._row_to_entry(row)
            return None
    
    def get_entries(self, days: int = 30, limit: int = 100) -> List[ScreenTimeEntry]:
        """Get screen time entries with pagination"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                ORDER BY timestamp DESC
                LIMIT ?
            '''.format(days), (limit,))
            
            rows = cursor.fetchall()
            return [self._row_to_entry(row) for row in rows]
    
    def delete_entry(self, entry_id: int) -> bool:
        """Delete a screen time entry"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM screen_time_logs WHERE id = ?', (entry_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_daily_stats(self, days: int = 7) -> List[DailyStats]:
        """Get daily statistics"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    DATE(timestamp) as date,
                    COUNT(*) as entries,
                    COALESCE(SUM(duration_seconds), 0) as duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                GROUP BY DATE(timestamp)
                ORDER BY date DESC
            '''.format(days))
            
            rows = cursor.fetchall()
            return [
                DailyStats(
                    date=row['date'],
                    entries=row['entries'],
                    duration_seconds=row['duration_seconds'],
                    duration_hours=row['duration_seconds'] / 3600.0
                )
                for row in rows
            ]
    
    def get_hourly_stats(self, days: int = 7) -> List[HourlyStats]:
        """Get hourly statistics"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    strftime('%H', timestamp) as hour,
                    COUNT(*) as entries,
                    COALESCE(SUM(duration_seconds), 0) as duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                GROUP BY strftime('%H', timestamp)
                ORDER BY hour
            '''.format(days))
            
            rows = cursor.fetchall()
            
            # Create hourly data for all 24 hours
            hourly_data = [HourlyStats(hour=i, entries=0, duration_seconds=0, duration_hours=0.0) 
                          for i in range(24)]
            
            for row in rows:
                hour = int(row['hour'])
                hourly_data[hour] = HourlyStats(
                    hour=hour,
                    entries=row['entries'],
                    duration_seconds=row['duration_seconds'],
                    duration_hours=row['duration_seconds'] / 3600.0
                )
            
            return hourly_data
    
    def get_summary_stats(self, days: int = 7) -> SummaryStats:
        """Get summary statistics"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_entries,
                    COALESCE(SUM(duration_seconds), 0) as total_seconds,
                    COUNT(DISTINCT DATE(timestamp)) as days_analyzed
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
            '''.format(days))
            
            row = cursor.fetchone()
            
            if not row or row['total_entries'] == 0:
                return SummaryStats(
                    total_entries=0,
                    total_hours=0.0,
                    avg_daily_hours=0.0,
                    max_daily_hours=0.0,
                    min_daily_hours=0.0,
                    days_analyzed=0
                )
            
            total_hours = row['total_seconds'] / 3600.0
            days_analyzed = row['days_analyzed'] or 1
            avg_daily_hours = total_hours / days_analyzed
            
            # Get min/max daily hours
            daily_stats = self.get_daily_stats(days)
            daily_hours = [stat.duration_hours for stat in daily_stats]
            
            return SummaryStats(
                total_entries=row['total_entries'],
                total_hours=total_hours,
                avg_daily_hours=avg_daily_hours,
                max_daily_hours=max(daily_hours) if daily_hours else 0.0,
                min_daily_hours=min(daily_hours) if daily_hours else 0.0,
                days_analyzed=days_analyzed
            )
    
    def cleanup_old_logs(self, days_to_keep: int = 365) -> int:
        """Clean up old log entries"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM screen_time_logs 
                WHERE timestamp < datetime('now', '-{} days')
            '''.format(days_to_keep))
            conn.commit()
            return cursor.rowcount
    
    # Runtime Config Operations
    def set_config(self, key: str, value: str, description: str = '') -> bool:
        """Set a runtime configuration value"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO runtime_config 
                (config_key, config_value, description, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (key, value, description))
            conn.commit()
            return True
    
    def get_config(self, key: str) -> Optional[str]:
        """Get a runtime configuration value"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT config_value FROM runtime_config WHERE config_key = ?
            ''', (key,))
            row = cursor.fetchone()
            return row['config_value'] if row else None
    
    def get_last_sync_time(self) -> Optional[datetime]:
        """Get the last sync time"""
        sync_time_str = self.get_config('last_git_sync')
        if sync_time_str:
            try:
                return datetime.fromisoformat(sync_time_str)
            except ValueError:
                return None
        return None
    
    def update_last_sync_time(self) -> bool:
        """Update the last sync time to now"""
        return self.set_config(
            'last_git_sync',
            datetime.now().isoformat(),
            'Last time data was synced to git'
        )
    
    def _row_to_entry(self, row: sqlite3.Row) -> ScreenTimeEntry:
        """Convert database row to ScreenTimeEntry"""
        return ScreenTimeEntry(
            id=row['id'],
            timestamp=datetime.fromisoformat(row['timestamp']) if row['timestamp'] else None,
            session_start=datetime.fromisoformat(row['session_start']) if row['session_start'] else None,
            session_end=datetime.fromisoformat(row['session_end']) if row['session_end'] else None,
            duration_seconds=row['duration_seconds'],
            activity_type=row['activity_type'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )
