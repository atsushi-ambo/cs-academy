# Processes and system calls

## Why

A program needs access to files and devices. The OS shares those resources between runs.
Each running copy has its own PID and state.

## Diagram

```text
log tool (user mode)
    | read request
    v
kernel (checks the request and reads or waits)
    | bytes or error
    v
log tool (continues in user mode)
```

Read the arrows from top to bottom. The request goes into the kernel.
The response returns control and a result to the app when the request finishes.

## Example

Our model starts in ready. The events dispatch, read, input, dispatch, and exit lead to these states.

```text
running -> blocked -> ready -> running -> exited
```

The read waits in this example. A real read can also finish right away.

## Common mistakes

Two runs of the same script have separate PIDs while both are alive.
A blocked process must wait for its event. A ready process is waiting for a CPU turn.
A successful call can return a value of zero.

## Real-world use

When a log tool seems slow, check whether it has work to do or is waiting for disk input.
A script can use the exit status to decide whether its next command should run.

## Summary

The kernel handles system calls, and the scheduler shares CPU time.
A program can have many running copies. A PID names one of them at a time.

### Model explanation

A log tool asks the kernel to read the file. The scheduler can run another process while the tool is blocked. When the data is ready, the tool can become ready for another turn.
