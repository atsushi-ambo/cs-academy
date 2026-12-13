# What a program is: source code, interpreter, process

## Why
When a script fails or hangs, you need to know whether the problem is in the text file, the Python interpreter, or the running process.

## Map
```text
hello.py (source code on disk)
   |
   v
python3 (interpreter reads and runs each line)
   |
   v
process (PID 4201, memory in RAM, exit code 0)
```

## Example
```python
program = ["SET score 10", "ADD score 5", "PRINT score"]
```
The file on disk is just text. When an interpreter runs it, the operating system starts a **process** with its own memory and a **PID** (process ID).

## Common mistake
Editing a `.py` file does not change a process that is already running. You must start a new process to run the updated source code.

## At work
Servers check a process's **exit code**. `0` means success, and any non-zero number (like `1` or `2`) means an error.

## Summary
Source code is text on disk. An interpreter executes that text. A process is a live run with its own memory, PID, and exit code.
