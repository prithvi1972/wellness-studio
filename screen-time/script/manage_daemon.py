#!/usr/bin/env python3
"""
Screen Time Daemon Management Script
Provides easy commands to start, stop, restart, and check status of the daemon.
"""

import os
import sys
import subprocess
import argparse
import signal
from pathlib import Path

class DaemonManager:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.project_dir = self.script_dir.parent
        self.pid_file = self.project_dir / "logs" / "daemon.pid"
        self.plist_file = self.project_dir / "com.prithvi.screentime.plist"
        self.daemon_script = self.script_dir / "daemon.py"
        
    def get_pid(self):
        """Get the daemon PID if running."""
        if self.pid_file.exists():
            try:
                with open(self.pid_file, 'r') as f:
                    return int(f.read().strip())
            except (ValueError, FileNotFoundError):
                return None
        return None
    
    def is_running(self):
        """Check if daemon is running."""
        pid = self.get_pid()
        if pid is None:
            return False
        
        try:
            # Check if process exists
            os.kill(pid, 0)
            return True
        except OSError:
            # Process doesn't exist, clean up PID file
            if self.pid_file.exists():
                self.pid_file.unlink()
            return False
    
    def start(self, interval=None, install_service=False):
        """Start the daemon."""
        if self.is_running():
            print("❌ Daemon is already running!")
            return False
        
        # Get interval from environment variable if not provided
        if interval is None:
            interval = int(os.environ.get('SCREEN_TIME_INTERVAL', '300'))  # 5 minutes default
        
        print(f"🚀 Starting Screen Time Daemon (interval: {interval}s)...")
        
        try:
            # Start daemon
            cmd = [sys.executable, str(self.daemon_script), "--interval", str(interval), "--daemon"]
            subprocess.run(cmd, check=True)
            
            # Wait a moment and check if it started
            import time
            time.sleep(2)
            
            if self.is_running():
                print("✅ Daemon started successfully!")
                print(f"📁 PID file: {self.pid_file}")
                print(f"📋 Log file: {self.project_dir / 'logs' / 'daemon.log'}")
                
                if install_service:
                    self.install_service()
                
                return True
            else:
                print("❌ Failed to start daemon!")
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"❌ Error starting daemon: {e}")
            return False
    
    def stop(self):
        """Stop the daemon."""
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
    
    def restart(self, interval=None):
        """Restart the daemon."""
        print("🔄 Restarting daemon...")
        self.stop()
        import time
        time.sleep(2)
        return self.start(interval)
    
    def status(self):
        """Show daemon status."""
        if self.is_running():
            pid = self.get_pid()
            print(f"✅ Daemon is running (PID: {pid})")
            print(f"📁 PID file: {self.pid_file}")
            print(f"📋 Log file: {self.project_dir / 'logs' / 'daemon.log'}")
            
            # Show recent log entries
            log_file = self.project_dir / "logs" / "daemon.log"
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
    
    def install_service(self):
        """Install as macOS launchd service."""
        print("📦 Installing as macOS service...")
        
        try:
            # Copy plist to LaunchAgents directory
            launch_agents_dir = Path.home() / "Library" / "LaunchAgents"
            launch_agents_dir.mkdir(exist_ok=True)
            
            target_plist = launch_agents_dir / "com.prithvi.screentime.plist"
            
            # Read and update plist with current paths
            plist_content = self.plist_file.read_text()
            plist_content = plist_content.replace(
                "/Users/prithvi.anand/wellness-studio/screen-time",
                str(self.project_dir)
            )
            
            target_plist.write_text(plist_content)
            
            # Load the service
            subprocess.run(["launchctl", "load", str(target_plist)], check=True)
            
            print("✅ Service installed successfully!")
            print(f"📁 Service file: {target_plist}")
            print("🔄 Service will start automatically on system boot")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing service: {e}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def uninstall_service(self):
        """Uninstall macOS service."""
        print("🗑️  Uninstalling service...")
        
        try:
            launch_agents_dir = Path.home() / "Library" / "LaunchAgents"
            target_plist = launch_agents_dir / "com.prithvi.screentime.plist"
            
            if target_plist.exists():
                # Unload the service
                subprocess.run(["launchctl", "unload", str(target_plist)], check=True)
                target_plist.unlink()
                print("✅ Service uninstalled successfully!")
            else:
                print("❌ Service not found!")
                
        except subprocess.CalledProcessError as e:
            print(f"❌ Error uninstalling service: {e}")
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(description='Screen Time Daemon Manager')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Get default interval from environment variable
    default_interval = int(os.environ.get('SCREEN_TIME_INTERVAL', '300'))  # 5 minutes default
    
    # Start command
    start_parser = subparsers.add_parser('start', help='Start the daemon')
    start_parser.add_argument('--interval', '-i', type=int, default=default_interval,
                             help=f'Logging interval in seconds (default: {default_interval} from SCREEN_TIME_INTERVAL env var)')
    start_parser.add_argument('--install', action='store_true',
                             help='Also install as system service')
    
    # Stop command
    subparsers.add_parser('stop', help='Stop the daemon')
    
    # Restart command
    restart_parser = subparsers.add_parser('restart', help='Restart the daemon')
    restart_parser.add_argument('--interval', '-i', type=int, default=default_interval,
                               help=f'Logging interval in seconds (default: {default_interval} from SCREEN_TIME_INTERVAL env var)')
    
    # Status command
    subparsers.add_parser('status', help='Show daemon status')
    
    # Install service command
    subparsers.add_parser('install', help='Install as system service')
    
    # Uninstall service command
    subparsers.add_parser('uninstall', help='Uninstall system service')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = DaemonManager()
    
    if args.command == 'start':
        manager.start(args.interval, args.install)
    elif args.command == 'stop':
        manager.stop()
    elif args.command == 'restart':
        manager.restart(args.interval)
    elif args.command == 'status':
        manager.status()
    elif args.command == 'install':
        manager.install_service()
    elif args.command == 'uninstall':
        manager.uninstall_service()

if __name__ == "__main__":
    main()
