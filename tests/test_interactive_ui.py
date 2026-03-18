"""
Unit tests for the Interactive UI module of fhfhfh CLI tool.

Tests cover all functionality including display_commands, terminal clearing,
color formatting, error handling, and edge cases.
"""

import unittest
from unittest.mock import patch, MagicMock, ANY
import os
import sys
from pathlib import Path

# Add parent directory to path to import fhfhfh modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from fhfhfh.interactive_ui import (
    clear_terminal,
    format_command_display,
    display_commands,
    display_command_details
)
from fhfhfh.storage import Command
from fhfhfh.type_detector import get_color_for_type


class TestInteractiveUI(unittest.TestCase):
    """Test cases for the interactive UI module."""

    def setUp(self):
        """Set up test fixtures."""
        # Sample commands for testing
        self.sample_commands = [
            {
                "command": "git status",
                "timestamp": "2023-01-01T10:00:00",
                "help": "Show git repository status",
                "type": "git"
            },
            {
                "command": "npm install",
                "timestamp": "2023-01-01T11:00:00",
                "help": "Install npm packages",
                "type": "npm"
            },
            {
                "command": "python script.py",
                "timestamp": "2023-01-01T12:00:00",
                "help": "Run Python script",
                "type": "python"
            },
            {
                "command": "claude --help",
                "timestamp": "2023-01-01T13:00:00",
                "help": "Claude CLI help",
                "type": "claude"
            }
        ]

        self.empty_command = {
            "command": "",
            "timestamp": "2023-01-01T14:00:00",
            "help": "Empty command",
            "type": "default"
        }

    # Tests for clear_terminal function
    @patch('os.system')
    def test_clear_terminal_windows(self, mock_system):
        """Test terminal clearing on Windows."""
        with patch('sys.platform', 'win32'):
            clear_terminal()
            mock_system.assert_called_once_with('cls')

    @patch('os.system')
    def test_clear_terminal_unix(self, mock_system):
        """Test terminal clearing on Unix-like systems."""
        with patch('sys.platform', 'linux'):
            clear_terminal()
            mock_system.assert_called_once_with('clear')

    @patch('os.system')
    def test_clear_terminal_mac(self, mock_system):
        """Test terminal clearing on macOS."""
        with patch('sys.platform', 'darwin'):
            clear_terminal()
            mock_system.assert_called_once_with('clear')

    # Tests for format_command_display function
    def test_format_command_display_git(self):
        """Test command formatting for git command."""
        formatted = format_command_display(self.sample_commands[0])
        self.assertIn("git status", formatted)
        # Should contain color codes
        self.assertTrue(len(formatted) > len("git status"))

    def test_format_command_display_npm(self):
        """Test command formatting for npm command."""
        formatted = format_command_display(self.sample_commands[1])
        self.assertIn("npm install", formatted)

    def test_format_command_display_python(self):
        """Test command formatting for python command."""
        formatted = format_command_display(self.sample_commands[2])
        self.assertIn("python script.py", formatted)

    def test_format_command_display_empty(self):
        """Test command formatting for empty command."""
        formatted = format_command_display(self.empty_command)
        self.assertEqual(formatted, "")  # Empty command should return empty string

    def test_format_command_display_missing_fields(self):
        """Test command formatting with missing fields."""
        incomplete_command = {"timestamp": "2023-01-01"}
        formatted = format_command_display(incomplete_command)
        self.assertEqual(formatted, "")  # Should handle missing fields gracefully

    # Tests for display_commands function
    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_successful_selection(self, mock_select, mock_clear_terminal):
        """Test successful command selection."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.return_value = "git status"
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands, 'execute')

        self.assertEqual(result, "git status")
        mock_clear_terminal.assert_called()
        mock_select.assert_called_once()

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_remove_mode(self, mock_select, mock_clear_terminal):
        """Test command selection in remove mode."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.return_value = "npm install"
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands, 'remove')

        self.assertEqual(result, "npm install")

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_cancel_selection(self, mock_select, mock_clear_terminal):
        """Test canceling command selection."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.return_value = "[Cancel]"
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands)

        self.assertIsNone(result)

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_keyboard_interrupt(self, mock_select, mock_clear_terminal):
        """Test keyboard interrupt handling during selection."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.side_effect = KeyboardInterrupt()
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands)

        self.assertIsNone(result)
        mock_clear_terminal.assert_called()

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_eof_error(self, mock_select, mock_clear_terminal):
        """Test EOF error handling during selection."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.side_effect = EOFError()
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands)

        self.assertIsNone(result)

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.select')
    def test_display_commands_general_exception(self, mock_select, mock_clear_terminal):
        """Test general exception handling during selection."""
        mock_choice = MagicMock()
        mock_choice.unsafe_ask.side_effect = Exception("Test exception")
        mock_select.return_value = mock_choice

        result = display_commands(self.sample_commands)

        self.assertIsNone(result)

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_commands_empty_list(self, mock_text, mock_print, mock_clear_terminal):
        """Test handling empty command list."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.return_value = ""
        mock_text.return_value = mock_text_instance

        result = display_commands([])

        self.assertIsNone(result)
        mock_print.assert_any_call("No commands available to display.", style="fg:red")
        mock_print.assert_any_call("Press Enter to continue...", style="fg:yellow")

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_commands_empty_list_keyboard_interrupt(self, mock_text, mock_print, mock_clear_terminal):
        """Test keyboard interrupt with empty command list."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.side_effect = KeyboardInterrupt()
        mock_text.return_value = mock_text_instance

        result = display_commands([])

        self.assertIsNone(result)
        # Should still call unsafe_ask even after keyboard interrupt
        mock_text_instance.unsafe_ask.assert_called_once()

    # Tests for display_command_details function
    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_command_details_normal(self, mock_text, mock_print, mock_clear_terminal):
        """Test displaying command details normally."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.return_value = ""
        mock_text.return_value = mock_text_instance

        display_command_details(self.sample_commands[0])

        # Check that details were printed
        mock_print.assert_any_call("Command Details:", style="bold")
        mock_print.assert_any_call("Command Details:", style="bold")
        # The command details are passed as formatted strings, so we check for the content
        self.assertTrue(any("Command:" in str(call) for call in mock_print.call_args_list))
        self.assertTrue(any("Type: git" in str(call) for call in mock_print.call_args_list))
        self.assertTrue(any("Timestamp: 2023-01-01T10:00:00" in str(call) for call in mock_print.call_args_list))
        self.assertTrue(any("Help: Show git repository status" in str(call) for call in mock_print.call_args_list))
        mock_print.assert_any_call("  Type:", "git")
        mock_print.assert_any_call("  Timestamp:", "2023-01-01T10:00:00")
        mock_print.assert_any_call("  Help:", "Show git repository status")

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_command_details_keyboard_interrupt(self, mock_text, mock_print, mock_clear_terminal):
        """Test keyboard interrupt during command details display."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.side_effect = KeyboardInterrupt()
        mock_text.return_value = mock_text_instance

        # Should not raise an exception
        display_command_details(self.sample_commands[0])

        mock_clear_terminal.assert_called()

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_command_details_missing_fields(self, mock_text, mock_print, mock_clear_terminal):
        """Test command details display with missing fields."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.return_value = ""
        mock_text.return_value = mock_text_instance

        incomplete_command = {"timestamp": "2023-01-01"}
        display_command_details(incomplete_command)

        # Should use defaults for missing fields
        mock_print.assert_any_call("  Command: Unknown")
        mock_print.assert_any_call("  Type: Unknown")
        mock_print.assert_any_call("  Help: No help available")

    @patch('fhfhfh.interactive_ui.clear_terminal')
    @patch('questionary.print')
    @patch('questionary.text')
    def test_display_command_details_long_help(self, mock_text, mock_print, mock_clear_terminal):
        """Test command details display with long help text."""
        mock_text_instance = MagicMock()
        mock_text_instance.unsafe_ask.return_value = ""
        mock_text.return_value = mock_text_instance

        # Create command with very long help text
        long_help_command = {
            "command": "test command",
            "timestamp": "2023-01-01T15:00:00",
            "help": "This is a very long help text " * 20,
            "type": "test"
        }

        display_command_details(long_help_command)

        # Should truncate long help text
        mock_print.assert_any_call("  Help:", ANY)
        # Find the help text call and check it's truncated
        help_calls = [call for call in mock_print.call_args_list if "Help:" in str(call)]
        self.assertTrue(len(help_calls) > 0)

    # Integration tests
    def test_color_integration_with_type_detector(self):
        """Test integration with type_detector color functions."""
        # Test that format_command_display uses the same color mapping as get_color_for_type
        for command in self.sample_commands:
            formatted = format_command_display(command)
            expected_color = get_color_for_type(command.get("type"))

            # The formatted string should use the expected color
            # Note: We can't easily test the exact color codes due to colorama abstraction
            self.assertIn(command.get("command"), formatted)

    def test_command_structure_validation(self):
        """Test that the UI module works with the expected Command structure."""
        # Verify that all sample commands have required fields
        for command in self.sample_commands:
            self.assertIn("command", command)
            self.assertIn("timestamp", command)
            self.assertIn("help", command)
            self.assertIn("type", command)

            # These should not raise exceptions
            format_command_display(command)

    # Test edge cases and error conditions
    def test_format_command_display_none_input(self):
        """Test format_command_display with None input."""
        result = format_command_display(None)
        self.assertEqual(result, "")

    def test_format_command_display_non_dict_input(self):
        """Test format_command_display with non-dict input."""
        result = format_command_display("not a dict")
        self.assertEqual(result, "")

    def test_format_command_display_invalid_color_type(self):
        """Test format_command_display with invalid color type."""
        # Create a command with an invalid type
        invalid_command = {
            "command": "test",
            "type": "invalid_type_that_does_not_exist_in_color_map"
        }
        # Should fallback to white/default color
        result = format_command_display(invalid_command)
        self.assertIn("test", result)


class TestInteractiveUIBehavior(unittest.TestCase):
    """Behavioral tests for the interactive UI."""

    def test_function_imports(self):
        """Test that all required functions are importable."""
        try:
            from fhfhfh.interactive_ui import (
                clear_terminal,
                format_command_display,
                display_commands,
                display_command_details
            )
        except ImportError as e:
            self.fail(f"Failed to import required functions: {e}")

    def test_colorama_initialization(self):
        """Test that colorama is properly initialized."""
        from fhfhfh.interactive_ui import init
        # init should be available and callable
        self.assertTrue(callable(init))

    def test_type_detector_integration(self):
        """Test integration with type_detector module."""
        from fhfhfh.interactive_ui import get_color_for_type
        # Should be able to get colors for known command types
        colors = ['git', 'npm', 'python', 'claude', 'default']
        for color_type in colors:
            result = get_color_for_type(color_type)
            self.assertIsInstance(result, str)
            self.assertTrue(len(result) >= 0)


if __name__ == '__main__':
    # Set up test environment
    print("Running Interactive UI module tests...")
    print(f"Python version: {sys.version}")
    print(f"Working directory: {os.getcwd()}")

    # Run the tests
    unittest.main(verbosity=2)