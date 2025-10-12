"""
Screen Time Tracker using Strategy pattern
"""

import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from abc import ABC, abstractmethod

from .models import ScreenTimeEntry
from .database import DatabaseManager
from .config import Config


class ActivityStrategy(ABC):
    """Abstract strategy for different activity types"""
    
    @abstractmethod
    def log_activity(self, timestamp: datetime) -> ScreenTimeEntry:
        """Log activity and return entry"""
        pass


class ScreenActiveStrategy(ActivityStrategy):
    """Strategy for screen active activities"""
    
    def __init__(self, duration_seconds: Optional[int] = None):
        self.duration_seconds = duration_seconds
    
    def log_activity(self, timestamp: datetime) -> ScreenTimeEntry:
        """Log screen active activity"""
        return ScreenTimeEntry(
            timestamp=timestamp,
            duration_seconds=self.duration_seconds,
            activity_type='screen_active'
        )


class ScreenIdleStrategy(ActivityStrategy):
    """Strategy for screen idle activities"""
    
    def log_activity(self, timestamp: datetime) -> ScreenTimeEntry:
        """Log screen idle activity"""
        return ScreenTimeEntry(
            timestamp=timestamp,
            activity_type='screen_idle'
        )


class ScreenTimeTracker:
    """
    Main screen time tracker using Strategy pattern
    Handles logging of different types of screen activities
    """
    
    def __init__(self, config: Optional[Config] = None, db_manager: Optional[DatabaseManager] = None):
        self.config = config or Config()
        self.db_manager = db_manager or DatabaseManager(self.config)
        self.logger = logging.getLogger(__name__)
        
        # Strategy registry
        self._strategies = {
            'screen_active': ScreenActiveStrategy(),
            'screen_idle': ScreenIdleStrategy()
        }
    
    def log_screen_activity(self, activity_type: str = 'screen_active', 
                          duration_seconds: Optional[int] = None) -> int:
        """
        Log screen activity using appropriate strategy
        
        Args:
            activity_type: Type of activity ('screen_active', 'screen_idle')
            duration_seconds: Duration in seconds (optional)
            
        Returns:
            Entry ID of created log entry
        """
        try:
            # Get strategy for activity type
            strategy = self._strategies.get(activity_type)
            if not strategy:
                # Create custom strategy for unknown activity types
                strategy = ScreenActiveStrategy(duration_seconds)
                strategy.activity_type = activity_type
            
            # Override duration if provided
            if duration_seconds is not None and hasattr(strategy, 'duration_seconds'):
                strategy.duration_seconds = duration_seconds
            
            # Create entry using strategy
            entry = strategy.log_activity(datetime.now())
            entry.activity_type = activity_type
            
            # Save to database
            entry_id = self.db_manager.create_entry(entry)
            
            self.logger.debug(f"Logged {activity_type} activity with ID {entry_id}")
            return entry_id
            
        except Exception as e:
            self.logger.error(f"Error logging {activity_type} activity: {e}")
            raise
    
    def get_recent_entries(self, limit: int = 10) -> List[ScreenTimeEntry]:
        """Get recent screen time entries"""
        return self.db_manager.get_entries(days=30, limit=limit)
    
    def get_daily_summary(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get daily summary statistics"""
        daily_stats = self.db_manager.get_daily_stats(days)
        return [stat.to_dict() for stat in daily_stats]
    
    def get_hourly_summary(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get hourly summary statistics"""
        hourly_stats = self.db_manager.get_hourly_stats(days)
        return [stat.to_dict() for stat in hourly_stats]
    
    def get_summary_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get summary statistics"""
        summary = self.db_manager.get_summary_stats(days)
        return summary.to_dict()
    
    def cleanup_old_data(self, days_to_keep: int = 365) -> int:
        """Clean up old data"""
        return self.db_manager.cleanup_old_logs(days_to_keep)
    
    def register_strategy(self, activity_type: str, strategy: ActivityStrategy):
        """Register a new activity strategy"""
        self._strategies[activity_type] = strategy
        self.logger.info(f"Registered strategy for activity type: {activity_type}")
    
    def get_available_activity_types(self) -> List[str]:
        """Get list of available activity types"""
        return list(self._strategies.keys())
