"""
fhfhfh CLI tool - A command analysis and history tool for developers.

This package provides functionality for command parsing, type detection,
help retrieval, and session management.
"""

from .type_detector import extract_command_type, get_color_for_type, TYPE_COLOR_MAP
from .storage import load_commands, save_commands, add_command
from .help_retriever import get_command_help
from .interactive_ui import display_commands

__all__ = [
    # Type detection
    'extract_command_type',
    'get_color_for_type',
    'TYPE_COLOR_MAP',
    # Storage
    'load_commands',
    'save_commands',
    'add_command',
    # Help retrieval
    'get_command_help',
    # Interactive UI
    'display_commands',
]
__version__ = '1.0.0'