#!/usr/bin/env python3
# =============================================================================
# MathShip Server Launcher Utility
# =============================================================================
# Project:    MathShip - E-paper optimized space shooter math game
# Version:    v0.4+
# Author:     Jesse Hein <jessejhein@users.noreply.github.com>
# Date:       2025-03-23
# 
# Description:
#   Manages starting, stopping, and restarting the MathShip Flet web server.
#   Reads configuration from server_config.json for network settings, ports,
#   and runtime parameters. Provides automatic PID tracking and port conflict
#   resolution.
#
# Usage:
#   python3 server_launcher.py start    # Start the server
#   python3 server_launcher.py stop     # Stop the server  
#   python3 server_launcher.py restart  # Restart the server
#   python3 server_launcher.py status   # Check server status
#   python3 server_launcher.py info     # Show connection URLs
#
# Configuration:
#   Edit server_config.json to change port, network interfaces, or runtime
#   command without modifying this script.
# =============================================================================
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "server_config.json"


def load_config() -> dict:
    """Load server configuration from JSON."""
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)


def save_config(config: dict) -> None:
    """Save updated configuration to JSON."""
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def is_server_running(config: dict) -> tuple[bool, int | None]:
    """Check if server is running and return PID if found."""
    pid_file = Path(config.get("pid_file", "/tmp/mathship_server.pid"))
    
    if not pid_file.exists():
        return False, None
    
    try:
        with open(pid_file, "r") as f:
            pid = int(f.read().strip())
        
        # Check if process exists
        result = subprocess.run(
            ["ps", "-p", str(pid), "-o", "comm="],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0 and "python" in result.stdout.lower():
            return True, pid
        else:
            # Stale PID file
            pid_file.unlink()
            return False, None
    except (ValueError, FileNotFoundError):
        return False, None


def find_server_by_port(port: int) -> int | None:
    """Find server process by port number."""
    result = subprocess.run(
        ["ss", "-tlnp", f"sport = :{port}"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0 and f":{port}" in result.stdout:
        # Parse PID from ss output
        for line in result.stdout.split("\n"):
            if f":{port}" in line and "pid=" in line:
                # Extract PID from users:(("python3",pid=1234,fd=7))
                import re
                match = re.search(r"pid=(\d+)", line)
                if match:
                    return int(match.group(1))
    
    return None


def start_server(config: dict) -> bool:
    """Start the MathShip server."""
    running, pid = is_server_running(config)
    
    if running:
        print(f"Server already running (PID: {pid})")
        print(f"Connect at: {config['network']['urls']['lan']}")
        return True
    
    # Check if something else is using the port
    existing_pid = find_server_by_port(config["network"]["port"])
    if existing_pid:
        print(f"Port {config['network']['port']} in use by PID {existing_pid}, stopping it...")
        subprocess.run(["kill", str(existing_pid)], capture_output=True)
        time.sleep(1)
    
    print(f"Starting MathShip server...")
    print(f"Working directory: {config['runtime']['working_directory']}")
    
    # Build command
    cmd = f"cd {config['runtime']['working_directory']} && {config['runtime']['command']}"
    
    # Start in background
    process = subprocess.Popen(
        cmd,
        shell=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )
    
    # Wait briefly for startup
    time.sleep(2)
    
    # Find actual PID
    pid = find_server_by_port(config["network"]["port"])
    
    if pid:
        # Save PID
        pid_file = Path(config["pid_file"])
        with open(pid_file, "w") as f:
            f.write(str(pid))
        
        print(f"✓ Server started (PID: {pid})")
        print(f"✓ Port: {config['network']['port']}")
        print("\nConnection URLs:")
        for name, url in config["network"]["urls"].items():
            print(f"  • {name}: {url}")
        
        # Update config with actual PID
        config["actual_pid"] = pid
        save_config(config)
        
        return True
    else:
        print("✗ Server failed to start (port not listening)")
        return False


def stop_server(config: dict) -> bool:
    """Stop the MathShip server."""
    running, pid = is_server_running(config)
    
    if not running:
        # Try to find by port anyway
        pid = find_server_by_port(config["network"]["port"])
        if not pid:
            print("Server is not running")
            return True
    
    print(f"Stopping server (PID: {pid})...")
    
    try:
        subprocess.run(["kill", str(pid)], check=True)
        time.sleep(1)
        
        # Clean up PID file
        pid_file = Path(config["pid_file"])
        if pid_file.exists():
            pid_file.unlink()
        
        print("✓ Server stopped")
        return True
    except subprocess.CalledProcessError:
        print("✗ Failed to stop server")
        return False


def restart_server(config: dict) -> bool:
    """Restart the MathShip server."""
    print("Restarting server...")
    stop_server(config)
    time.sleep(1)
    return start_server(config)


def show_status(config: dict) -> None:
    """Show server status and connection info."""
    running, pid = is_server_running(config)
    
    print(f"MathShip Server Status")
    print("=" * 50)
    print(f"Running: {'✓ YES' if running else '✗ NO'}")
    
    if running:
        print(f"PID: {pid}")
        print(f"Port: {config['network']['port']}")
        print(f"Host: {config['network']['host']}")
        print("\nConnection URLs:")
        for name, url in config["network"]["urls"].items():
            print(f"  • {name}: {url}")
    
    print("\nConfiguration:")
    print(f"  Working dir: {config['runtime']['working_directory']}")
    print(f"  Command: {config['runtime']['command']}")


def show_info(config: dict) -> None:
    """Quick connection info display."""
    print("MathShip Connection Info")
    print("=" * 50)
    print(f"Project: {config['project']} {config['version']}")
    print(f"Port: {config['network']['port']}")
    print("\nConnect via:")
    for name, url in config["network"]["urls"].items():
        print(f"  {url}")
    print(f"\nTo start: python3 server_launcher.py start")


def main():
    """Main entry point."""
    if not CONFIG_FILE.exists():
        print(f"Error: Configuration file not found: {CONFIG_FILE}")
        sys.exit(1)
    
    config = load_config()
    
    if len(sys.argv) < 2:
        show_status(config)
        print("\nUsage:")
        print(f"  {sys.argv[0]} start|stop|restart|status|info")
        sys.exit(0)
    
    command = sys.argv[1].lower()
    
    if command == "start":
        success = start_server(config)
    elif command == "stop":
        success = stop_server(config)
    elif command == "restart":
        success = restart_server(config)
    elif command == "status":
        show_status(config)
        success = True
    elif command == "info":
        show_info(config)
        success = True
    else:
        print(f"Unknown command: {command}")
        print("Usage: start|stop|restart|status|info")
        sys.exit(1)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
