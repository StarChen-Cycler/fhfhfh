#!/usr/bin/env python3
"""
Demo script to test frequency counter functionality.
This script demonstrates that frequency updates immediately.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fhfhfh'))

from fhfhfh import storage
import json
import time

def test_frequency_update():
    """Test that frequency updates are immediate."""
    print("Testing frequency update functionality...")
    print("=" * 60)

    # Load current commands
    commands = storage.load_commands()
    print(f"\nLoaded {len(commands)} commands")

    if not commands:
        print("No commands found. Please add some commands first.")
        return

    # Show current frequencies
    print("\nCurrent frequencies:")
    for cmd in commands[:3]:  # Show first 3
        print(f"  {cmd['command']}: {cmd.get('frequency', 0)}")

    # Select first command
    test_cmd = commands[0]['command']
    old_freq = commands[0].get('frequency', 0)
    print(f"\nSelected command: {test_cmd}")
    print(f"Old frequency: {old_freq}")

    # Increment frequency
    print("\nIncrementing frequency...")
    commands = storage.increment_command_frequency(commands, test_cmd)
    storage.save_commands(commands)

    # Immediately read back from file to verify
    print("\nImmediately reading back from file...")
    storage_path = storage.get_storage_path()
    with open(storage_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Find the command we just updated
    for cmd in data:
        if cmd['command'] == test_cmd:
            new_freq = cmd.get('frequency', 0)
            print(f"New frequency from file: {new_freq}")
            if new_freq == old_freq + 1:
                print("✓ SUCCESS: Frequency updated immediately in file!")
            else:
                print("✗ FAILURE: Frequency not updated correctly")
            break

    print("\n" + "=" * 60)
    print("Test complete!")

if __name__ == '__main__':
    test_frequency_update()
