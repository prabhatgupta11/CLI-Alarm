"""Domain logic for parsing and scheduling alarms."""

from __future__ import annotations

import re
from datetime import datetime, timedelta


class AlarmInputError(ValueError):
    """Raised when an alarm time cannot be understood."""


_DURATION_PART = re.compile(r"(\d+)([hms])", re.IGNORECASE)
_MULTIPLIERS = {"h": 3600, "m": 60, "s": 1}


def parse_duration(value: str) -> timedelta:
    """Parse a compact duration such as ``1h20m`` or ``45s``."""
    text = value.strip().lower()
    if not text:
        raise AlarmInputError("duration cannot be empty")

    position = 0
    seconds = 0
    for match in _DURATION_PART.finditer(text):
        if match.start() != position:
            raise AlarmInputError("use a duration such as 10m, 45s, or 1h20m")
        seconds += int(match.group(1)) * _MULTIPLIERS[match.group(2)]
        position = match.end()

    if position != len(text) or seconds <= 0:
        raise AlarmInputError("use a positive duration such as 10m, 45s, or 1h20m")
    return timedelta(seconds=seconds)


def next_occurrence(value: str, now: datetime) -> datetime:
    """Return the next local occurrence of a 24-hour ``HH:MM[:SS]`` time."""
    formats = ("%H:%M", "%H:%M:%S")
    parsed = None
    for fmt in formats:
        try:
            parsed = datetime.strptime(value, fmt).time()
            break
        except ValueError:
            continue
    if parsed is None:
        raise AlarmInputError("use a 24-hour time such as 07:30 or 19:30:15")

    target = now.replace(
        hour=parsed.hour,
        minute=parsed.minute,
        second=parsed.second,
        microsecond=0,
    )
    if target <= now:
        target += timedelta(days=1)
    return target


def format_remaining(seconds: float) -> str:
    """Format a remaining duration without displaying negative values."""
    total = max(0, int(seconds + 0.999))
    hours, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
