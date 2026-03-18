#!/usr/bin/env python3
"""
Demonstration script for the Type Detection and Categorization module.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fhfhfh'))

from fhfhfh.type_detector import extract_command_type, get_color_for_type, extract_command_type_advanced, TYPE_COLOR_MAP

def main():
    """Demonstrate the type detector functionality."""

    print("🎯 fhfhfh Type Detection and Categorization Demo")
    print("=" * 60)

    # Basic command type extraction
    print("\n📋 Basic Command Type Extraction:")
    print("-" * 40)

    basic_commands = [
        "claude --help",
        "git status",
        "npm install -g package",
        "pip install requests",
        "python script.py",
        "python  manage.py runserver",
        "   git   commit -m 'message'   ",
        "",
        "   "
    ]

    for cmd in basic_commands:
        cmd_type = extract_command_type(cmd)
        color = get_color_for_type(cmd_type)
        print(f"'{cmd}' -> {cmd_type} (color: {color})")

    # Advanced command type extraction
    print("\n🚀 Advanced Command Type Extraction:")
    print("-" * 45)

    advanced_commands = [
        "/usr/bin/git status",
        "/usr/local/bin/python3 script.py",
        r"C:\Program Files\Git\bin\git.exe commit",
        "python.exe script.py",
        "node.cmd server.js",
        "python3 manage.py migrate",
        "python2.7 legacy_script.py",
        "docker run ubuntu",
        "docker-compose up -d",
        "some-custom-tool init",
        "echo 'Hello World'",
        "123invalid command",
        ".hidden-file",
        None
    ]

    for cmd in advanced_commands:
        try:
            cmd_type = extract_command_type_advanced(str(cmd) if cmd is not None else "")
            color = get_color_for_type(cmd_type)
            print(f"'{cmd}' -> {cmd_type} (color: {color})")
        except Exception as e:
            print(f"'{cmd}' -> ERROR: {e}")

    # Color mapping overview
    print(f"\n🎨 Available Command Types and Colors:")
    print("-" * 35)

    for cmd_type, color in TYPE_COLOR_MAP.items():
        print(f"  {cmd_type:8} → {color}")

    # Integration test
    print(f"\n🔍 Integration Test - Complete Pipeline:")
    print("-" * 45)

    test_commands = [
        "claude project init --template web",
        "git add . && git commit -m 'Initial commit'",
        "npm install react react-dom",
        "pip install -r requirements.txt",
        "python -m http.server 8000",
        "unknown-command --help"
    ]

    for cmd in test_commands:
        basic_type = extract_command_type(cmd)
        adv_type = extract_command_type_advanced(cmd)
        basic_color = get_color_for_type(basic_type)
        adv_color = get_color_for_type(adv_type)

        print(f"Command: {cmd}")
        print(f"  Basic:  {basic_type} -> {basic_color}")
        print(f"  Advanced: {adv_type} -> {adv_color}")
        print()

if __name__ == "__main__":
    main()