# Alarm

A focused, dependency-free alarm clock for the command line. Set an alarm for a
duration or for the next occurrence of a local clock time, keep the process in
the foreground, and get an audible terminal bell plus a clear message.

## Requirements refined with AI

The prompt deliberately leaves the product undefined. Before implementation, I
used AI as a design partner and settled on these user stories:

1. As a terminal user, I can set an alarm relative to now (`10m`, `1h20m`).
2. I can set an alarm for the next occurrence of a local 24-hour time.
3. I can see when it will ring and, in an interactive terminal, a live countdown.
4. I can attach a message, silence the bell, or cancel safely with `Ctrl-C`.
5. Invalid input fails immediately with an actionable error and non-zero exit code.

### Scope decisions

This is intentionally a **foreground, single-alarm process**. A background
daemon, recurring schedules, persistence, snoozing, and platform audio would
require lifecycle management and OS-specific behavior. For a 30-minute exercise,
those features would dilute the core promise: calculate the correct time, wait
reliably, and notify the user. Running multiple alarms is still possible by
opening multiple terminals.

The implementation uses only Python's standard library. Domain calculations live
outside the CLI so they can be tested deterministically.

## Install and run

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

alarm in 10m
alarm in 5s --message "Check the oven"
alarm at 07:30 --message "Morning stand-up"
alarm at 19:30:15 --no-bell
```

Without installation:

```bash
PYTHONPATH=src python -m alarm_clock.cli in 5s
```

Times are interpreted in the machine's local timezone. If an `at` time has
already passed (or exactly equals the current time), the alarm is scheduled for
the following day.

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The test suite covers compound duration parsing, malformed input, day-boundary
scheduling, optional seconds, display formatting, CLI error codes, and interrupt
handling.

## Engineering notes

- `argparse` provides discoverable help and conventional exit behavior.
- The wait loop sleeps for at most one second (or the remaining fraction), which
  avoids busy-waiting while keeping the display responsive.
- Output adapts to its environment: interactive terminals get an updating
  countdown; redirected output gets one stable “alarm set” line.
- `Ctrl-C` maps to exit code 130, the conventional shell code for `SIGINT`.
- The terminal bell (`\a`) is portable but depends on terminal settings; the
  visual message is always printed.

## AI collaboration and review

AI helped turn the open prompt into explicit requirements, identify the smallest
useful architecture, draft the implementation, and enumerate edge cases. I
reviewed that output by checking:

- whether “next occurrence” handles past and equal times;
- whether invalid or zero durations can silently create immediate alarms;
- whether redirected output becomes noisy;
- whether interruption produces a useful message and exit status;
- whether the scheduler can oversleep short, fractional final intervals.

Automated tests validate the deterministic logic. A manual smoke test with a
one-second alarm validates the actual wait-and-notify path.

## Possible next steps

If product feedback called for them, the next additions would be recurring
alarms, JSON-file persistence, and a small background worker with explicit
start/stop/status commands. They are left out until the operating model is clear.

