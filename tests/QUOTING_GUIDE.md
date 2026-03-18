# Command Quoting Guide for fhfhfh

This guide explains how to properly quote commands when adding them to fhfhfh, especially for commands with special characters.

## PowerShell Quoting

In PowerShell, use **single quotes** around the entire command to prevent the shell from interpreting special characters:

### Basic Example
```powershell
fh --addcli 'python -c "print(\"hello\")"'
```

### Complex Python Command
```powershell
fh --addcli 'python -c "
import sys, platform, os
print(\"Python:\", sys.version)
print(\"Platform:\", platform.system())
"'
```

### Your GPU Info Command
```powershell
fh --addcli 'python -c "
import sys, platform, os, subprocess as sp, shutil, importlib.util as imu
torch = __import__(\"torch\", fromlist=[\"\"]) if imu.find_spec(\"torch\") else None
print(\"===== Conda env:\", os.getenv(\"CONDA_DEFAULT_ENV\"), \"=====\")
print(\"===== Python =====\")
print(\"Python:\", sys.version.split()[0], platform.machine())
print(\"Executable:\", sys.executable)
"'
```

## Key Points

1. **Use single quotes** (`'command'`) around the entire command in PowerShell
2. Escape nested double quotes with backslashes (`\"`)
3. For multi-line commands, use single quotes with newlines inside

## Alternative: Windows Command Prompt (CMD)

If quoting becomes too complex in PowerShell, you can use CMD instead:

```cmd
fh --addcli "python -c ^"import sys; print('hello')^""
```

Or use a batch file for very complex commands.

## Testing Your Command First

Always test your command standalone before adding it:

```powershell
# Test first
python -c "print('hello')"

# Then add it
fh --addcli 'python -c "print(\"hello\")"'
```
