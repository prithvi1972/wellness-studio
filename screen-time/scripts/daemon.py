#!/usr/bin/env python3
"""
Single Instance Screen Time Daemon - Ensures exactly one daemon is always running
"""

import os
import sys
import time
import signal
import logging
import sqlite3
import fcntl
import atexit
from datetime import datetime
from pathlib import Path

# Database configuration - use centralized config
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import DATABASE_PATH
DB_PATH = str(DATABASE_PATH)

class ScreenTimeDaemon:
    def __init__(self, interval_seconds=300, pid_file="logs/daemon.pid"):
        self.interval_seconds = interval_seconds
        self.running = False
        self.pid_file = Path(pid_file)
        self.pid_file.parent.mkdir(parents=True, exist_ok=True)
        self.pid_file_handle = None
        
        # Setup logging
        self._setup_logging()
        
        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Screen Time Daemon initialized - logging every {interval_seconds} seconds")
    
    def _setup_logging(self):
        """Setup logging for the daemon"""
        # Use the script directory for logs
        script_dir = Path(__file__).parent
        log_dir = script_dir / "logs"
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / "daemon.log"
        
        logging.basicConfig(
            level=logging.INFO,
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
    
    def _acquire_pid_file(self):
        """Acquire PID file with exclusive lock to prevent multiple instances"""
        try:
            # Try to open PID file in write mode
            self.pid_file_handle = open(self.pid_file, 'w')
            
            # Try to acquire exclusive lock (non-blocking)
            fcntl.flock(self.pid_file_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            
            # Write current PID
            self.pid_file_handle.write(str(os.getpid()))
            self.pid_file_handle.flush()
            
            # Register cleanup function
            atexit.register(self._cleanup_pid_file)
            
            self.logger.info(f"Acquired PID file: {self.pid_file}")
            return True
            
        except (IOError, OSError) as e:
            if self.pid_file_handle:
                self.pid_file_handle.close()
                self.pid_file_handle = None
            
            # Check if another instance is running
            if self._is_other_instance_running():
                self.logger.error(f"Another daemon instance is already running!")
                return False
            else:
                # Stale PID file, remove it and try again
                self.logger.warning(f"Removing stale PID file: {self.pid_file}")
                self.pid_file.unlink(missing_ok=True)
                return self._acquire_pid_file()
    
    def _is_other_instance_running(self):
        """Check if another daemon instance is running"""
        if not self.pid_file.exists():
            return False
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Check if process is running
            os.kill(pid, 0)
            return True
            
        except (ValueError, OSError, FileNotFoundError):
            return False
    
    def _check_auto_sync(self):
        """Check if auto-sync should be performed"""
        try:
            # Import and run auto-sync
            import subprocess
            import sys
            
            auto_sync_script = Path(__file__).parent / "auto_sync.py"
            if auto_sync_script.exists():
                result = subprocess.run([sys.executable, str(auto_sync_script)], 
                                      capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    self.logger.info("Auto-sync completed successfully")
                else:
                    self.logger.warning(f"Auto-sync failed: {result.stderr}")
            else:
                self.logger.warning("Auto-sync script not found")
                
        except Exception as e:
            self.logger.error(f"Error during auto-sync check: {e}")
    
    def _cleanup_pid_file(self):
        """Clean up PID file on exit"""
        if self.pid_file_handle:
            try:
                fcntl.flock(self.pid_file_handle.fileno(), fcntl.LOCK_UN)
                self.pid_file_handle.close()
            except:
                pass
            self.pid_file_handle = None
        
        # Remove PID file
        try:
            self.pid_file.unlink(missing_ok=True)
            self.logger.info(f"Cleaned up PID file: {self.pid_file}")
        except:
            pass
    
    def _ensure_database_exists(self):
        """Create the database and table if they don't exist"""
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        
        with sqlite3.connect(DB_PATH) as conn:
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
            
            conn.commit()
    
    def log_activity(self):
        """Log current screen activity"""
        try:
            self._ensure_database_exists()
            
            with sqlite3.connect(DB_PATH) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO screen_time_logs 
                    (timestamp, activity_type)
                    VALUES (?, ?)
                ''', (datetime.now().isoformat(), 'screen_active'))
                conn.commit()
                
                entry_id = cursor.lastrowid
                self.logger.debug(f"Logged screen activity with ID {entry_id}")
                
        except Exception as e:
            self.logger.error(f"Error logging activity: {e}")
    
    def run(self):
        """Main daemon loop"""
        # Try to acquire PID file (prevent multiple instances)
        if not self._acquire_pid_file():
            self.logger.error("Failed to acquire PID file. Another instance may be running.")
            sys.exit(1)
        
        self.logger.info("Starting Screen Time Daemon...")
        self.running = True
        
        try:
            while self.running:
                self.log_activity()
                
                # Check for auto-sync (every 10th iteration to avoid too frequent checks)
                if hasattr(self, 'sync_counter'):
                    self.sync_counter += 1
                else:
                    self.sync_counter = 0
                
                if self.sync_counter >= 10:  # Check every 10 iterations (50 minutes with 5-min intervals)
                    self.sync_counter = 0
                    self._check_auto_sync()
                
                # Sleep for the specified interval
                time.sleep(self.interval_seconds)
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt, shutting down...")
        except Exception as e:
            self.logger.error(f"Unexpected error in daemon loop: {e}")
        finally:
            self.logger.info("Screen Time Daemon stopped")
            self._cleanup_pid_file()
    
    def stop(self):
        """Stop the daemon"""
        self.running = False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Single Instance Screen Time Daemon')
    parser.add_argument('--interval', '-i', type=int, default=300,
                       help='Logging interval in seconds (default: 300)')
    parser.add_argument('--daemon', '-d', action='store_true',
                       help='Run as daemon (fork to background)')
    parser.add_argument('--pidfile', '-p', 
                       default='logs/daemon.pid',
                       help='PID file location')
    
    args = parser.parse_args()
    
    if args.daemon:
        # Fork to background
        try:
            pid = os.fork()
            if pid > 0:
                # Parent process - write PID and exit
                script_dir = Path(__file__).parent
                pid_file = script_dir / args.pidfile
                pid_file.parent.mkdir(parents=True, exist_ok=True)
                with open(pid_file, 'w') as f:
                    f.write(str(pid))
                print(f"Daemon started with PID {pid}")
                print(f"PID file: {pid_file}")
                print(f"Log file: {script_dir}/logs/daemon.log")
                sys.exit(0)
        except OSError as e:
            print(f"Failed to fork daemon: {e}")
            sys.exit(1)
        
        # Child process continues...
        os.setsid()  # Create new session
        os.chdir(Path(__file__).parent)  # Change to script directory
        os.umask(0)  # Reset file mode
    
    # Create and run daemon
    daemon = ScreenTimeDaemon(args.interval, args.pidfile)
    daemon.run()


if __name__ == "__main__":
    main()
