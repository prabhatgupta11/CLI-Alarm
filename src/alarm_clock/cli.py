"""Command-line interface for the alarm clock."""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from typing import Sequence

from .core import AlarmInputError, format_remaining, next_occurrence, parse_duration


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm",
        description="Set a foreground alarm from your terminal.",
        epilog="Examples: alarm in 10m  |  alarm at 07:30 --message 'Stand up'",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    relative = subparsers.add_parser("in", help="ring after a duration")
    relative.add_argument("duration", help="duration: 10m, 45s, or 1h20m")
    _add_common_arguments(relative)

    absolute = subparsers.add_parser("at", help="ring at the next local time")
    absolute.add_argument("time", help="24-hour local time: HH:MM or HH:MM:SS")
    _add_common_arguments(absolute)
    return parser


def _add_common_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-m", "--message", default="Time's up!", help="message to show")
    parser.add_argument(
        "--no-bell",
        action="store_true",
        help="do not emit the terminal bell when the alarm rings",
    )


def wait_for_alarm(target: datetime, message: str, bell: bool = True) -> None:
    """Display a countdown and block until the target time."""
    interactive = sys.stdout.isatty()
    if not interactive:
        print(f"Alarm set for {target:%Y-%m-%d %H:%M:%S}")

    while True:
        remaining = (target - datetime.now()).total_seconds()
        if remaining <= 0:
            break
        if interactive:
            print(
                f"\rAlarm set for {target:%H:%M:%S}  "
                f"Remaining {format_remaining(remaining)}  (Ctrl-C to cancel)",
                end="",
                flush=True,
            )
        time.sleep(min(1.0, remaining))

    if interactive:
        print("\r" + " " * 78 + "\r", end="")
    prefix = "\a" if bell else ""
    print(f"{prefix}⏰ {message}", flush=True)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    now = datetime.now()
    try:
        if args.command == "in":
            target = now + parse_duration(args.duration)
        else:
            target = next_occurrence(args.time, now)
    except AlarmInputError as error:
        print(f"alarm: error: {error}", file=sys.stderr)
        return 2

    try:
        wait_for_alarm(target, args.message, bell=not args.no_bell)
    except KeyboardInterrupt:
        print("\nAlarm cancelled.")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
