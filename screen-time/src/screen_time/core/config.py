"""
Configuration management using Singleton pattern
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class DatabaseConfig:
    """Database configuration"""
    path: str
    backup_enabled: bool = True
    backup_retention_days: int = 30


@dataclass
class DaemonConfig:
    """Daemon configuration"""
    interval_seconds: int = 300  # 5 minutes
    log_level: str = "INFO"
    pid_file: str = "logs/daemon.pid"
    log_file: str = "logs/daemon.log"


@dataclass
class WebConfig:
    """Web server configuration"""
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = False
    log_file: str = "logs/web_server.log"


@dataclass
class SyncConfig:
    """Sync configuration"""
    interval_hours: int = 6
    auto_sync: bool = True
    git_remote: str = "origin"


class Config:
    """
    Singleton configuration manager
    Loads configuration from environment variables and config files
    """
    
    _instance: Optional['Config'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'Config':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._load_config()
            Config._initialized = True
    
    def _load_config(self):
        """Load configuration from environment and config files"""
        # Load from environment variables
        self.database = DatabaseConfig(
            path=os.environ.get('DATABASE_PATH', 'data/screen_time.db'),
            backup_enabled=os.environ.get('DATABASE_BACKUP_ENABLED', 'true').lower() == 'true',
            backup_retention_days=int(os.environ.get('DATABASE_BACKUP_RETENTION_DAYS', '30'))
        )
        
        self.daemon = DaemonConfig(
            interval_seconds=int(os.environ.get('SCREEN_TIME_INTERVAL', '300')),
            log_level=os.environ.get('LOG_LEVEL', 'INFO'),
            pid_file=os.environ.get('DAEMON_PID_FILE', 'logs/daemon.pid'),
            log_file=os.environ.get('DAEMON_LOG_FILE', 'logs/daemon.log')
        )
        
        self.web = WebConfig(
            host=os.environ.get('WEB_HOST', '127.0.0.1'),
            port=int(os.environ.get('WEB_PORT', '8000')),
            debug=os.environ.get('WEB_DEBUG', 'false').lower() == 'true',
            log_file=os.environ.get('WEB_LOG_FILE', 'logs/web_server.log')
        )
        
        self.sync = SyncConfig(
            interval_hours=int(os.environ.get('AUTO_SYNC_INTERVAL_HOURS', '6')),
            auto_sync=os.environ.get('AUTO_SYNC_ENABLED', 'true').lower() == 'true',
            git_remote=os.environ.get('GIT_REMOTE', 'origin')
        )
        
        # Load from config file if exists
        self._load_config_file()
    
    def _load_config_file(self):
        """Load additional configuration from config.env file"""
        config_file = Path('config.env')
        if config_file.exists():
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
            
            # Reload configuration with updated environment variables
            self._load_config()
    
    def get_database_path(self) -> str:
        """Get absolute path to database file"""
        return os.path.abspath(self.database.path)
    
    def get_log_directory(self) -> str:
        """Get log directory path"""
        return os.path.dirname(self.daemon.log_file)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'database': {
                'path': self.database.path,
                'backup_enabled': self.database.backup_enabled,
                'backup_retention_days': self.database.backup_retention_days
            },
            'daemon': {
                'interval_seconds': self.daemon.interval_seconds,
                'log_level': self.daemon.log_level,
                'pid_file': self.daemon.pid_file,
                'log_file': self.daemon.log_file
            },
            'web': {
                'host': self.web.host,
                'port': self.web.port,
                'debug': self.web.debug,
                'log_file': self.web.log_file
            },
            'sync': {
                'interval_hours': self.sync.interval_hours,
                'auto_sync': self.sync.auto_sync,
                'git_remote': self.sync.git_remote
            }
        }
