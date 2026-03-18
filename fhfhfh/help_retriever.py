"""
Help Information Retrieval module for fhfhfh CLI tool.

This module provides functionality to retrieve help information from CLI commands
by executing them with the --help flag.
"""

import subprocess
import shutil
import shlex
from typing import Optional


def get_command_help(command: str) -> str:
    """
    Executes a command with --help flag and captures the stdout.

    Args:
        command: The command to execute (e.g., 'git', 'python', 'npm')

    Returns:
        str: The help output from the command, or empty string/error message on failure

    Notes:
        - Uses subprocess with a 5-second timeout
        - Handles commands without --help support gracefully
        - Handles non-existent commands
        - Returns empty string for timeout scenarios
        - Returns appropriate error messages for other failures
    """
    if not command or not command.strip():
        return "Error: Command cannot be empty"

    # Strip whitespace from command
    command = command.strip()

    # Extract base command (first word) for existence check and subprocess call
    # Handle both quoted and unquoted commands
    try:
        # Use shlex to properly split the command
        parts = shlex.split(command)
        if not parts:
            return "Error: Command cannot be empty"
        base_command = parts[0]
    except ValueError:
        # If shlex parsing fails, fall back to simple string split
        base_command = command.split()[0]

    # Check if base command exists in PATH
    command_path = shutil.which(base_command)
    if not command_path:
        return f"Error: Command '{base_command}' not found"

    try:
        # Execute command with --help flag using the full path
        result = subprocess.run(
            [command_path, "--help"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,  # Don't raise exception on non-zero return code
            errors='ignore'  # Ignore encoding errors for better robustness
        )

        # Return stdout if we got output, even if return code is non-zero
        # Some commands return non-zero codes but still print help
        if result.stdout:
            return result.stdout.strip()
        elif result.stderr:
            # If there's stderr output, return it (it might contain error messages like "Unknown option --help")
            return result.stderr.strip()
        else:
            # Command doesn't support --help or no output
            return f"Command '{base_command}' does not support --help flag"

    except subprocess.TimeoutExpired:
        return ""  # Return empty string for timeout as specified
    except FileNotFoundError:
        return f"Error: Command '{base_command}' not found"
    except UnicodeDecodeError:
        return f"Error: Command '{base_command}' produces output with unsupported encoding"
    except Exception as e:
        return f"Error: Failed to execute command '{base_command}': {str(e)}"