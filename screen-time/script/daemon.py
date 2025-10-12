#!/usr/bin/env python3
"""
Screen Time Tracker Daemon
A continuously running background process that logs screen time activity.
"""

import os
import sys
import time
import signal
import logging
import argparse
from datetime import datetime
from pathlib import Path

# Add script directory to path for imports
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from screen_time_tracker import ScreenTimeTracker

class ScreenTimeDaemon:
    def __init__(self, log_interval=60, data_dir=None):
        """
        Initialize the screen time daemon.
        
        Args:
            log_interval: How often to log activity in seconds (default: 60)
            data_dir: Directory for data files (default: ../data)
        """
        self.log_interval = log_interval
        self.running = False
        self.tracker = ScreenTimeTracker()
        
        # Setup logging
        self.setup_logging()
        
        # Setup signal handlers
        signal.signal(signal.SIGTERM, self.signal_handler)
        signal.signal(signal.SIGINT, self.signal_handler)
        
        self.logger.info(f"Screen Time Daemon initialized - logging every {log_interval} seconds")
    
    def setup_logging(self):
        """Setup logging for the daemon."""
        log_dir = Path(script_dir) / ".." / "logs"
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
        self.logger = logging.getLogger('screen_time_daemon')
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    def log_activity(self):
        """Log current screen activity."""
        try:
            # Log a screen active event
            self.tracker.log_screen_activity("screen_active")
            self.logger.debug("Logged screen activity")
        except Exception as e:
            self.logger.error(f"Error logging activity: {e}")
    
    def run(self):
        """Main daemon loop."""
        self.logger.info("Starting Screen Time Daemon...")
        self.running = True
        
        try:
            while self.running:
                self.log_activity()
                
                # Sleep for the specified interval
                time.sleep(self.log_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt, shutting down...")
        except Exception as e:
            self.logger.error(f"Unexpected error in daemon loop: {e}")
        finally:
            self.logger.info("Screen Time Daemon stopped")
    
    def stop(self):
        """Stop the daemon."""
        self.running = False

def main():
    # Get default interval from environment variable (5 minutes = 300 seconds)
    default_interval = int(os.environ.get('SCREEN_TIME_INTERVAL', '300'))
    
    parser = argparse.ArgumentParser(description='Screen Time Tracker Daemon')
    parser.add_argument('--interval', '-i', type=int, default=default_interval,
                       help=f'Logging interval in seconds (default: {default_interval} from SCREEN_TIME_INTERVAL env var)')
    parser.add_argument('--daemon', '-d', action='store_true',
                       help='Run as daemon (fork to background)')
    parser.add_argument('--pidfile', '-p', 
                       default=str(Path(script_dir) / ".." / "logs" / "daemon.pid"),
                       help='PID file location')
    
    args = parser.parse_args()
    
    if args.daemon:
        # Fork to background
        try:
            pid = os.fork()
            if pid > 0:
                # Parent process - write PID and exit
                with open(args.pidfile, 'w') as f:
                    f.write(str(pid))
                print(f"Daemon started with PID {pid}")
                print(f"PID file: {args.pidfile}")
                print(f"Log file: {Path(script_dir) / '..' / 'logs' / 'daemon.log'}")
                sys.exit(0)
        except OSError as e:
            print(f"Failed to fork daemon: {e}")
            sys.exit(1)
        
        # Child process continues...
        os.setsid()  # Create new session
        os.chdir('/')  # Change to root directory
        os.umask(0)  # Reset file mode
    
    # Create and run daemon
    daemon = ScreenTimeDaemon(log_interval=args.interval)
    daemon.run()

if __name__ == "__main__":
    main()
