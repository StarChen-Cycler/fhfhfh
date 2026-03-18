"""
Unit tests for the help_retriever module.
"""

import unittest
from unittest.mock import patch, MagicMock
from fhfhfh.help_retriever import get_command_help


class TestHelpRetriever(unittest.TestCase):
    """Test cases for get_command_help function."""

    def setUp(self):
        """Set up test fixtures."""
        pass

    def tearDown(self):
        """Clean up after tests."""
        pass

    @patch('fhfhfh.help_retriever.shutil.which')
    def test_empty_command(self, mock_which):
        """Test that empty command returns appropriate error message."""
        result = get_command_help("")
        self.assertEqual(result, "Error: Command cannot be empty")
        mock_which.assert_not_called()

    @patch('fhfhfh.help_retriever.shutil.which')
    def test_whitespace_command(self, mock_which):
        """Test that whitespace-only command returns appropriate error message."""
        result = get_command_help("   ")
        self.assertEqual(result, "Error: Command cannot be empty")
        mock_which.assert_not_called()

    @patch('fhfhfh.help_retriever.shutil.which')
    def test_command_not_found(self, mock_which):
        """Test that non-existent command returns appropriate error message."""
        mock_which.return_value = None
        result = get_command_help("nonexistentcommand123")
        self.assertEqual(result, "Error: Command 'nonexistentcommand123' not found")
        mock_which.assert_called_once_with("nonexistentcommand123")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_successful_help_output(self, mock_which, mock_run):
        """Test successful execution with help output."""
        mock_which.return_value = "/usr/bin/git"
        mock_run.return_value = MagicMock(
            stdout="Usage: git [options] command\n\nOptions:\n  --help     Show help\n",
            stderr="",
            returncode=0
        )

        result = get_command_help("git")
        expected = "Usage: git [options] command\n\nOptions:\n  --help     Show help"
        self.assertEqual(result, expected)
        mock_which.assert_called_once_with("git")
        mock_run.assert_called_once_with(
            ["git", "--help"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
            errors='ignore'
        )

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_help_with_nonzero_return_code(self, mock_which, mock_run):
        """Test that help output is captured even with non-zero return code."""
        mock_which.return_value = "/usr/bin/somecommand"
        mock_run.return_value = MagicMock(
            stdout="Usage: somecommand [options]\n",
            stderr="",
            returncode=1
        )

        result = get_command_help("somecommand")
        self.assertEqual(result, "Usage: somecommand [options]")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_stderr_only_no_help_support(self, mock_which, mock_run):
        """Test handling when command doesn't support --help and shows error."""
        mock_which.return_value = "/usr/bin/command"
        mock_run.return_value = MagicMock(
            stdout="",
            stderr="Unknown option --help",
            returncode=1
        )

        result = get_command_help("command")
        self.assertEqual(result, "Unknown option --help")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_no_output_help_not_supported(self, mock_which, mock_run):
        """Test handling when command doesn't support --help and provides no output."""
        mock_which.return_value = "/usr/bin/command"
        mock_run.return_value = MagicMock(
            stdout="",
            stderr="",
            returncode=1
        )

        result = get_command_help("command")
        self.assertEqual(result, "Command 'command' does not support --help flag")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_timeout_scenario(self, mock_which, mock_run):
        """Test timeout handling."""
        mock_which.return_value = "/usr/bin/slowcommand"
        mock_run.side_effect = TimeoutExpired("slowcommand --help", 5)

        result = get_command_help("slowcommand")
        self.assertEqual(result, "")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_file_not_found_after_which_check(self, mock_which, mock_run):
        """Test FileNotFoundError handling."""
        mock_which.return_value = "/usr/bin/disappeared"
        mock_run.side_effect = FileNotFoundError(2, "No such file or directory")

        result = get_command_help("disappeared")
        self.assertEqual(result, "Error: Command 'disappeared' not found")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_general_exception(self, mock_which, mock_run):
        """Test general exception handling."""
        mock_which.return_value = "/usr/bin/broken"
        mock_run.side_effect = Exception("Some unexpected error")

        result = get_command_help("broken")
        self.assertEqual(result, "Error: Failed to execute command 'broken': Some unexpected error")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_whitespace_stripping(self, mock_which, mock_run):
        """Test that command with whitespace is handled correctly."""
        mock_which.return_value = "/usr/bin/git"
        mock_run.return_value = MagicMock(
            stdout="Git help output",
            stderr="",
            returncode=0
        )

        result = get_command_help("  git  ")
        self.assertEqual(result, "Git help output")
        mock_which.assert_called_once_with("git")

    @patch('fhfhfh.help_retriever.subprocess.run')
    @patch('fhfhfh.help_retriever.shutil.which')
    def test_stderr_with_help_keyword(self, mock_which, mock_run):
        """Test that stderr containing 'help' is returned as error message."""
        mock_which.return_value = "/usr/bin/command"
        mock_run.return_value = MagicMock(
            stdout="",
            stderr="Use --help for usage information",
            returncode=1
        )

        result = get_command_help("command")
        self.assertEqual(result, "Use --help for usage information")


# Import TimeoutExpired for the test
from subprocess import TimeoutExpired


if __name__ == '__main__':
    unittest.main()