"""
Data service using Facade pattern
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ..core.config import Config
from ..core.database import DatabaseManager
from ..core.tracker import ScreenTimeTracker
from ..core.models import ScreenTimeEntry


class DataService:
    """
    Facade for data operations
    Provides a simplified interface for all data-related operations
    """
    
    def __init__(self, config: Optional[Config] = None,
                 db_manager: Optional[DatabaseManager] = None,
                 tracker: Optional[ScreenTimeTracker] = None):
        self.config = config or Config()
        self.db_manager = db_manager or DatabaseManager(self.config)
        self.tracker = tracker or ScreenTimeTracker(self.config, self.db_manager)
        self.logger = logging.getLogger(__name__)
    
    # Screen Time Operations
    def log_activity(self, activity_type: str = 'screen_active', 
                    duration_seconds: Optional[int] = None) -> int:
        """Log screen activity"""
        return self.tracker.log_screen_activity(activity_type, duration_seconds)
    
    def get_entries(self, days: int = 30, limit: int = 100) -> List[Dict[str, Any]]:
        """Get screen time entries"""
        entries = self.db_manager.get_entries(days, limit)
        return [entry.to_dict() for entry in entries]
    
    def get_entry(self, entry_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific entry by ID"""
        entry = self.db_manager.get_entry(entry_id)
        return entry.to_dict() if entry else None
    
    def delete_entry(self, entry_id: int) -> bool:
        """Delete an entry"""
        return self.db_manager.delete_entry(entry_id)
    
    # Statistics Operations
    def get_daily_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get daily statistics"""
        stats = self.db_manager.get_daily_stats(days)
        return [stat.to_dict() for stat in stats]
    
    def get_hourly_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get hourly statistics"""
        stats = self.db_manager.get_hourly_stats(days)
        return [stat.to_dict() for stat in stats]
    
    def get_summary_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get summary statistics"""
        stats = self.db_manager.get_summary_stats(days)
        return stats.to_dict()
    
    def get_weekly_summary(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get weekly summary statistics"""
        # Get daily stats for the period
        daily_stats = self.get_daily_stats(days)
        
        # Group by week
        weekly_data = {}
        for stat in daily_stats:
            date_obj = datetime.strptime(stat['date'], '%Y-%m-%d')
            week_start = date_obj - timedelta(days=date_obj.weekday())
            week_key = week_start.strftime('%Y-%m-%d')
            
            if week_key not in weekly_data:
                weekly_data[week_key] = {
                    'week_start': week_key,
                    'entries': 0,
                    'duration_seconds': 0,
                    'duration_hours': 0.0
                }
            
            weekly_data[week_key]['entries'] += stat['entries']
            weekly_data[week_key]['duration_seconds'] += stat['duration_seconds']
            weekly_data[week_key]['duration_hours'] += stat['duration_hours']
        
        return list(weekly_data.values())
    
    # Configuration Operations
    def get_config(self, key: str) -> Optional[str]:
        """Get configuration value"""
        return self.db_manager.get_config(key)
    
    def set_config(self, key: str, value: str, description: str = '') -> bool:
        """Set configuration value"""
        return self.db_manager.set_config(key, value, description)
    
    def get_last_sync_time(self) -> Optional[datetime]:
        """Get last sync time"""
        return self.db_manager.get_last_sync_time()
    
    def update_last_sync_time(self) -> bool:
        """Update last sync time"""
        return self.db_manager.update_last_sync_time()
    
    # Maintenance Operations
    def cleanup_old_data(self, days_to_keep: int = 365) -> int:
        """Clean up old data"""
        return self.db_manager.cleanup_old_logs(days_to_keep)
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get database information"""
        summary = self.db_manager.get_summary_stats(365)  # All time stats
        return {
            'total_entries': summary.total_entries,
            'total_hours': summary.total_hours,
            'database_path': self.db_manager.db_path,
            'last_sync': self.get_last_sync_time().isoformat() if self.get_last_sync_time() else None
        }
    
    def export_data(self, format: str = 'json') -> Dict[str, Any]:
        """Export data in specified format"""
        if format == 'json':
            return {
                'entries': self.get_entries(days=365, limit=0),  # All entries
                'daily_stats': self.get_daily_stats(365),
                'hourly_stats': self.get_hourly_stats(365),
                'summary': self.get_summary_stats(365),
                'exported_at': datetime.now().isoformat()
            }
        else:
            raise ValueError(f"Unsupported export format: {format}")
