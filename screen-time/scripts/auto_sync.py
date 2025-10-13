#!/usr/bin/env python3
"""
Auto-sync script for Screen Time Tracker
Pushes database changes to git at configured intervals
"""

import os
import sys
import sqlite3
import subprocess
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from config import DATABASE_PATH, AUTO_SYNC_INTERVAL_HOURS, LOG_DIR

class AutoSyncManager:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.sync_interval_hours = AUTO_SYNC_INTERVAL_HOURS
        self.logger = self._setup_logging()
        
    def _setup_logging(self):
        """Setup logging for auto-sync"""
        log_file = LOG_DIR / "auto_sync.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def get_last_sync_time(self):
        """Get the last sync time from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT config_value FROM runtime_config 
                WHERE config_key = 'last_sync_time'
            """)
            
            result = cursor.fetchone()
            conn.close()
            
            if result and result[0]:
                return datetime.fromisoformat(result[0])
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting last sync time: {e}")
            return None
    
    def update_last_sync_time(self):
        """Update the last sync time in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            current_time = datetime.now().isoformat()
            cursor.execute("""
                INSERT OR REPLACE INTO runtime_config 
                (config_key, config_value, description, updated_at) 
                VALUES (?, ?, ?, ?)
            """, ('last_sync_time', current_time, 'Last git sync timestamp', current_time))
            
            conn.commit()
            conn.close()
            self.logger.info(f"Updated last sync time to {current_time}")
            
        except Exception as e:
            self.logger.error(f"Error updating last sync time: {e}")
    
    def has_data_changes(self):
        """Check if there are new entries since last sync"""
        try:
            last_sync = self.get_last_sync_time()
            if not last_sync:
                return True  # First sync
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT COUNT(*) FROM screen_time_logs 
                WHERE created_at > ?
            """, (last_sync.isoformat(),))
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count > 0
            
        except Exception as e:
            self.logger.error(f"Error checking data changes: {e}")
            return False
    
    def git_add_and_commit(self):
        """Add database changes and commit to git"""
        try:
            # Change to project root directory
            project_root = Path(__file__).parent.parent.parent
            os.chdir(project_root)
            
            # Add database file (relative to project root)
            db_relative_path = str(DATABASE_PATH.relative_to(project_root))
            subprocess.run(['git', 'add', db_relative_path], 
                         check=True, capture_output=True, text=True)
            
            # Check if there are changes to commit
            result = subprocess.run(['git', 'diff', '--cached', '--quiet'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info("No changes to commit")
                return True
            
            # Commit changes
            commit_message = f"Auto-sync: Update screen time data - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            subprocess.run(['git', 'commit', '-m', commit_message], 
                         check=True, capture_output=True, text=True)
            
            self.logger.info(f"Committed changes: {commit_message}")
            return True
            
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Git command failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error in git operations: {e}")
            return False
    
    def git_push(self):
        """Push changes to remote repository"""
        try:
            project_root = Path(__file__).parent.parent.parent
            os.chdir(project_root)
            
            # Push to current branch
            subprocess.run(['git', 'push'], check=True, 
                         capture_output=True, text=True)
            
            self.logger.info("Successfully pushed changes to remote repository")
            return True
            
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Git push failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error pushing to remote: {e}")
            return False
    
    def should_sync(self):
        """Check if it's time to sync based on interval"""
        last_sync = self.get_last_sync_time()
        if not last_sync:
            return True  # First sync
        
        time_since_sync = datetime.now() - last_sync
        return time_since_sync >= timedelta(hours=self.sync_interval_hours)
    
    def sync(self):
        """Perform the sync operation"""
        self.logger.info("Starting auto-sync check...")
        
        # Check if it's time to sync
        if not self.should_sync():
            self.logger.info("Not time to sync yet")
            return True
        
        # Check if there are data changes
        if not self.has_data_changes():
            self.logger.info("No data changes since last sync")
            return True
        
        self.logger.info("Data changes detected, starting sync...")
        
        # Add and commit changes
        if not self.git_add_and_commit():
            self.logger.error("Failed to commit changes")
            return False
        
        # Push to remote
        if not self.git_push():
            self.logger.error("Failed to push changes")
            return False
        
        # Update last sync time
        self.update_last_sync_time()
        
        self.logger.info("Auto-sync completed successfully")
        return True

def main():
    """Main function"""
    sync_manager = AutoSyncManager()
    success = sync_manager.sync()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
