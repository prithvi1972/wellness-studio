"""
Sync service using Strategy pattern
"""

import logging
from datetime import datetime, timedelta
from typing import Tuple, Optional
from pathlib import Path
from abc import ABC, abstractmethod

from ..core.config import Config
from ..core.database import DatabaseManager
from .git import GitService


class SyncStrategy(ABC):
    """Abstract sync strategy"""
    
    @abstractmethod
    def should_sync(self) -> Tuple[bool, str]:
        """Determine if sync should occur"""
        pass
    
    @abstractmethod
    def sync(self) -> bool:
        """Perform the sync operation"""
        pass


class TimeBasedSyncStrategy(SyncStrategy):
    """Sync based on time threshold"""
    
    def __init__(self, hours_threshold: int = 6):
        self.hours_threshold = hours_threshold
    
    def should_sync(self) -> Tuple[bool, str]:
        """Check if enough time has passed since last sync"""
        # This would be implemented by the SyncService
        return True, "Time-based sync check"
    
    def sync(self) -> bool:
        """Perform time-based sync"""
        return True


class ChangeBasedSyncStrategy(SyncStrategy):
    """Sync based on data changes"""
    
    def should_sync(self) -> Tuple[bool, str]:
        """Check if there are uncommitted changes"""
        # This would be implemented by the SyncService
        return True, "Change-based sync check"
    
    def sync(self) -> bool:
        """Perform change-based sync"""
        return True


class SyncService:
    """
    Sync service using Strategy pattern
    Handles synchronization of data to Git repository
    """
    
    def __init__(self, config: Optional[Config] = None, 
                 db_manager: Optional[DatabaseManager] = None,
                 git_service: Optional[GitService] = None):
        self.config = config or Config()
        self.db_manager = db_manager or DatabaseManager(self.config)
        self.git_service = git_service or GitService(self.config)
        self.logger = logging.getLogger(__name__)
        
        # Sync strategies
        self._strategies = {
            'time_based': TimeBasedSyncStrategy(self.config.sync.interval_hours),
            'change_based': ChangeBasedSyncStrategy()
        }
    
    def should_sync(self, force: bool = False) -> Tuple[bool, str]:
        """
        Determine if sync should occur
        
        Args:
            force: Force sync regardless of conditions
            
        Returns:
            Tuple of (should_sync, reason)
        """
        if force:
            return True, "Force sync requested"
        
        # Check time-based sync
        last_sync = self.db_manager.get_last_sync_time()
        if last_sync:
            time_since_sync = datetime.now() - last_sync
            if time_since_sync < timedelta(hours=self.config.sync.interval_hours):
                return False, f"Last sync was {time_since_sync} ago, threshold is {self.config.sync.interval_hours} hours"
        
        # Check for changes
        if not self.git_service.has_uncommitted_changes():
            return False, "No uncommitted changes detected"
        
        return True, "Sync conditions met"
    
    def sync_data(self, force: bool = False) -> bool:
        """
        Synchronize data to Git repository
        
        Args:
            force: Force sync regardless of conditions
            
        Returns:
            True if sync was successful
        """
        try:
            # Check if sync should occur
            should_sync, reason = self.should_sync(force)
            if not should_sync:
                self.logger.info(f"Sync skipped: {reason}")
                return True
            
            self.logger.info(f"Starting data synchronization: {reason}")
            
            # Check if Git repository exists
            if not self.git_service.is_git_repo():
                self.logger.error("Not a Git repository")
                return False
            
            # Add and commit changes
            files_to_commit = ['data/', 'logs/']
            commit_message = f"Auto-sync screen time data - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            if not self.git_service.add_and_commit(files_to_commit, commit_message):
                self.logger.error("Failed to commit changes")
                return False
            
            # Push to remote
            if not self.git_service.push():
                self.logger.error("Failed to push changes")
                return False
            
            # Update last sync time
            self.db_manager.update_last_sync_time()
            
            self.logger.info("Data synchronization completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error during sync: {e}")
            return False
    
    def get_sync_status(self) -> dict:
        """Get current sync status"""
        last_sync = self.db_manager.get_last_sync_time()
        has_changes = self.git_service.has_uncommitted_changes()
        git_status = self.git_service.get_status()
        remote_url = self.git_service.get_remote_url()
        
        return {
            'last_sync': last_sync.isoformat() if last_sync else None,
            'has_uncommitted_changes': has_changes,
            'git_status': git_status,
            'remote_url': remote_url,
            'sync_interval_hours': self.config.sync.interval_hours,
            'auto_sync_enabled': self.config.sync.auto_sync
        }
    
    def register_strategy(self, name: str, strategy: SyncStrategy):
        """Register a new sync strategy"""
        self._strategies[name] = strategy
        self.logger.info(f"Registered sync strategy: {name}")
    
    def get_available_strategies(self) -> list:
        """Get list of available sync strategies"""
        return list(self._strategies.keys())
