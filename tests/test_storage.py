"""
Unit tests for the storage system module.
"""

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, mock_open

import pytest

from fhfhfh.storage import (
    get_storage_path,
    load_commands,
    save_commands,
    ensure_storage_exists,
    add_command,
    increment_command_frequency,
    Command
)


class TestGetStoragePath:
    """Test cases for get_storage_path function."""

    @patch('pathlib.Path.home')
    def test_get_storage_path_returns_correct_path(self, mock_home):
        """Test that get_storage_path returns the correct path structure."""
        mock_home.return_value = Path("/home/testuser")
        result = get_storage_path()
        expected = Path("/home/testuser/.fhfhfh/fhfhfh.json")
        assert result == expected

    def test_get_storage_path_uses_home_directory(self):
        """Test that get_storage_path uses the actual home directory."""
        result = get_storage_path()
        expected_home = Path.home()
        # Path should be ~/.fhfhfh/fhfhfh.json under the home directory
        assert result.parent == expected_home / '.fhfhfh'
        assert result.name == 'fhfhfh.json'
        # Verify the structure: home/.fhfhfh/fhfhfh.json
        assert result.parts[-2] == '.fhfhfh'
        assert result.parts[-1] == 'fhfhfh.json'


class TestCommandCreation:
    """Test cases for command creation functionality."""

    def test_add_command_creates_proper_structure(self):
        """Test that add_command creates a command with all required fields."""
        cmd = add_command("test command", "help text", "test_type")

        assert isinstance(cmd, dict)
        assert cmd["command"] == "test command"
        assert cmd["help"] == "help text"
        assert cmd["type"] == "test_type"
        assert cmd["timestamp"]
        assert cmd["frequency"] == 0

        # Verify timestamp is in ISO format
        try:
            datetime.fromisoformat(cmd["timestamp"])
        except ValueError:
            pytest.fail("Timestamp is not in valid ISO format")

    def test_add_command_defaults(self):
        """Test add_command with default values."""
        cmd = add_command("test command")

        assert cmd["command"] == "test command"
        assert cmd["help"] == ""
        assert cmd["type"] == "general"
        assert cmd["frequency"] == 0


class TestStorageFunctions:
    """Test cases for storage functions using temporary directories."""

    @pytest.fixture
    def temp_storage_dir(self):
        """Create a temporary directory for testing storage functions."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            yield temp_path

    @pytest.fixture
    def mock_storage_path(self, temp_storage_dir):
        """Mock the storage path to use temporary directory."""
        with patch('fhfhfh.storage.get_storage_path') as mock_path:
            storage_file = temp_storage_dir / '.fhfhfh' / 'fhfhfh.json'
            mock_path.return_value = storage_file
            yield storage_file

    def test_ensure_storage_exists_creates_directories(self, mock_storage_path):
        """Test that ensure_storage_exists creates necessary directories."""
        storage_file = mock_storage_path
        storage_dir = storage_file.parent

        # Verify directories don't exist initially
        assert not storage_dir.exists()

        ensure_storage_exists()

        # Verify directories are created
        assert storage_dir.exists()
        assert storage_dir.is_dir()
        assert storage_file.exists()
        assert storage_file.is_file()

    def test_ensure_storage_exists_with_existing_storage(self, mock_storage_path):
        """Test ensure_storage_exists when storage already exists."""
        storage_file = mock_storage_path

        # Create existing storage with some data
        ensure_storage_exists()
        test_commands = [add_command("existing command", "existing help")]
        save_commands(test_commands)

        # Call ensure_storage_exists again
        ensure_storage_exists()

        # Verify existing data is preserved
        loaded = load_commands()
        assert len(loaded) == 1
        assert loaded[0]["command"] == "existing command"

    def test_load_commands_empty_storage(self, mock_storage_path):
        """Test loading commands when storage is empty."""
        ensure_storage_exists()
        commands = load_commands()

        assert isinstance(commands, list)
        assert len(commands) == 0

    def test_load_commands_nonexistent_storage(self, mock_storage_path):
        """Test loading commands when storage file doesn't exist."""
        commands = load_commands()

        assert isinstance(commands, list)
        assert len(commands) == 0

    def test_save_and_load_commands(self, mock_storage_path):
        """Test saving and loading commands round trip."""
        test_commands = [
            add_command("ls -la", "List files with details", "file_operation"),
            add_command("git status", "Check git repository status", "git"),
            add_command("python -m pytest", "Run pytest test suite", "testing")
        ]

        # Save commands
        save_commands(test_commands)

        # Load commands
        loaded = load_commands()

        assert len(loaded) == len(test_commands)

        # Compare each command (ignoring timestamp differences)
        for original, loaded_cmd in zip(test_commands, loaded):
            assert loaded_cmd["command"] == original["command"]
            assert loaded_cmd["help"] == original["help"]
            assert loaded_cmd["type"] == original["type"]

    def test_save_commands_creates_valid_json(self, mock_storage_path):
        """Test that save_commands creates valid JSON file."""
        test_commands = [add_command("test", "test help")]

        save_commands(test_commands)

        # Verify JSON is valid
        with open(mock_storage_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["command"] == "test"

    def test_load_commands_malformed_json(self, mock_storage_path):
        """Test loading commands when JSON is malformed."""
        # Create storage directory
        mock_storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Write malformed JSON
        with open(mock_storage_path, 'w', encoding='utf-8') as f:
            f.write('{"invalid": json content}')

        # Should return empty list for malformed JSON
        commands = load_commands()
        assert isinstance(commands, list)
        assert len(commands) == 0

    def test_load_commands_invalid_data_structure(self, mock_storage_path):
        """Test loading commands when JSON contains invalid structure."""
        # Create storage directory
        mock_storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Write JSON with invalid structure (not a list)
        with open(mock_storage_path, 'w', encoding='utf-8') as f:
            json.dump({"invalid": "structure"}, f)

        commands = load_commands()
        assert isinstance(commands, list)
        assert len(commands) == 0

    def test_load_commands_incomplete_command_data(self, mock_storage_path):
        """Test loading commands with incomplete command data."""
        # Create storage directory
        mock_storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Write JSON with incomplete command entries
        incomplete_data = [
            {"command": "valid command", "timestamp": "2023-01-01", "help": "help", "type": "general"},
            {"command": "incomplete"},  # Missing required fields
            {"timestamp": "2023-01-01", "help": "wrong", "type": "incomplete"},  # Missing command field
            {"command": "valid2", "timestamp": "2023-01-02", "help": "help2", "type": "general"}
        ]

        with open(mock_storage_path, 'w', encoding='utf-8') as f:
            json.dump(incomplete_data, f)

        commands = load_commands()
        # Should only load valid commands
        assert len(commands) == 2
        assert commands[0]["command"] == "valid command"
        assert commands[1]["command"] == "valid2"

    def test_save_commands_empty_list(self, mock_storage_path):
        """Test saving an empty list of commands."""
        save_commands([])

        loaded = load_commands()
        assert isinstance(loaded, list)
        assert len(loaded) == 0

    def test_save_overwrites_existing(self, mock_storage_path):
        """Test that save_commands overwrites existing data."""
        # Save initial commands
        initial_commands = [add_command("initial", "initial help")]
        save_commands(initial_commands)

        # Save new commands
        new_commands = [
            add_command("new1", "new help 1"),
            add_command("new2", "new help 2")
        ]
        save_commands(new_commands)

        # Verify new data overwrites old data
        loaded = load_commands()
        assert len(loaded) == 2
        assert loaded[0]["command"] == "new1"
        assert loaded[1]["command"] == "new2"

    def test_save_commands_unicode_handling(self, mock_storage_path):
        """Test saving and loading commands with Unicode characters."""
        unicode_commands = [
            add_command("echo 'Hello 世界'", "Print in Chinese", "echo"),
            add_command("ls -la | grep 'ñ'", "Find files with Spanish characters", "search"),
            add_command("echo 'Café ☕'", "Print coffee emoji", "echo")
        ]

        save_commands(unicode_commands)
        loaded = load_commands()

        assert len(loaded) == len(unicode_commands)
        for original, loaded_cmd in zip(unicode_commands, loaded):
            assert loaded_cmd["command"] == original["command"]
            assert loaded_cmd["help"] == original["help"]


class TestFrequencyFunctionality:
    """Test cases for frequency counter functionality."""

    @pytest.fixture
    def mock_storage_path(self):
        """Provide fixture for frequency tests."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            with patch('fhfhfh.storage.get_storage_path') as mock_path:
                storage_file = temp_path / '.fhfhfh' / 'fhfhfh.json'
                mock_path.return_value = storage_file
                yield storage_file

    def test_increment_frequency_for_existing_command(self):
        """Test that frequency is incremented correctly for an existing command."""
        commands = [
            add_command("git status", "Check status", "git"),
            add_command("npm install", "Install npm packages", "npm"),
            add_command("ls -la", "List files", "file_operation")
        ]

        # Set initial frequencies
        commands[0]["frequency"] = 5
        commands[1]["frequency"] = 3
        commands[2]["frequency"] = 0

        # Increment frequency for the first command
        result = increment_command_frequency(commands, "git status")

        # Verify the frequency was incremented
        assert result[0]["frequency"] == 6
        assert result[1]["frequency"] == 3
        assert result[2]["frequency"] == 0

    def test_increment_frequency_for_nonexistent_command(self):
        """Test that incrementing frequency for nonexistent command doesn't fail."""
        commands = [
            add_command("git status", "Check status", "git")
        ]

        # Try to increment frequency for a command that doesn't exist
        result = increment_command_frequency(commands, "npm test")

        # Verify frequency unchanged
        assert result[0]["frequency"] == 0

    def test_increment_frequency_multiple_times(self):
        """Test that frequency can be incremented multiple times."""
        commands = [
            add_command("git status", "Check status", "git")
        ]

        # Increment frequency multiple times
        for i in range(1, 6):
            commands = increment_command_frequency(commands, "git status")
            assert commands[0]["frequency"] == i

    def test_load_commands_backwards_compatibility(self, mock_storage_path):
        """Test that load_commands handles missing frequency field gracefully."""
        # Create command without frequency field (simulating old data)
        old_style_command = {
            "command": "git status",
            "timestamp": "2024-01-01T00:00:00",
            "help": "Check git status",
            "type": "git"
        }

        mock_storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(mock_storage_path, 'w', encoding='utf-8') as f:
            json.dump([old_style_command], f)

        # Load commands - should add frequency field
        loaded = load_commands()
        assert len(loaded) == 1
        assert loaded[0]["frequency"] == 0  # Default frequency added
        assert loaded[0]["command"] == "git status"
        assert loaded[0]["type"] == "git"


class TestErrorHandling:
    """Test cases for error handling scenarios."""

    @pytest.fixture
    def mock_storage_path(self):
        """Provide dummy fixture for error handling tests."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            with patch('fhfhfh.storage.get_storage_path') as mock_path:
                storage_file = temp_path / '.fhfhfh' / 'fhfhfh.json'
                mock_path.return_value = storage_file
                yield storage_file

    def test_ensure_storage_exists_permission_error(self):
        """Test ensure_storage_exists when permission is denied."""
        with patch('pathlib.Path.mkdir') as mock_mkdir:
            mock_mkdir.side_effect = OSError("Permission denied")
            with pytest.raises(IOError, match="Unable to create storage directory"):
                ensure_storage_exists()

    def test_save_commands_permission_error(self, mock_storage_path):
        """Test save_commands when permission is denied."""
        # Mock all file operations to fail with permission denied
        with patch("builtins.open") as mock_file:
            mock_file.side_effect = OSError("Permission denied")
            with pytest.raises(IOError):  # Accept any IOError for this test
                test_commands = [add_command("test", "test help")]
                save_commands(test_commands)

    def test_load_commands_file_read_error(self):
        """Test load_commands when an error occurs reading the file."""
        with patch('builtins.open') as mock_file:
            mock_file.side_effect = IOError("Disk error")
            commands = load_commands()
            assert isinstance(commands, list)
            assert len(commands) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])