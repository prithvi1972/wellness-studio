#!/usr/bin/env python3
"""
Auto Sync Script for Wellness Studio

Automatically syncs data changes to git if the last sync was more than 6 hours ago
and there are changes in the data folder.

Usage:
    python auto_sync.py [--force] [--check] [--hours HOURS]
    
Example:
    python auto_sync.py --hours 6 --check
    python auto_sync.py --force
"""

import argparse
import datetime
import os
import sys
from pathlib import Path
from typing import Tuple

# Add script directory to path for imports
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from screen_time_tracker import ScreenTimeTracker
from git_manager import GitManager

class AutoSyncManager:
    """Manages automatic synchronization of data to git."""
    
    def __init__(self, hours_threshold: int = 6):
        """
        Initialize AutoSyncManager.
        
        Args:
            hours_threshold: Hours threshold for sync check (default: 6)
        """
        self.hours_threshold = hours_threshold
        self.tracker = ScreenTimeTracker()
        self.git_mgr = GitManager()
    
    def should_sync(self) -> Tuple[bool, str]:
        """
        Check if data should be synced based on time threshold and changes.
        
        Returns:
            Tuple of (should_sync, reason)
        """
        # Check if git repository exists
        if not self.git_mgr.is_git_repo():
            return False, "Not a git repository"
        
        # Check if there are uncommitted changes
        if not self.git_mgr.has_uncommitted_changes():
            return False, "No uncommitted changes in data folder"
        
        # Get last sync time from database
        last_sync_str = self.tracker.get_last_sync_time()
        
        try:
            last_sync = datetime.datetime.strptime(last_sync_str, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            # If we can't parse the timestamp, assume we should sync
            return True, "Invalid last sync timestamp, syncing now"
        
        # Calculate time difference
        now = datetime.datetime.now()
        time_diff = now - last_sync
        hours_since_sync = time_diff.total_seconds() / 3600
        
        if hours_since_sync >= self.hours_threshold:
            return True, f"Last sync was {hours_since_sync:.1f} hours ago (threshold: {self.hours_threshold} hours)"
        else:
            return False, f"Last sync was {hours_since_sync:.1f} hours ago (threshold: {self.hours_threshold} hours)"
    
    def sync_data(self, force: bool = False) -> bool:
        """
        Sync data to git if conditions are met.
        
        Args:
            force: Force sync even if conditions aren't met
            
        Returns:
            True if sync was successful or not needed
        """
        if not force:
            should_sync, reason = self.should_sync()
            if not should_sync:
                print(f"Sync not needed: {reason}")
                return True
        
        print("Starting data synchronization...")
        
        # Perform git sync
        success = self.git_mgr.sync_data_if_needed(force=force)
        if not success:
            print("Git sync failed")
            return False
        
        # Update last sync time in database
        sync_time = self.tracker.update_last_sync_time()
        print(f"Updated last sync time to: {sync_time}")
        
        return True
    
    def get_status(self) -> dict:
        """
        Get current sync status information.
        
        Returns:
            Dictionary with status information
        """
        should_sync, reason = self.should_sync()
        
        # Get git repository info
        git_info = self.git_mgr.get_repo_info()
        
        # Get last sync time
        last_sync_str = self.tracker.get_last_sync_time()
        
        status = {
            'should_sync': should_sync,
            'reason': reason,
            'last_sync_time': last_sync_str,
            'hours_threshold': self.hours_threshold,
            'git_info': git_info
        }
        
        # Calculate time since last sync
        try:
            last_sync = datetime.datetime.strptime(last_sync_str, '%Y-%m-%d %H:%M:%S')
            now = datetime.datetime.now()
            hours_since_sync = (now - last_sync).total_seconds() / 3600
            status['hours_since_sync'] = hours_since_sync
        except ValueError:
            status['hours_since_sync'] = None
        
        return status
    
    def print_status(self):
        """Print current status information."""
        status = self.get_status()
        
        print("Auto Sync Status")
        print("=" * 50)
        print(f"Should sync: {status['should_sync']}")
        print(f"Reason: {status['reason']}")
        print(f"Last sync time: {status['last_sync_time']}")
        print(f"Hours since sync: {status['hours_since_sync']:.1f}" if status['hours_since_sync'] else "Hours since sync: Unknown")
        print(f"Hours threshold: {status['hours_threshold']}")
        print()
        
        git_info = status['git_info']
        print("Git Repository Info")
        print("-" * 30)
        print(f"Is git repo: {git_info['is_git_repo']}")
        print(f"Repo path: {git_info['repo_path']}")
        print(f"Data path: {git_info['data_path']}")
        print(f"Has uncommitted changes: {git_info['has_uncommitted_changes']}")
        print(f"Last commit time: {git_info['last_commit_time']}")

def main():
    """Main function for auto sync script."""
    parser = argparse.ArgumentParser(description='Auto sync data to git')
    parser.add_argument('--force', action='store_true', 
                       help='Force sync even if conditions aren\'t met')
    parser.add_argument('--check', action='store_true', 
                       help='Check status without syncing')
    parser.add_argument('--sync', action='store_true', 
                       help='Sync data if conditions are met')
    parser.add_argument('--hours', type=int, default=6, 
                       help='Hours threshold for sync check (default: 6)')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Verbose output')
    
    args = parser.parse_args()
    
    # Create auto sync manager
    auto_sync = AutoSyncManager(hours_threshold=args.hours)
    
    if args.check:
        # Just check and display status
        auto_sync.print_status()
        return
    
    if args.sync or args.force:
        # Perform sync
        success = auto_sync.sync_data(force=args.force)
    else:
        # Default behavior: check and sync if needed
        auto_sync.print_status()
        success = auto_sync.sync_data(force=False)
    
    if success:
        print("Auto sync completed successfully")
        if args.verbose:
            auto_sync.print_status()
    else:
        print("Auto sync failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
