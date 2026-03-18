"""
Interactive UI module for fhfhfh CLI tool.

This module provides interactive command selection functionality using the questionary library.
"""

import os
import sys
from typing import List, Optional

import questionary
from questionary import Choice
from prompt_toolkit.styles import Style as PromptStyle
from colorama import init, Fore, Style

from .type_detector import get_color_for_type, TYPE_COLOR_MAP
from .storage import Command

# Initialize colorama for cross-platform color support
# Use strip=False to preserve ANSI codes on all platforms
if sys.platform.startswith('win'):
    # On Windows, convert ANSI codes to Windows API calls
    init(autoreset=True, strip=False, convert=True)
else:
    # On Unix-like systems, just enable colors
    init(autoreset=True, strip=False)


def clear_terminal() -> None:
    """
    Clear the terminal screen in a cross-platform manner.

    Uses the appropriate command for Windows, macOS, and Linux systems.
    """
    if sys.platform.startswith('win'):
        os.system('cls')
    else:
        os.system('clear')


def format_command_display(command: Command) -> str:
    """
    Format a command for display with appropriate color coding.

    Args:
        command: Command dictionary containing command text and metadata

    Returns:
        str: Formatted command string with color coding based on command type
        Returns empty string if command is None, not a dict, or has empty command text
    """
    if command is None or not isinstance(command, dict):
        return ""

    command_text = command.get("command", "")
    if not command_text:
        return ""

    command_type = command.get("type", "default")

    color_code = get_color_for_type(command_type)

    # Map color codes to colorama colors
    color_map = {
        'cyan': Fore.CYAN,
        'green': Fore.GREEN,
        'red': Fore.RED,
        'blue': Fore.BLUE,
        'yellow': Fore.YELLOW,
        'white': Fore.WHITE,
        'magenta': Fore.MAGENTA,
        'default': Fore.WHITE
    }

    color = color_map.get(color_code, Fore.WHITE)
    return f"{color}{command_text}{Style.RESET_ALL}"


def display_commands(commands: List[Command], mode: str = 'execute') -> Optional[str]:
    """
    Display interactive command list for user selection.

    This function presents a scrollable, keyboard-navigable list of commands
    with color coding based on command type. The user can select a command
    using arrow keys and Enter, or cancel using Escape/Ctrl+C.

    Args:
        commands: List of Command dictionaries to display
        mode: Selection mode ('execute' or 'remove'). Determines the selection prompt.

    Returns:
        Optional[str]: The selected command text, or None if user cancels

    Features:
        - Clears terminal before display
        - Color-coded commands based on type
        - Keyboard navigation with arrow keys
        - Visual highlight for selected item
        - Cancel option at the bottom
        - Handles empty command lists gracefully
        - Sorted by frequency (descending) then alphabetically (ascending)

    Examples:
        >>> commands = [
        ...     {"command": "git status", "type": "git"},
        ...     {"command": "npm install", "type": "npm"}
        ... ]
        >>> selected = display_commands(commands, 'execute')
        >>> print(f"Selected: {selected}")
    """
    clear_terminal()

    # Handle empty command list
    if not commands:
        questionary.print("No commands available to display.", style="fg:red")
        questionary.print("Press Enter to continue...", style="fg:yellow")
        try:
            questionary.text("", default="").ask()
        except KeyboardInterrupt:
            pass
        return None

    # Sort commands by frequency (descending) then alphabetically (ascending)
    sorted_commands = sorted(
        commands,
        key=lambda cmd: (-cmd.get('frequency', 0), cmd.get('command', '').lower())
    )

    # Prepare prompt text based on mode
    if mode == 'remove':
        prompt_text = "Select a command to remove (use ↑/↓ arrows, Enter to confirm, Ctrl+C to cancel)"
    else:
        prompt_text = "Select a command to execute (use ↑/↓ arrows, Enter to confirm, Ctrl+C or select 'Cancel' to exit)"

    # Create custom style tokens for each command type
    style_tokens = [
        ('selected', 'fg:yellow bg:darkblue bold'),  # Highlight selected item
        ('pointer', 'fg:yellow bold'),               # Pointer/cursor color
        ('highlighted', 'fg:yellow bold'),           # Highlighted text
    ]

    # Add a style token for each command type
    for cmd_type in TYPE_COLOR_MAP.keys():
        color = TYPE_COLOR_MAP.get(cmd_type, 'white')
        style_tokens.append((cmd_type, f'fg:{color}'))

    custom_style = PromptStyle(style_tokens)

    # Create Choice objects with token-based styling
    choice_commands = []
    for cmd in sorted_commands:
        command_text = cmd.get("command", "")
        command_type = cmd.get("type", "default")
        frequency = cmd.get("frequency", 0)
        if command_text:
            # Use token-based styling for each choice
            # Each command type gets its own style token
            # Format: "command_text [frequency]"
            display_text = f"{command_text} [{frequency}]"
            choice = Choice(
                title=[
                    (f'class:{command_type}', display_text)
                ],
                value=command_text
            )
            choice_commands.append(choice)

    # Add Cancel option (no special styling)
    choice_commands.append(Choice(title="[Cancel]", value=None))

    try:
        # Create the interactive selection
        # Using unsafe_ask() instead of ask() for better Ctrl+C/Esc handling
        choice = questionary.select(
            prompt_text,
            choices=choice_commands,
            style=custom_style,
            use_arrow_keys=True,
            use_jk_keys=False,  # Only use arrow keys for navigation
            use_emacs_keys=False,
            show_selected=True,
        ).unsafe_ask()

        # Handle user selection
        clear_terminal()
        return choice

    except KeyboardInterrupt:
        # Handle Ctrl+C (also handles Escape key in most terminals)
        clear_terminal()
        return None

    except Exception as e:
        # Handle any unexpected errors
        clear_terminal()
        questionary.print(f"Error during selection: {e}", style="fg:red")
        return None


def display_command_details(command: Command) -> None:
    """
    Display detailed information about a selected command.

    This is a helper function to show additional command details
    after selection, useful for confirmation or debugging.

    Args:
        command: Command dictionary containing full command information
    """
    clear_terminal()

    command_text = command.get("command", "Unknown")
    command_type = command.get("type", "Unknown")
    help_text = command.get("help", "No help available")
    timestamp = command.get("timestamp", "Unknown")

    # Get color for the command type
    color_code = get_color_for_type(command_type)
    color_map = {
        'cyan': Fore.CYAN,
        'green': Fore.GREEN,
        'red': Fore.RED,
        'blue': Fore.BLUE,
        'yellow': Fore.YELLOW,
        'white': Fore.WHITE,
        'default': Fore.WHITE
    }

    color = color_map.get(color_code, Fore.WHITE)

    # Display command details
    questionary.print("Command Details:", style="bold")
    questionary.print(f"  Command: {color}{command_text}{Style.RESET_ALL}")
    questionary.print(f"  Type: {command_type}")
    questionary.print(f"  Timestamp: {timestamp}")
    questionary.print(f"  Help: {help_text[:200]}{'...' if len(help_text) > 200 else ''}")

    questionary.print("\nPress Enter to continue...", style="fg:yellow")
    try:
        questionary.text("", default="").unsafe_ask()
    except KeyboardInterrupt:
        pass

    clear_terminal()