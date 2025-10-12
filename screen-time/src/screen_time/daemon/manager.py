"""
Daemon Manager using Command pattern
"""

import os
import sys
import subprocess
import signal
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from abc import ABC, abstractmethod

from ..core.config import Config
from ..services.data import DataService
from .daemon import ScreenTimeDaemon


class Command(ABC):
    """Abstract command interface"""
    
    @abstractmethod
    def execute(self) -> bool:
        """Execute the command"""
        pass


class StartDaemonCommand(Command):
    """Command to start the daemon"""
    
    def __init__(self, manager: 'DaemonManager', interval: Optional[int] = None):
        self.manager = manager
        self.interval = interval
    
    def execute(self) -> bool:
        return self.manager._start_daemon(self.interval)


class StopDaemonCommand(Command):
    """Command to stop the daemon"""
    
    def __init__(self, manager: 'DaemonManager'):
        self.manager = manager
    
    def execute(self) -> bool:
        return self.manager._stop_daemon()


class RestartDaemonCommand(Command):
    """Command to restart the daemon"""
    
    def __init__(self, manager: 'DaemonManager', interval: Optional[int] = None):
        self.manager = manager
        self.interval = interval
    
    def execute(self) -> bool:
        return self.manager._restart_daemon(self.interval)


class StatusDaemonCommand(Command):
    """Command to get daemon status"""
    
    def __init__(self, manager: 'DaemonManager'):
        self.manager = manager
    
    def execute(self) -> bool:
        self.manager._show_status()
        return True


class DaemonManager:
    """
    Daemon Manager using Command pattern
    Provides a unified interface for managing the screen time daemon
    """
    
    def __init__(self, config: Optional[Config] = None, data_service: Optional[DataService] = None):
        self.config = config or Config()
        self.data_service = data_service or DataService(self.config)
        self.daemon = None
        self.pid_file = Path(self.config.daemon.pid_file)
        self.logger = logging.getLogger(__name__)
        
        # Command registry
        self._commands = {
            'start': StartDaemonCommand,
            'stop': StopDaemonCommand,
            'restart': RestartDaemonCommand,
            'status': StatusDaemonCommand
        }
    
    def get_pid(self) -> Optional[int]:
        """Get the daemon PID if running"""
        if self.pid_file.exists():
            try:
                with open(self.pid_file, 'r') as f:
                    return int(f.read().strip())
            except (ValueError, FileNotFoundError):
                return None
        return None
    
    def is_running(self) -> bool:
        """Check if daemon is running"""
        pid = self.get_pid()
        if pid is None:
            return False
        
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            # Process doesn't exist, clean up PID file
            if self.pid_file.exists():
                self.pid_file.unlink()
            return False
    
    def _start_daemon(self, interval: Optional[int] = None) -> bool:
        """Start the daemon"""
        if self.is_running():
            print("❌ Daemon is already running!")
            return False
        
        # Set interval if provided
        if interval:
            self.config.daemon.interval_seconds = interval
        
        print(f"🚀 Starting Screen Time Daemon (interval: {self.config.daemon.interval_seconds}s)...")
        
        try:
            # Start daemon in background
            cmd = [sys.executable, '-m', 'screen_time.daemon.daemon', '--daemon']
            if interval:
                cmd.extend(['--interval', str(interval)])
            
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait a moment and check if it started
            import time
            time.sleep(2)
            
            if self.is_running():
                print("✅ Daemon started successfully!")
                print(f"📁 PID file: {self.pid_file}")
                print(f"📋 Log file: {self.config.daemon.log_file}")
                return True
            else:
                print("❌ Failed to start daemon!")
                return False
                
        except Exception as e:
            print(f"❌ Error starting daemon: {e}")
            return False
    
    def _stop_daemon(self) -> bool:
        """Stop the daemon"""
        if not self.is_running():
            print("❌ Daemon is not running!")
            return False
        
        pid = self.get_pid()
        print(f"🛑 Stopping daemon (PID: {pid})...")
        
        try:
            os.kill(pid, signal.SIGTERM)
            
            # Wait for graceful shutdown
            import time
            for i in range(10):  # Wait up to 10 seconds
                if not self.is_running():
                    print("✅ Daemon stopped successfully!")
                    return True
                time.sleep(1)
            
            # Force kill if still running
            print("⚠️  Force killing daemon...")
            os.kill(pid, signal.SIGKILL)
            time.sleep(1)
            
            if not self.is_running():
                print("✅ Daemon force stopped!")
                return True
            else:
                print("❌ Failed to stop daemon!")
                return False
                
        except OSError as e:
            print(f"❌ Error stopping daemon: {e}")
            return False
    
    def _restart_daemon(self, interval: Optional[int] = None) -> bool:
        """Restart the daemon"""
        print("🔄 Restarting daemon...")
        self._stop_daemon()
        import time
        time.sleep(2)
        return self._start_daemon(interval)
    
    def _show_status(self):
        """Show daemon status"""
        if self.is_running():
            pid = self.get_pid()
            print(f"✅ Daemon is running (PID: {pid})")
            print(f"📁 PID file: {self.pid_file}")
            print(f"📋 Log file: {self.config.daemon.log_file}")
            
            # Show recent log entries
            log_file = Path(self.config.daemon.log_file)
            if log_file.exists():
                print("\n📄 Recent log entries:")
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        for line in lines[-5:]:  # Last 5 lines
                            print(f"   {line.strip()}")
                except Exception as e:
                    print(f"   Error reading log: {e}")
        else:
            print("❌ Daemon is not running")
    
    def execute_command(self, command_name: str, *args, **kwargs) -> bool:
        """Execute a command by name"""
        if command_name not in self._commands:
            print(f"❌ Unknown command: {command_name}")
            return False
        
        command_class = self._commands[command_name]
        command = command_class(self, *args, **kwargs)
        return command.execute()
    
    def register_command(self, name: str, command_class: type):
        """Register a new command"""
        self._commands[name] = command_class
        self.logger.info(f"Registered command: {name}")
    
    def get_available_commands(self) -> List[str]:
        """Get list of available commands"""
        return list(self._commands.keys())
