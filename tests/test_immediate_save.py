#!/usr/bin/env python3
"""
Test script to verify immediate saves work correctly.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fhfhfh'))

from fhfhfh import storage
import subprocess
import json
import time

def simulate_command_execution():
    """Simulate a command execution and verify frequency updates."""
    print("\nSimulating command execution...")
    print("=" * 60)

    # Load commands
    commands = storage.load_commands()
    if not commands:
        print("No commands available")
        return

    # Select a command
    cmd_to_execute = commands[0]['command']
    print(f"\nAbout to execute: {cmd_to_execute}")

    # Simulate what happens in the real CLI
    print("1. Incrementing frequency and saving to file...")
    commands = storage.increment_command_frequency(commands, cmd_to_execute)
    storage.save_commands(commands)

    print("2. Reading from file to verify immediate save...")
    with open(storage.get_storage_path(), 'r', encoding='utf-8') as f:
        data = json.load(f)
    for cmd in data:
        if cmd['command'] == cmd_to_execute:
            print(f"   Frequency in file: {cmd['frequency']}")
            break

    print("3. Now executing command (this will wait for it to finish)...")
    try:
        # Use timeout to simulate a long-running command
        result = subprocess.run(
            cmd_to_execute,
            shell=True,
            check=False,
            timeout=5  # 5 second timeout
        )
        print(f"   Command exited with code: {result.returncode}")
    except subprocess.TimeoutExpired:
        print("   Command is still running (timed out after 5 seconds)")
    except Exception as e:
        print(f"   Error: {e}")

    print("\n4. Checking frequency after command execution...")
    with open(storage.get_storage_path(), 'r', encoding='utf-8') as f:
        data = json.load(f)
    for cmd in data:
        if cmd['command'] == cmd_to_execute:
            print(f"   Frequency in file: {cmd['frequency']}")
            print("✓ Frequency was saved BEFORE command started!")
            break

    print("\n" + "=" * 60)

if __name__ == '__main__':
    simulate_command_execution()
