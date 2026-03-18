# Manual Testing Procedure for fhfhfh CLI Tool

## Pre-Installation Tests

### 1. Verify Python Version
```bash
python --version  # Should be 3.7 or higher
```

### 2. Install Test Dependencies
```bash
cd fhfhfh-project
pip install -r requirements.txt  # If requirements.txt doesn't exist:
pip install questionary colorama
```

---

## Installation Tests

### Test 1: Install in Development Mode
**Purpose**: Verify the tool can be installed globally

```bash
cd fhfhfh-project
pip install -e .
```

**Expected Result**:
- Installation completes without errors
- `Successfully installed fhfhfh-1.0.0` message appears

**Verification**:
```bash
which fhfhfh  # or where fhfhfh (on Windows)
```
**Expected**: Shows the path to the fhfhfh executable (not empty)

---

## Core Functionality Tests

### Test 2: Display Help
**Purpose**: Verify CLI interface is working

```bash
fhfhfh --help
```

**Expected Output**:
```
usage: fhfhfh [-h] [--addcli COMMAND] [--remove] [--list]

A CLI tool for managing and quickly accessing frequently used commands

optional arguments:
  -h, --help            show this help message and exit
  --addcli COMMAND      Add a new command to storage (e.g., "claude --help")
  --remove              Remove a command from storage
  --list                List all stored commands without interactive UI

Examples:
  fhfhfh                          # Show stored commands and execute selection
  fhfhfh --addcli "claude --help" # Add a new command to storage
  fhfhfh --remove                 # Remove a command from storage
```

---

### Test 3: Add First Command
**Purpose**: Test command addition with help retrieval

```bash
fhfhfh --addcli "claude --help"
```

**Expected Output** (similar to):
```
Retrieving help information for: claude --help
Detected command type: claude

✓ Command added successfully!
  Command: claude --help
  Type: claude
  Help preview: USAGE: claude [SUBCOMMANDS] [OPTIONS]
```

**Verify Storage File Created**:
```bash
cat ~/.fhfhfh/fhfhfh.json  # or on Windows: type %USERPROFILE%\.fhfhfh\fhfhfh.json
```

**Expected**: JSON file exists with the command data

---

### Test 4: Add Multiple Commands
**Purpose**: Test with different command types

Test A: Command that supports --help
```bash
fhfhfh --addcli "python --help"
```

Test B: System command
```bash
fhfhfh --addcli "echo hello"
```

Test C: Path-based command (if applicable)
```bash
fhfhfh --addcli "./scripts/test.sh"
```

Test D: Command with no --help support
```bash
fhfhfh --addcli "ls"
```

**For each test, verify**:
- Command is added successfully
- Type detection is correct
- Help is retrieved (when available)

---

### Test 5: List Commands
**Purpose**: Verify command listing without interactive UI

```bash
fhfhfh --list
```

**Expected Output** (similar to):
```
Stored commands:
--------------------------------------------------------------------------------
1. claude --help
   Type: claude
   Help: USAGE: claude [SUBCOMMANDS] [OPTIONS]

2. python --help
   Type: python
   Help: usage: python [option] ... [-c cmd | -m mod | file | -] [arg] ...

3. echo hello
   Type: echo
   Help: (not available)
```

---

### Test 6: Interactive Command Selection & Execution
**Purpose**: Test the main interactive UI

```bash
fhfhfh
```

**Expected**:
- List of stored commands appears in interactive UI
- Different colors for different command types
- Keyboard navigation works (up/down arrows)
- Pressing Enter on a command executes it

**Manual Steps**:
1. Run `fhfhfh`
2. Use arrow keys to navigate to "echo hello"
3. Press Enter
4. **Expected**: Command executes and shows "hello" in output

**Test Cancellation**:
1. Run `fhfhfh`
2. Press Ctrl+C
3. **Expected**: Returns to prompt cleanly

---

### Test 7: Remove Command
**Purpose**: Test command removal functionality

```bash
fhfhfh --remove
```

**Expected**:
- Shows interactive list of stored commands
- Prompt asks for confirmation (y/n)

**Manual Steps**:
1. Run `fhfhfh --remove`
2. Select a command (e.g., "echo hello")
3. When prompted, type `y` and press Enter
4. **Expected**: Command is removed, success message shown

Test Cancellation:
1. Run `fhfhfh --remove`
2. Select a command
3. Type `n` (or anything other than 'y')
4. **Expected**: Removal cancelled, returns to prompt

**Verify Removal**:
```bash
fhfhfh --list
```
**Expected**: Removed command no longer appears in the list

---

## Edge Case Tests

### Test 8: Add Duplicate Command
**Purpose**: Test behavior when adding the same command twice

```bash
fhfhfh --addcli "python --help"
```

Do this twice. **Expected**: Both commands should be added (allows duplicates for now)

---

### Test 9: Add Invalid Command
**Purpose**: Test error handling

```bash
fhfhfh --addcli "nonexistentcommandxyz"
```

**Expected**:
- Warning about help not being available
- Option to continue or cancel

If continuing:
```
Prompt: Continue adding command without help info? (y/n)
```
- Type `y`: Command added without help text
- Type `n`: Addition cancelled

---

### Test 10: Empty Storage
**Purpose**: Test behavior with no commands stored

**Setup**: Delete storage file or remove all commands

```bash
fhfhfh --remove
```

**Expected**: Message "No commands to remove. Storage is empty."

```bash
fhfhfh
```

**Expected**: Message directing user to add commands using --addcli

---

### Test 11: Keyboard Interrupt Handling
**Purpose**: Test Ctrl+C handling at various points

Test A: During add command
```bash
fhfhfh --addcli "claude --help"
```
Press Ctrl+C while help is being retrieved

Test B: During interactive selection
```bash
fhfhfh
```
Press Ctrl+C when list is displayed

**Expected for both**: Clean exit back to prompt

---

## Installation Tests Continued

### Test 12: Global Command Availability
**Purpose**: Verify command works from any directory

```bash
cd /tmp  # or any directory outside project
fhfhfh --list
```

**Expected**: Same output as when run from project directory

---

### Test 13: Reinstall Test
**Purpose**: Verify installation can be updated

```bash
cd fhfhfh-project
pip install -e .
```

**Expected**: Successfully reinstalls without errors

---

## Command Execution Tests

### Test 14: Execute Various Command Types
**Purpose**: Verify commands actually execute correctly

Test A: Safe command
```bash
fhfhfh  # Select "echo hello"
```
**Expected**: Shows "hello" in console

Test B: Another command (if added)
```bash
fhfhfh  # Select "python --version"
```
**Expected**: Shows Python version

Test C: Multi-word command
```bash
fhfhfh  # Select "claude --help"
```
**Expected**: Shows Claude help output

---

## Color and Display Tests

### Test 15: Visual Verification
**Purpose**: Ensure colors appear correctly

```bash
fhfhfh
```

**Check for**:
- Different colors for different command types (if colorama is working)
- Clear, readable text
- Proper alignment
- No garbled characters

Test in different terminals if possible:
- Windows Command Prompt (cmd.exe)
- Windows Terminal
- Git Bash
- PowerShell

---

## Storage Tests

### Test 16: Verify Storage Integrity
**Purpose**: Check that storage is working correctly

View the storage file:
```bash
cat ~/.fhfhfh/fhfhfh.json  # or: type %USERPROFILE%\.fhfhfh\fhfhfh.json
```

**Expected**: Valid JSON with proper structure:
```json
[
    {
        "command": "claude --help",
        "command_type": "claude",
        "help_text": "Help output here",
        "timestamp": "2025-12-19-10-30"
    }
]
```

---

### Test 17: Manual Storage Edit
**Purpose**: Test error handling for malformed storage

**Caution**: Make a backup first!

```bash
cp ~/.fhfhfh/fhfhfh.json ~/.fhfhfh/fhfhfh.json.backup
```

Edit the file and introduce invalid JSON:
```bash
echo "invalid json" > ~/.fhfhfh/fhfhfh.json
```

Then run:
```bash
fhfhfh --list
```

**Expected**: Error message about invalid storage format (not crash)

**Restore backup**:
```bash
cp ~/.fhfhfh/fhfhfh.json.backup ~/.fhfhfh/fhfhfh.json
```

---

## Performance Tests

### Test 18: Large Command List
**Purpose**: Test with many commands

**Setup**: Add 20-30 commands (can be the same command repeated)

```bash
# Run this multiple times
fhfhfh --addcli "echo test"
```

Then:
```bash
fhfhfh
```

**Expected**: Interactive list displays without lag, navigation is smooth

---

### Test 19: First-Time Startup
**Purpose**: Test behavior when storage doesn't exist

```bash
# Move or delete existing storage
mv ~/.fhfhfh/ ~/.fhfhfh.backup/

fhfhfh --list
```

**Expected**: Empty storage created automatically, "No commands in storage" message

**Restore**:
```bash
rm -rf ~/.fhfhfh/
mv ~/.fhfhfh.backup/ ~/.fhfhfh/
```

---

## Test Checklist Summary

Run this checklist for complete verification:

- [ ] Installation successful
- [ ] `fhfhfh --help` displays correctly
- [ ] Added at least 3 different commands
- [ ] Commands listed with `fhfhfh --list`
- [ ] Interactive UI displays with colors
- [ ] Keyboard navigation works
- [ ] Command executes when Enter pressed
- [ ] Remove command works with 'y' confirmation
- [ ] Remove command cancels with 'n'
- [ ] Ctrl+C cancels operations cleanly
- [ ] Commands add with correct type detection
- [ ] Help text retrieved (when available)
- [ ] Works from any directory
- [ ] Storage file created at ~/.fhfhfh/fhfhfh.json
- [ ] JSON structure is valid
- [ ] Error messages are user-friendly
- [ ] Edge cases handled gracefully

---

## Troubleshooting Guide

### Issue: Command not found after installation
**Solution**:
- Check PATH: `echo $PATH` or `echo %PATH%`
- Reinstall: `pip install -e . --force-reinstall`
- Try: `pip install --user -e .`

### Issue: Colors not displaying correctly
**Solution**:
- Install/reinstall colorama: `pip install --force-reinstall colorama`
- Try different terminal (cmd.exe, Windows Terminal, Git Bash)
- Check terminal color settings

### Issue: Permission errors
**Solution**:
- Check file permissions: `ls -la ~/.fhfhfh/`
- Delete and recreate: `rm -rf ~/.fhfhfh/` (will delete all stored commands)
- On Windows, ensure user has write access to %USERPROFILE%

### Issue: Command fails to execute
**Solution**:
- Verify command works standalone: run it directly in terminal
- Check PATH: Some commands may not be in PATH
- Check storage: `fhfhfh --list` to verify command is correct

### Issue: Tests failing
**Note**: 4 tests are expected to fail on Windows/MSYS due to terminal/console environment limitations with prompt_toolkit. This is a known limitation and does not affect core functionality.

Core module tests (storage, type detection, help retrieval) should all pass.

---

## Post-Testing Cleanup

After testing is complete:

1. Verify installation is clean:
```bash
pip show fhfhfh
```

2. If needed, uninstall:
```bash
pip uninstall fhfhfh
```

3. Storage directory can be kept or removed:
```bash
rm -rf ~/.fhfhfh/  # WARNING: Deletes all stored commands!
```

---

## Success Criteria

The project is ready for release when:
- [ ] All items in Test Checklist are verified
- [ ] Installation works on target systems (Windows, macOS, Linux)
- [ ] User can successfully add, list, execute, and remove commands
- [ ] Interactive UI is responsive and intuitive
- [ ] Error handling is graceful and informative
- [ ] Core tests pass (storage, type detection, help retrieval)
- [ ] Documented limitations are understood (Windows test environment)

---

## Additional Feature Verification

### Type Detection Accuracy
Test various command patterns:

```bash
fhfhfh --addcli "git status"
fhfhfh --addcli "npm install"
fhfhfh --addcli "python test.py"
fhfhfh --addcli "./build.sh"
fhfhfh --addcli "docker run"
fhfhfh --addcli "java -version"
```

Verify correct types with:
```bash
fhfhfh --list
```

**Expected**:
- git → type: git
- npm → type: npm
- python → type: python
- ./build.sh → type: build.sh or script
- docker → type: docker
- java → type: java

### Color Coding
Verify in interactive UI that different command types show different colors.

---

## Reporting Issues

When reporting issues, include:
1. Operating system and version
2. Python version (`python --version`)
3. Terminal program used
4. Steps to reproduce
5. Expected vs actual behavior
6. Any error messages (copy full traceback if available)
7. Output of `fhfhfh --list` (if applicable)
