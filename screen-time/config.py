"""
Configuration settings for Screen Time Tracker
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Database configuration
DATABASE_PATH = BASE_DIR / "data" / "screen_time.db"

# Logging configuration
LOG_DIR = BASE_DIR / "logs"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Daemon configuration
DAEMON_PID_FILE = LOG_DIR / "daemon.pid"
DAEMON_LOG_FILE = LOG_DIR / "daemon.log"
WEB_SERVER_LOG_FILE = LOG_DIR / "web_server.log"

# Screen time tracking
SCREEN_TIME_INTERVAL = int(os.getenv("SCREEN_TIME_INTERVAL", "300"))  # 5 minutes in seconds

# Web server configuration
WEB_HOST = os.getenv("WEB_HOST", "127.0.0.1")
WEB_PORT = int(os.getenv("WEB_PORT", "8000"))

# Auto-sync configuration
AUTO_SYNC_INTERVAL_HOURS = int(os.getenv("AUTO_SYNC_INTERVAL_HOURS", "6"))

# Ensure directories exist
LOG_DIR.mkdir(exist_ok=True)
(BASE_DIR / "data").mkdir(exist_ok=True)
