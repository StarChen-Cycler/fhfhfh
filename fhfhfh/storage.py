"""
Storage System module for fhfhfh CLI tool.

This module handles persistent storage of commands in a JSON file located at ~/.fhfhfh/fhfhfh.json
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# Custom type for Command
Command = Dict[str, Any]


def get_storage_path() -> Path:
    """
    Returns the path to the storage file.

    Returns:
        Path: The full path to ~/.fhfhfh/fhfhfh.json
    """
    home_dir = Path.home()
    storage_dir = home_dir / '.fhfhfh'
    return storage_dir / 'fhfhfh.json'


def load_commands() -> List[Command]:
    """
    Reads and parses the JSON file, returns list of command dictionaries.

    Returns:
        List[Command]: List of command dictionaries from the storage file.
                      Returns empty list if file doesn't exist or is invalid.

    Command structure:
        {
            "command": str,      # The command text
            "timestamp": str,    # ISO format timestamp
            "help": str,         # Help text for the command
            "type": str,         # Type/classification of the command
            "frequency": int     # Usage frequency counter (default: 0)
        }
    """
    storage_path = get_storage_path()

    # Handle missing file gracefully
    if not storage_path.exists():
        return []

    try:
        with open(storage_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Ensure data is a list
        if not isinstance(data, list):
            return []

        # Validate command structure
        valid_commands = []
        for cmd in data:
            if isinstance(cmd, dict) and all(key in cmd for key in ['command', 'timestamp', 'help', 'type']):
                # Ensure frequency field exists for backward compatibility
                if 'frequency' not in cmd:
                    cmd['frequency'] = 0
                valid_commands.append(cmd)

        return valid_commands

    except (json.JSONDecodeError, IOError, OSError):
        # Handle malformed JSON or other read errors
        return []


def save_commands(commands: List[Command]) -> None:
    """
    Writes commands list to JSON file.

    Args:
        commands: List of Command dictionaries to save

    Raises:
        IOError, OSError: If there's an error writing to the file
    """
    storage_path = get_storage_path()

    # Ensure storage directory exists
    ensure_storage_exists()

    try:
        with open(storage_path, 'w', encoding='utf-8') as f:
            json.dump(commands, f, indent=2, ensure_ascii=False)
    except (IOError, OSError) as e:
        raise IOError(f"Unable to save commands to storage: {e}")


def ensure_storage_exists() -> None:
    """
    Creates the .fhfhfh directory and initializes empty storage if it doesn't exist.
    """
    storage_path = get_storage_path()
    storage_dir = storage_path.parent

    # Create directory if it doesn't exist
    try:
        storage_dir.mkdir(exist_ok=True)
    except (OSError, IOError) as e:
        raise IOError(f"Unable to create storage directory {storage_dir}: {e}")

    # Initialize empty storage file if it doesn't exist
    if not storage_path.exists():
        try:
            # Write directly to avoid recursion
            with open(storage_path, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=2, ensure_ascii=False)
        except (IOError, OSError) as e:
            raise IOError(f"Unable to initialize storage file {storage_path}: {e}")


def add_command(command_text: str, help_text: str = "", command_type: str = "general") -> Command:
    """
    Creates a new command dictionary with the current timestamp.

    This is a helper function to ensure consistent command structure.

    Args:
        command_text: The actual command text
        help_text: Help text/description for the command
        command_type: Type classification of the command

    Returns:
        Command: A properly formatted command dictionary
    """
    return {
        "command": command_text,
        "timestamp": datetime.now().isoformat(),
        "help": help_text,
        "type": command_type,
        "frequency": 0
    }


def increment_command_frequency(commands: List[Command], command_text: str) -> List[Command]:
    """
    Increment the frequency counter for a specific command.

    Args:
        commands: List of command dictionaries
        command_text: The command text to find and increment

    Returns:
        List[Command]: Updated list of commands with incremented frequency
    """
    for cmd in commands:
        if cmd.get("command") == command_text:
            cmd["frequency"] = cmd.get("frequency", 0) + 1
            break
    return commands