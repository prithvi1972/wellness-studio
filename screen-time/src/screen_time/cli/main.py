"""
Main CLI entry point
"""

import argparse
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from screen_time.cli.daemon_cli import DaemonCLI
from screen_time.cli.web_cli import WebCLI
from screen_time.core.config import Config


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Screen Time Tracker',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  screen-time daemon start --interval 300    # Start daemon with 5-minute intervals
  screen-time daemon stop                    # Stop daemon
  screen-time daemon status                  # Check daemon status
  screen-time web start --port 8000          # Start web server on port 8000
  screen-time web start --host 0.0.0.0       # Start web server on all interfaces
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Daemon commands
    daemon_parser = subparsers.add_parser('daemon', help='Daemon management')
    daemon_subparsers = daemon_parser.add_subparsers(dest='daemon_command', help='Daemon commands')
    
    # Daemon start
    daemon_start_parser = daemon_subparsers.add_parser('start', help='Start daemon')
    daemon_start_parser.add_argument('--interval', '-i', type=int, 
                                    help='Logging interval in seconds')
    daemon_start_parser.add_argument('--daemon', '-d', action='store_true',
                                    help='Run as daemon (background)')
    daemon_start_parser.add_argument('--install', action='store_true',
                                    help='Install as system service')
    
    # Daemon stop
    daemon_subparsers.add_parser('stop', help='Stop daemon')
    
    # Daemon restart
    daemon_restart_parser = daemon_subparsers.add_parser('restart', help='Restart daemon')
    daemon_restart_parser.add_argument('--interval', '-i', type=int,
                                      help='Logging interval in seconds')
    
    # Daemon status
    daemon_subparsers.add_parser('status', help='Show daemon status')
    
    # Daemon install
    daemon_subparsers.add_parser('install', help='Install as system service')
    
    # Daemon uninstall
    daemon_subparsers.add_parser('uninstall', help='Uninstall system service')
    
    # Web commands
    web_parser = subparsers.add_parser('web', help='Web server management')
    web_subparsers = web_parser.add_subparsers(dest='web_command', help='Web commands')
    
    # Web start
    web_start_parser = web_subparsers.add_parser('start', help='Start web server')
    web_start_parser.add_argument('--host', default='127.0.0.1',
                                 help='Host to bind to (default: 127.0.0.1)')
    web_start_parser.add_argument('--port', type=int, default=8000,
                                 help='Port to bind to (default: 8000)')
    web_start_parser.add_argument('--debug', action='store_true',
                                 help='Enable debug mode')
    
    # Web stop
    web_subparsers.add_parser('stop', help='Stop web server')
    
    # Web status
    web_subparsers.add_parser('status', help='Show web server status')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Load configuration
    config = Config()
    
    if args.command == 'daemon':
        daemon_cli = DaemonCLI(config)
        daemon_cli.execute(args.daemon_command, args)
    elif args.command == 'web':
        web_cli = WebCLI(config)
        web_cli.execute(args.web_command, args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
