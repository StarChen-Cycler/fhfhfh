"""
Comprehensive unit tests for the Type Detection and Categorization module.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'fhfhfh'))

import pytest
from type_detector import extract_command_type, get_color_for_type, extract_command_type_advanced, TYPE_COLOR_MAP


class TestExtractCommandType:
    """Test cases for extract_command_type function."""

    def test_basic_commands(self):
        """Test extraction of basic command types."""
        assert extract_command_type("claude --help") == "claude"
        assert extract_command_type("git status") == "git"
        assert extract_command_type("npm install -g package") == "npm"
        assert extract_command_type("pip install requests") == "pip"
        assert extract_command_type("python script.py") == "python"

    def test_commands_with_spaces(self):
        """Test commands with various spacing patterns."""
        assert extract_command_type("claude   --help") == "claude"
        assert extract_command_type("  git status") == "git"
        assert extract_command_type("npm install   ") == "npm"
        assert extract_command_type("  python   script.py  ") == "python"

    def test_single_word_commands(self):
        """Test single word commands without arguments."""
        assert extract_command_type("claude") == "claude"
        assert extract_command_type("git") == "git"
        assert extract_command_type("npm") == "npm"
        assert extract_command_type("pip") == "pip"
        assert extract_command_type("python") == "python"

    def test_empty_and_whitespace(self):
        """Test edge cases with empty strings and whitespace."""
        assert extract_command_type("") == "default"
        assert extract_command_type("   ") == "default"
        assert extract_command_type("\t\n\r") == "default"
        assert extract_command_type("     \t  \n  \r  ") == "default"

    def test_complex_commands(self):
        """Test more complex command structures."""
        assert extract_command_type("git commit -m 'Initial commit'") == "git"
        assert extract_command_type("npm run build --production") == "npm"
        assert extract_command_type("python -m venv myenv") == "python"
        assert extract_command_type("pip install -r requirements.txt") == "pip"

    def test_commands_with_special_characters(self):
        """Test commands that might contain special characters."""
        assert extract_command_type("echo 'Hello World'") == "echo"
        assert extract_command_type("cat file.txt | grep pattern") == "cat"
        assert extract_command_type("ls -la /home/user") == "ls"
        assert extract_command_type("rm -rf node_modules") == "rm"


class TestGetColorForType:
    """Test cases for get_color_for_type function."""

    def test_known_command_types(self):
        """Test color retrieval for known command types."""
        assert get_color_for_type("claude") == "cyan"
        assert get_color_for_type("git") == "green"
        assert get_color_for_type("npm") == "red"
        assert get_color_for_type("pip") == "blue"
        assert get_color_for_type("python") == "yellow"

    def test_unknown_command_types(self):
        """Test color retrieval for unknown command types."""
        assert get_color_for_type("unknown") == "white"
        assert get_color_for_type("docker") == "white"
        assert get_color_for_type("node") == "white"
        assert get_color_for_type("rust") == "white"

    def test_edge_cases(self):
        """Test color retrieval for edge cases."""
        assert get_color_for_type("") == "white"
        assert get_color_for_type("   ") == "white"
        assert get_color_for_type(None) == "white"
        assert get_color_for_type("DEFAULT") == "white"  # Case sensitive
        assert get_color_for_type("Claude") == "white"   # Case sensitive
        assert get_color_for_type("GIT") == "white"      # Case sensitive

    def test_color_consistency(self):
        """Test that colors are consistent and match the TYPE_COLOR_MAP."""
        for command_type, expected_color in TYPE_COLOR_MAP.items():
            if command_type != 'default':
                assert get_color_for_type(command_type) == expected_color


class TestExtractCommandTypeAdvanced:
    """Test cases for extract_command_type_advanced function."""

    def test_path_commands(self):
        """Test extraction from full path commands."""
        assert extract_command_type_advanced("/usr/bin/git status") == "git"
        assert extract_command_type_advanced("/usr/local/bin/python3 script.py") == "python"
        assert extract_command_type_advanced(r"C:\Program Files\Git\bin\git.exe commit") == "git"
        assert extract_command_type_advanced("/opt/homebrew/bin/npm install") == "npm"

    def test_commands_with_extensions(self):
        """Test commands with file extensions."""
        assert extract_command_type_advanced("python.exe script.py") == "python"
        assert extract_command_type_advanced("node.cmd server.js") == "node"
        assert extract_command_type_advanced("git.exe status") == "git"
        assert extract_command_type_advanced("npm.cmd install") == "npm"

    def test_versioned_commands(self):
        """Test commands with version numbers."""
        assert extract_command_type_advanced("python3 script.py") == "python"
        assert extract_command_type_advanced("python2.7 script.py") == "python"
        assert extract_command_type_advanced("node14 server.js") == "node"
        assert extract_command_type_advanced("git2 status") == "git"

    def test_docker_commands(self):
        """Test Docker-related commands."""
        assert extract_command_type_advanced("docker run ubuntu") == "docker"
        assert extract_command_type_advanced("docker-compose up") == "docker"
        assert extract_command_type_advanced("docker-compose.yaml up") == "docker"

    def test_hyphenated_commands(self):
        """Test commands with hyphens."""
        assert extract_command_type_advanced("some-command args") == "some"
        assert extract_command_type_advanced("my-tool test") == "my"

    def test_edge_cases_advanced(self):
        """Test edge cases for advanced extraction."""
        assert extract_command_type_advanced("") == "default"
        assert extract_command_type_advanced("   ") == "default"
        assert extract_command_type_advanced("123invalid command") == "default"
        assert extract_command_type_advanced(".hidden ls") == "default"
        assert extract_command_type_advanced("@special command") == "default"


class TestIntegration:
    """Integration tests combining extract_command_type and get_color_for_type."""

    def test_integration_basic(self):
        """Test that extraction and color mapping work together."""
        commands_and_expected = [
            ("claude --help", "cyan"),
            ("git status", "green"),
            ("npm install", "red"),
            ("pip install requests", "blue"),
            ("python script.py", "yellow"),
            ("unknown command", "white"),
            ("", "white"),
        ]

        for command, expected_color in commands_and_expected:
            cmd_type = extract_command_type(command)
            color = get_color_for_type(cmd_type)
            assert color == expected_color

    def test_integration_advanced(self):
        """Test integration with advanced extraction."""
        commands_and_expected = [
            ("/usr/bin/git status", "green"),
            ("python3 script.py", "yellow"),
            ("npm.cmd install", "red"),
            ("docker run ubuntu", "white"),  # docker maps to white (unknown)
            ("docker-compose up", "white"),  # docker maps to white (unknown)
        ]

        for command, expected_color in commands_and_expected:
            cmd_type = extract_command_type_advanced(command)
            color = get_color_for_type(cmd_type)
            assert color == expected_color


class TestTypeColorMap:
    """Test the TYPE_COLOR_MAP constant."""

    def test_type_color_map_structure(self):
        """Test that TYPE_COLOR_MAP has the expected structure."""
        assert isinstance(TYPE_COLOR_MAP, dict)
        assert 'claude' in TYPE_COLOR_MAP
        assert 'git' in TYPE_COLOR_MAP
        assert 'npm' in TYPE_COLOR_MAP
        assert 'pip' in TYPE_COLOR_MAP
        assert 'python' in TYPE_COLOR_MAP
        assert 'default' in TYPE_COLOR_MAP

    def test_type_color_map_values(self):
        """Test that all values in TYPE_COLOR_MAP are valid colors."""
        valid_colors = {'cyan', 'green', 'red', 'blue', 'yellow', 'white'}
        for color in TYPE_COLOR_MAP.values():
            assert color in valid_colors

    def test_type_color_map_completeness(self):
        """Test that TYPE_COLOR_MAP contains all expected mappings."""
        expected_colors = {
            'claude': 'cyan',
            'git': 'green',
            'npm': 'red',
            'pip': 'blue',
            'python': 'yellow',
            'default': 'white'
        }
        for key, expected_value in expected_colors.items():
            assert TYPE_COLOR_MAP[key] == expected_value


if __name__ == '__main__':
    # Run the tests with pytest
    pytest.main([__file__, '-v'])