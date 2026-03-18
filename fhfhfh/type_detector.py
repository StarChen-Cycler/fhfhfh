"""
Type Detection and Categorization module for fhfhfh CLI tool.

This module provides functionality to extract command types from CLI commands
and assign appropriate colors for visual differentiation.
"""

from typing import Dict

# Color mapping for different command types (extensive list)
TYPE_COLOR_MAP: Dict[str, str] = {
    # AI/Assistant tools
    'claude': 'cyan',
    'memo': 'magenta',
    'memo-dec': 'magenta',

    # Version control
    'git': 'green',
    'svn': 'green',

    # Package managers
    'npm': 'red',
    'yarn': 'red',
    'pnpm': 'red',
    'pip': 'blue',
    'conda': 'blue',
    'poetry': 'blue',

    # Languages/Interpreters
    'python': 'yellow',
    'node': 'yellow',
    'php': 'yellow',
    'ruby': 'yellow',
    'perl': 'yellow',

    # Container/Cloud
    'docker': 'blue',
    'kubectl': 'blue',
    'aws': 'yellow',
    'az': 'blue',
    'gcloud': 'blue',

    # Build tools
    'make': 'white',
    'cmake': 'white',
    'gradle': 'white',
    'maven': 'white',

    # Shell commands
    'ls': 'white',
    'cd': 'white',
    'mkdir': 'white',
    'rm': 'white',
    'cp': 'white',
    'mv': 'white',
    'cat': 'white',
    'grep': 'white',
    'find': 'white',
    'chmod': 'white',
    'chown': 'white',

    # Default
    'default': 'white'
}


def extract_command_type(command: str) -> str:
    """
    Extract the command type from a CLI command string.

    The command type is the base command before any spaces or flags.
    For example, from "claude --help", it extracts "claude".

    Args:
        command (str): The full command string

    Returns:
        str: The extracted command type (base command)

    Examples:
        >>> extract_command_type("claude --help")
        'claude'
        >>> extract_command_type("git status")
        'git'
        >>> extract_command_type("npm install -g package")
        'npm'
        >>> extract_command_type("python script.py")
        'python'
        >>> extract_command_type("")
        'default'
        >>> extract_command_type("   ")
        'default'
    """
    if not command or not command.strip():
        return 'default'

    # Strip leading/trailing whitespace and split by whitespace
    parts = command.strip().split()

    # Return the first part (base command) or 'default' if empty
    return parts[0] if parts else 'default'


def get_color_for_type(command_type: str) -> str:
    """
    Get the color code for a given command type.

    Args:
        command_type (str): The command type to get color for

    Returns:
        str: The color code for the command type, or 'white' if unknown

    Examples:
        >>> get_color_for_type('claude')
        'cyan'
        >>> get_color_for_type('git')
        'green'
        >>> get_color_for_type('unknown')
        'white'
        >>> get_color_for_type('')
        'white'
    """
    return TYPE_COLOR_MAP.get(command_type, TYPE_COLOR_MAP['default'])


# Additional helper function for more sophisticated command parsing
def extract_command_type_advanced(command: str) -> str:
    """
    Advanced version of extract_command_type that handles more complex scenarios.

    This function can handle:
    - Commands with full paths (e.g., "/usr/bin/git")
    - Commands with extensions (e.g., "python3", "node.exe")
    - Docker-style commands (e.g., "docker run", "docker-compose up")
    - Shell built-ins and common aliases

    Args:
        command (str): The full command string

    Returns:
        str: The extracted command type
    """
    if not command or not command.strip():
        return 'default'

    # Strip leading/trailing whitespace
    command = command.strip()

    # Handle empty command
    if not command:
        return 'default'

    # Try to find the actual executable/command name in the string
    import re

    # Look for Windows path patterns - find the last component before spaces
    if '\\' in command or '.exe' in command.lower():
        # Look for .exe file or the last component after backslashes
        exe_match = re.search(r'\\([^\\]+\.exe)', command, re.IGNORECASE)
        if exe_match:
            base_command = exe_match.group(1).split('.')[0]
        else:
            # Look for last component of any Windows path
            path_match = re.search(r'\\([^\\]+)$', command.split()[0])
            if path_match:
                base_command = path_match.group(1)
            else:
                parts = command.split()
                base_command = parts[0] if parts else 'default'
    elif '/' in command:
        # Look for Unix-style paths like "/usr/bin/command"
        path_match = re.search(r'/([^/]+)$', command.split()[0])
        if path_match:
            base_command = path_match.group(1)
        else:
            parts = command.split()
            base_command = parts[0] if parts else 'default'
    else:
        # Standard case: first word of the command
        parts = command.split()
        base_command = parts[0] if parts else 'default'

    # Handle file extensions (e.g., python.exe, node.cmd)
    if '.' in base_command:
        base_command = base_command.split('.')[0]

    # Handle numbered versions (e.g., python3, python2.7)
    # Keep the base name without version numbers
    base_command = re.sub(r'\d+(\.\d+)*$', '', base_command)

    # Handle docker-compose and similar multi-word commands
    if '-' in base_command:
        # For docker-compose, return 'docker' as the base type
        if base_command.startswith('docker'):
            return 'docker'
        # For other hyphenated commands, take the first part
        base_command = base_command.split('-')[0]

    # Handle edge cases like commands starting with numbers or special characters
    if base_command and not base_command[0].isalnum():
        return 'default'

    # Return the cleaned command or 'default' if empty or invalid
    return base_command if base_command and base_command[0].isalpha() else 'default'