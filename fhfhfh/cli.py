"""CLI entry point for fhfhfh command management tool.

This module provides the command-line interface for the tool, handling
argument parsing and dispatching to appropriate functionality.
"""

import argparse
import os
import sys
from typing import List, Optional

from . import storage, interactive_ui, help_retriever, type_detector
from .storage import add_command


def add_command_cli(command_parts: list) -> None:
    """Add a new command to storage with automatic help retrieval and type detection.

    Args:
        command_parts: List of command parts to join
    """
    try:
        # Join command parts and normalize (strip and collapse multiple spaces)
        import re
        command_text = ' '.join(command_parts)
        normalized_command = re.sub(r'\s+', ' ', command_text.strip())

        # Convert file paths to absolute paths if they exist as files
        parts = normalized_command.split()
        if len(parts) >= 2 and os.path.isfile(parts[1]):
            # If second part is a file (e.g., python script.py), use absolute path
            parts[1] = os.path.abspath(parts[1])
            normalized_command = ' '.join(parts)

        # Load existing commands first to check for duplicates
        commands = storage.load_commands()

        # Check if the command already exists (compare normalized versions)
        for existing_cmd in commands:
            existing_normalized = re.sub(r'\s+', ' ', existing_cmd['command'].strip())
            if existing_normalized == normalized_command:
                print(f"\n⚠ Command already exists in storage:")
                print(f"  Command: {existing_cmd['command']}")
                print(f"  Type: {existing_cmd['type']}")
                print(f"  Added: {existing_cmd['timestamp']}")
                print("\nTo update this command, remove it first using: fhfhfh --remove")
                return

        # Get help information for the command
        print(f"Retrieving help information for: {normalized_command}")
        help_text = help_retriever.get_command_help(normalized_command)

        if not help_text:
            print(f"Warning: Could not retrieve help for '{normalized_command}'")
            response = input("Continue adding command without help info? (y/n): ")
            if response.lower() != 'y':
                print("Command addition cancelled.")
                return

        # Detect command type
        command_type = type_detector.extract_command_type_advanced(normalized_command)
        print(f"Detected command type: {command_type}")

        # Add command to storage (use the normalized version)
        command = storage.add_command(normalized_command, help_text, command_type)
        commands.append(command)
        storage.save_commands(commands)
        print("✓ Command saved to storage file immediately")

        # Get storage location for display
        storage_path = storage.get_storage_path()

        # Display success message
        print("\n✓ Command added successfully!")
        print(f"  Command: {command_text}")
        print(f"  Type: {command_type}")
        if help_text:
            preview = help_text[:100] + "..." if len(help_text) > 100 else help_text
            print(f"  Help preview: {preview}")
        else:
            print("  Help preview: (not available)")
        print(f"  Location: {storage_path}")

    except KeyboardInterrupt:
        print("\n\nCommand addition cancelled.")
        return
    except Exception as e:
        print(f"Error adding command: {e}", file=sys.stderr)
        sys.exit(1)


def remove_command_cli() -> None:
    """Remove a command from storage through interactive selection."""
    try:
        # Load commands from storage
        commands = storage.load_commands()

        if not commands:
            print("No commands to remove. Storage is empty.")
            return

        print("Select a command to remove:")
        selected_command_text = interactive_ui.display_commands(
            commands, mode='remove'
        )

        if selected_command_text is None or selected_command_text == "[Cancel]":
            print("\nRemoval cancelled.")
            return

        # Find the command dictionary to remove
        command_to_remove = None
        for cmd in commands:
            if cmd['command'] == selected_command_text:
                command_to_remove = cmd
                break

        if command_to_remove is None:
            print("\nError: Command not found in storage.")
            return

        # Confirm removal
        print(f"\nAre you sure you want to delete '{command_to_remove['command']}'?")
        response = input("Enter 'y' to confirm, any other key to cancel: ")

        if response.lower() != 'y':
            print("\nRemoval cancelled.")
            return

        # Remove the command
        commands.remove(command_to_remove)
        storage.save_commands(commands)

        print("\n✓ Command removed successfully!")
        print(f"  Removed: {command_to_remove['command']}")

    except KeyboardInterrupt:
        print("\n\nRemoval cancelled.")
        return
    except Exception as e:
        print(f"Error removing command: {e}", file=sys.stderr)
        sys.exit(1)


def show_and_execute_commands() -> None:
    """Display stored commands and execute the selected one."""
    try:
        # Load commands from storage
        commands = storage.load_commands()

        if not commands:
            print("No commands in storage. Add commands using: fhfhfh --addcli [command]")
            return

        print("Select a command to execute:")
        selected_command = interactive_ui.display_commands(
            commands, mode='execute'
        )

        # Safety check: return None or "[Cancel]" means user cancelled
        if selected_command is None or selected_command == "[Cancel]":
            print("\nNo command selected.")
            return

        # Get the command to execute
        command_to_execute = selected_command
        print(f"\nExecuting command: {command_to_execute}")
        print("-" * 50)

        # Increment frequency counter BEFORE executing the command
        # This ensures the counter updates even for long-running/persistent commands
        commands = storage.increment_command_frequency(commands, command_to_execute)
        storage.save_commands(commands)

        # Execute the command
        import subprocess
        try:
            subprocess.run(command_to_execute, shell=True, check=False)
        except Exception as e:
            print(f"Error executing command: {e}", file=sys.stderr)

    except KeyboardInterrupt:
        print("\n\nOperation cancelled.")
        return
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point for the fhfhfh CLI tool."""
    parser = argparse.ArgumentParser(
        prog='fhfhfh',
        description='A CLI tool for managing and quickly accessing frequently used commands',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Basic Usage:
  fh or fhfhfh                    # Show stored commands and execute selection
  fh --addcli COMMAND [...]       # Add a new command to storage
  fh --remove                     # Remove a command from storage
  fh --list                       # List all stored commands

Examples:
  # Simple commands
  fh --addcli claude --help
  fh --addcli git status
  fh --addcli npm install

  # Commands with options
  fh --addcli python --version
  fh --addcli docker ps -a

  # Commands with quoted arguments (PowerShell)
  fh --addcli 'python -c "print(\"hello\")"'

  # Commands with scripts (automatically converted to absolute paths)
  fh --addcli python gpu_info.py

  # Commands with environment variables
  fh --addcli 'echo %PATH%'  # CMD
  fh --addcli 'echo $env:PATH'  # PowerShell

  # Complex multi-part commands
  fh --addcli python gpu_info.py --save-results

Command Features:
  * Commands are sorted by usage frequency (most used first)
  * Commands with same frequency are sorted alphabetically
  * Frequency counter updates immediately before execution
  * File paths are automatically converted to absolute paths
  * Help text is automatically retrieved for commands
  * Commands are color-coded by type (git, python, npm, etc.)

PowerShell Quoting Guide:
  * Use single quotes 'cmd' to prevent shell interpretation
  * Escape inner double quotes with backslashes: \"
  * For complex commands, save to a script file first
  * See QUOTING_GUIDE.md for detailed examples
        """
    )

    # Add mutually exclusive arguments
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--addcli',
        metavar='COMMAND',
        type=str,
        nargs='+',  # Accept multiple arguments and join them
        help='Add a new command to storage (e.g., "claude --help")'
    )
    group.add_argument(
        '--remove',
        action='store_true',
        help='Remove a command from storage'
    )
    group.add_argument(
        '--list',
        action='store_true',
        help='List all stored commands without interactive UI'
    )

    # Parse arguments
    args = parser.parse_args()

    try:
        # Dispatch to appropriate function based on arguments
        if args.addcli:
            # args.addcli is now a list, pass it directly
            add_command_cli(args.addcli)
        elif args.remove:
            remove_command_cli()
        elif args.list:
            # List commands without interactive UI
            commands = storage.load_commands()
            if not commands:
                print("No commands in storage.")
                return
            print("\nStored commands:")
            print("-" * 80)
            for idx, cmd in enumerate(commands, 1):
                print(f"{idx}. {cmd['command']}")
                print(f"   Type: {cmd['type']}")
                if cmd['help']:
                    preview = cmd['help'][:80] + "..." if len(cmd['help']) > 80 else cmd['help']
                    print(f"   Help: {preview}")
                print()
        else:
            # Default behavior: show and execute commands
            show_and_execute_commands()

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
