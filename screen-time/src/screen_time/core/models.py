"""
Data models for screen time tracking
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class ScreenTimeEntry:
    """Screen time entry model"""
    id: Optional[int] = None
    timestamp: Optional[datetime] = None
    session_start: Optional[datetime] = None
    session_end: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    activity_type: str = 'screen_active'
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'session_start': self.session_start.isoformat() if self.session_start else None,
            'session_end': self.session_end.isoformat() if self.session_end else None,
            'duration_seconds': self.duration_seconds,
            'activity_type': self.activity_type,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @property
    def duration_hours(self) -> float:
        """Get duration in hours"""
        if self.duration_seconds is None:
            return 0.0
        return self.duration_seconds / 3600.0


@dataclass
class RuntimeConfig:
    """Runtime configuration model"""
    id: Optional[int] = None
    config_key: str = ''
    config_value: str = ''
    description: str = ''
    updated_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'config_key': self.config_key,
            'config_value': self.config_value,
            'description': self.description,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class DailyStats:
    """Daily statistics model"""
    date: str
    entries: int
    duration_seconds: int
    duration_hours: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'date': self.date,
            'entries': self.entries,
            'duration_seconds': self.duration_seconds,
            'duration_hours': self.duration_hours
        }


@dataclass
class HourlyStats:
    """Hourly statistics model"""
    hour: int
    entries: int
    duration_seconds: int
    duration_hours: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'hour': self.hour,
            'entries': self.entries,
            'duration_seconds': self.duration_seconds,
            'duration_hours': self.duration_hours
        }


@dataclass
class SummaryStats:
    """Summary statistics model"""
    total_entries: int
    total_hours: float
    avg_daily_hours: float
    max_daily_hours: float
    min_daily_hours: float
    days_analyzed: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'total_entries': self.total_entries,
            'total_hours': round(self.total_hours, 2),
            'avg_daily_hours': round(self.avg_daily_hours, 2),
            'max_daily_hours': round(self.max_daily_hours, 2),
            'min_daily_hours': round(self.min_daily_hours, 2),
            'days_analyzed': self.days_analyzed
        }
