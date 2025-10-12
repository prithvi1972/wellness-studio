"""
Screen Time Daemon using Observer pattern
"""

import os
import sys
import time
import signal
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Callable, Optional
from abc import ABC, abstractmethod

from ..core.config import Config
from ..core.tracker import ScreenTimeTracker
from ..services.data import DataService


class DaemonObserver(ABC):
    """Abstract observer for daemon events"""
    
    @abstractmethod
    def on_activity_logged(self, entry_id: int, activity_type: str):
        """Called when activity is logged"""
        pass
    
    @abstractmethod
    def on_daemon_started(self):
        """Called when daemon starts"""
        pass
    
    @abstractmethod
    def on_daemon_stopped(self):
        """Called when daemon stops"""
        pass


class ScreenTimeDaemon:
    """
    Screen Time Daemon using Observer pattern
    Continuously logs screen activity at configurable intervals
    """
    
    def __init__(self, config: Optional[Config] = None, data_service: Optional[DataService] = None):
        self.config = config or Config()
        self.data_service = data_service or DataService(self.config)
        self.running = False
        self.observers: List[DaemonObserver] = []
        
        # Setup logging
        self._setup_logging()
        
        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Screen Time Daemon initialized - logging every {self.config.daemon.interval_seconds} seconds")
    
    def _setup_logging(self):
        """Setup logging for the daemon"""
        log_dir = Path(self.config.get_log_directory())
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / "daemon.log"
        
        logging.basicConfig(
            level=getattr(logging, self.config.daemon.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
        self._notify_observers('on_daemon_stopped')
    
    def add_observer(self, observer: DaemonObserver):
        """Add an observer"""
        self.observers.append(observer)
        self.logger.debug(f"Added observer: {type(observer).__name__}")
    
    def remove_observer(self, observer: DaemonObserver):
        """Remove an observer"""
        if observer in self.observers:
            self.observers.remove(observer)
            self.logger.debug(f"Removed observer: {type(observer).__name__}")
    
    def _notify_observers(self, method_name: str, *args, **kwargs):
        """Notify all observers of an event"""
        for observer in self.observers:
            try:
                method = getattr(observer, method_name)
                method(*args, **kwargs)
            except Exception as e:
                self.logger.error(f"Error notifying observer {type(observer).__name__}: {e}")
    
    def log_activity(self):
        """Log current screen activity"""
        try:
            entry_id = self.data_service.log_activity("screen_active")
            self.logger.debug(f"Logged screen activity with ID {entry_id}")
            self._notify_observers('on_activity_logged', entry_id, 'screen_active')
        except Exception as e:
            self.logger.error(f"Error logging activity: {e}")
    
    def run(self):
        """Main daemon loop"""
        self.logger.info("Starting Screen Time Daemon...")
        self.running = True
        self._notify_observers('on_daemon_started')
        
        try:
            while self.running:
                self.log_activity()
                
                # Sleep for the specified interval
                time.sleep(self.config.daemon.interval_seconds)
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt, shutting down...")
        except Exception as e:
            self.logger.error(f"Unexpected error in daemon loop: {e}")
        finally:
            self.logger.info("Screen Time Daemon stopped")
            self._notify_observers('on_daemon_stopped')
    
    def stop(self):
        """Stop the daemon"""
        self.running = False
    
    def is_running(self) -> bool:
        """Check if daemon is running"""
        return self.running
