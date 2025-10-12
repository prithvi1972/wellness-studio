"""
Git service using Facade pattern
"""

import subprocess
import os
import logging
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime

from ..core.config import Config


class GitService:
    """
    Facade for Git operations
    Provides a simplified interface for Git operations
    """
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.repo_path = Path.cwd()
        self.data_path = self.repo_path / "data"
        self.logger = logging.getLogger(__name__)
        self.git_executable = self._find_git_executable()
        
        if not self.git_executable:
            raise RuntimeError("Git executable not found. Please ensure Git is installed and in your PATH.")
    
    def _find_git_executable(self) -> Optional[str]:
        """Find Git executable"""
        for git_cmd in ['git', '/usr/bin/git', '/usr/local/bin/git']:
            try:
                result = subprocess.run([git_cmd, '--version'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return git_cmd
            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue
        return None
    
    def _run_git_command(self, command: List[str], cwd: Optional[Path] = None) -> Tuple[bool, str]:
        """Run a Git command and return success status and output"""
        try:
            result = subprocess.run(
                [self.git_executable] + command,
                cwd=cwd or self.repo_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0, result.stdout.strip()
        except subprocess.TimeoutExpired:
            self.logger.error(f"Git command timed out: {' '.join(command)}")
            return False, "Command timed out"
        except Exception as e:
            self.logger.error(f"Error running Git command: {e}")
            return False, str(e)
    
    def is_git_repo(self) -> bool:
        """Check if current directory is a Git repository"""
        success, _ = self._run_git_command(['rev-parse', '--git-dir'])
        return success
    
    def has_uncommitted_changes(self, path: Optional[Path] = None) -> bool:
        """Check if there are uncommitted changes in the specified path"""
        target_path = path or self.data_path
        success, output = self._run_git_command(['status', '--porcelain', str(target_path)])
        return success and bool(output.strip())
    
    def get_last_commit_time(self) -> Optional[datetime]:
        """Get the timestamp of the last commit"""
        success, output = self._run_git_command(['log', '-1', '--format=%ci'])
        if success and output:
            try:
                return datetime.fromisoformat(output.replace(' ', 'T'))
            except ValueError:
                pass
        return None
    
    def add_and_commit(self, files: List[str], commit_message: str) -> bool:
        """Add files and commit changes"""
        # Add files
        for file_path in files:
            success, _ = self._run_git_command(['add', file_path])
            if not success:
                self.logger.error(f"Failed to add file: {file_path}")
                return False
        
        # Commit changes
        success, _ = self._run_git_command(['commit', '-m', commit_message])
        if not success:
            self.logger.error("Failed to commit changes")
            return False
        
        self.logger.info(f"Successfully committed {len(files)} files")
        return True
    
    def push(self) -> bool:
        """Push changes to remote repository"""
        success, output = self._run_git_command(['push', self.config.sync.git_remote])
        if not success:
            self.logger.error(f"Failed to push changes: {output}")
            return False
        
        self.logger.info("Successfully pushed changes to remote")
        return True
    
    def get_status(self) -> str:
        """Get Git status"""
        success, output = self._run_git_command(['status', '--short'])
        return output if success else "Error getting status"
    
    def get_remote_url(self) -> Optional[str]:
        """Get remote repository URL"""
        success, output = self._run_git_command(['remote', 'get-url', self.config.sync.git_remote])
        return output if success else None
