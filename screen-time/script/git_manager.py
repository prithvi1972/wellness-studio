#!/usr/bin/env python3
"""
Git Manager for Wellness Studio

A class to handle git operations for data synchronization.
Manages automatic pushing of data changes to the repository.

Usage:
    from git_manager import GitManager
    
    git_mgr = GitManager()
    git_mgr.sync_data_if_needed()
"""

import subprocess
import os
import datetime
from pathlib import Path
from typing import List, Tuple, Optional

class GitManager:
    """Manages git operations for data synchronization."""
    
    def __init__(self, repo_path: str = None, data_path: str = None):
        """
        Initialize GitManager.
        
        Args:
            repo_path: Path to the git repository root (default: parent of script dir)
            data_path: Path to the data directory to monitor (default: data/ relative to repo)
        """
        if repo_path is None:
            # Default to wellness-studio root (2 levels up from script directory)
            self.repo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        else:
            self.repo_path = os.path.abspath(repo_path)
            
        if data_path is None:
            self.data_path = os.path.join(self.repo_path, 'screen-time', 'data')
        else:
            self.data_path = os.path.abspath(data_path)
        
        self.git_executable = self._find_git_executable()
    
    def _find_git_executable(self) -> str:
        """Find the git executable."""
        try:
            result = subprocess.run(['which', 'git'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except FileNotFoundError:
            pass
        
        # Fallback to common locations
        for path in ['/usr/bin/git', '/usr/local/bin/git', '/opt/homebrew/bin/git']:
            if os.path.exists(path):
                return path
        
        raise RuntimeError("Git executable not found")
    
    def _run_git_command(self, args: List[str], cwd: str = None) -> Tuple[bool, str, str]:
        """
        Run a git command and return success status, stdout, and stderr.
        
        Args:
            args: Git command arguments
            cwd: Working directory (default: repo_path)
            
        Returns:
            Tuple of (success, stdout, stderr)
        """
        if cwd is None:
            cwd = self.repo_path
            
        try:
            result = subprocess.run(
                [self.git_executable] + args,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Git command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def is_git_repo(self) -> bool:
        """Check if the current directory is a git repository."""
        success, _, _ = self._run_git_command(['rev-parse', '--git-dir'])
        return success
    
    def has_uncommitted_changes(self, path: str = None) -> bool:
        """
        Check if there are uncommitted changes in the specified path.
        
        Args:
            path: Path to check (default: data_path)
            
        Returns:
            True if there are uncommitted changes
        """
        if path is None:
            path = self.data_path
        
        # Check if path exists and is tracked by git
        if not os.path.exists(path):
            return False
        
        # Get relative path from repo root
        try:
            rel_path = os.path.relpath(path, self.repo_path)
        except ValueError:
            return False
        
        # Check for changes in the specific path
        success, stdout, _ = self._run_git_command(['status', '--porcelain', rel_path])
        if not success:
            return False
        
        return bool(stdout.strip())
    
    def get_last_commit_time(self, path: str = None) -> Optional[datetime.datetime]:
        """
        Get the timestamp of the last commit that modified the specified path.
        
        Args:
            path: Path to check (default: data_path)
            
        Returns:
            Datetime of last commit or None if not found
        """
        if path is None:
            path = self.data_path
        
        # Get relative path from repo root
        try:
            rel_path = os.path.relpath(path, self.repo_path)
        except ValueError:
            return None
        
        # Get last commit time for the path
        success, stdout, _ = self._run_git_command([
            'log', '-1', '--format=%ci', '--', rel_path
        ])
        
        if not success or not stdout.strip():
            return None
        
        try:
            # Parse git timestamp format
            return datetime.datetime.strptime(stdout.strip(), '%Y-%m-%d %H:%M:%S %z')
        except ValueError:
            return None
    
    def add_and_commit_changes(self, message: str = None, path: str = None) -> bool:
        """
        Add and commit changes in the specified path.
        
        Args:
            message: Commit message (default: auto-generated)
            path: Path to commit (default: data_path)
            
        Returns:
            True if successful
        """
        if path is None:
            path = self.data_path
        
        if not self.has_uncommitted_changes(path):
            return True  # No changes to commit
        
        # Get relative path from repo root
        try:
            rel_path = os.path.relpath(path, self.repo_path)
        except ValueError:
            return False
        
        # Add changes
        success, _, stderr = self._run_git_command(['add', rel_path])
        if not success:
            print(f"Failed to add changes: {stderr}")
            return False
        
        # Generate commit message if not provided
        if message is None:
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            message = f"Auto-sync data changes - {timestamp}"
        
        # Commit changes
        success, _, stderr = self._run_git_command(['commit', '-m', message])
        if not success:
            print(f"Failed to commit changes: {stderr}")
            return False
        
        return True
    
    def push_changes(self) -> bool:
        """
        Push changes to the remote repository.
        
        Returns:
            True if successful
        """
        # Get current branch
        success, stdout, _ = self._run_git_command(['rev-parse', '--abbrev-ref', 'HEAD'])
        if not success:
            return False
        
        branch = stdout.strip()
        
        # Push to remote
        success, stdout, stderr = self._run_git_command(['push', 'origin', branch])
        if not success:
            print(f"Failed to push changes: {stderr}")
            return False
        
        return True
    
    def sync_data_if_needed(self, force: bool = False) -> bool:
        """
        Sync data changes to git if needed.
        
        Args:
            force: Force sync even if not needed
            
        Returns:
            True if sync was performed or not needed
        """
        if not self.is_git_repo():
            print("Not a git repository")
            return False
        
        if not self.has_uncommitted_changes():
            if force:
                print("No changes to sync, but force sync requested")
            else:
                print("No changes to sync")
            return True
        
        print("Changes detected, committing and pushing...")
        
        # Add and commit changes
        if not self.add_and_commit_changes():
            return False
        
        # Push changes
        if not self.push_changes():
            return False
        
        print("Data sync completed successfully")
        return True
    
    def get_repo_info(self) -> dict:
        """
        Get information about the git repository.
        
        Returns:
            Dictionary with repo information
        """
        info = {
            'is_git_repo': self.is_git_repo(),
            'repo_path': self.repo_path,
            'data_path': self.data_path,
            'has_uncommitted_changes': False,
            'last_commit_time': None
        }
        
        if info['is_git_repo']:
            info['has_uncommitted_changes'] = self.has_uncommitted_changes()
            info['last_commit_time'] = self.get_last_commit_time()
        
        return info

def main():
    """Main function for testing GitManager."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Git Manager for Wellness Studio')
    parser.add_argument('--check', action='store_true', help='Check repository status')
    parser.add_argument('--sync', action='store_true', help='Sync data changes')
    parser.add_argument('--force', action='store_true', help='Force sync even if no changes')
    
    args = parser.parse_args()
    
    git_mgr = GitManager()
    
    if args.check:
        info = git_mgr.get_repo_info()
        print("Repository Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")
    
    if args.sync:
        success = git_mgr.sync_data_if_needed(force=args.force)
        if success:
            print("Sync operation completed")
        else:
            print("Sync operation failed")

if __name__ == "__main__":
    main()
