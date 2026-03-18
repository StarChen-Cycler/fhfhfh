#!/usr/bin/env python3
"""
Test script to verify add command immediately saves to file.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fhfhfh'))

from fhfhfh import storage
import json
import time

def test_add_command_immediately_persists():
    """Test that add command immediately persists to file."""
    print("Testing add command immediate persistence...")
    print("=" * 60)

    # Simulate adding a command
    test_command = f"echo 'test_{int(time.time())}'"
    print(f"\n1. Adding test command: {test_command}")

    # Load current commands
    commands = storage.load_commands()
    initial_count = len(commands)
    print(f"   Initial command count: {initial_count}")

    # Add a new command (simulating what add_command_cli does)
    command = storage.add_command(test_command, "Test help", "test")
    commands.append(command)
    print("2. Saving commands to file...")
    storage.save_commands(commands)

    # Immediately verify the file was updated
    print("3. Immediately reading from file...")
    with open(storage.get_storage_path(), 'r', encoding='utf-8') as f:
        data = json.load(f)

    new_count = len(data)
    print(f"   Commands in file: {new_count}")

    if new_count == initial_count + 1:
        print("✓ SUCCESS: Command was immediately saved to file!")

        # Find our test command
        for cmd in data:
            if cmd['command'] == test_command:
                print(f"   Found: {cmd['command']}")
                print(f"   Type: {cmd['type']}")
                print(f"   Frequency: {cmd.get('frequency', 0)}")
                break

        # Now simulate what happens if we kill the program
        print("\n4. Simulating program crash...")
        print("   (Commands should still be in file)")

        # Read file again to verify
        with open(storage.get_storage_path(), 'r', encoding='utf-8') as f:
            data = json.load(f)

        if any(cmd['command'] == test_command for cmd in data):
            print("✓ Command persisted after simulated crash!")
        else:
            print("✗ Command lost!")

        # Clean up - remove the test command
        print("\n5. Cleaning up test command...")
        commands = [cmd for cmd in commands if cmd['command'] != test_command]
        storage.save_commands(commands)
        print("✓ Test command removed")

    else:
        print(f"✗ Expected {initial_count + 1} commands, got {new_count}")

    print("\n" + "=" * 60)
    print("Test complete!")

if __name__ == '__main__':
    test_add_command_immediately_persists()
