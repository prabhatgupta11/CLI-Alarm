import unittest
from datetime import datetime, timedelta

from alarm_clock.core import (
    AlarmInputError,
    format_remaining,
    next_occurrence,
    parse_duration,
)


class ParseDurationTests(unittest.TestCase):
    def test_parses_single_and_compound_durations(self):
        self.assertEqual(parse_duration("10m"), timedelta(minutes=10))
        self.assertEqual(parse_duration("1h20m5s"), timedelta(hours=1, minutes=20, seconds=5))

    def test_rejects_invalid_and_zero_durations(self):
        for value in ("", "10", "1x", "0s", "-5m", "1m later"):
            with self.subTest(value=value):
                with self.assertRaises(AlarmInputError):
                    parse_duration(value)


class NextOccurrenceTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 7, 7, 10, 30, 15)

    def test_uses_today_for_a_future_time(self):
        self.assertEqual(
            next_occurrence("11:00", self.now),
            datetime(2026, 7, 7, 11, 0),
        )

    def test_uses_tomorrow_for_a_past_time(self):
        self.assertEqual(
            next_occurrence("09:00", self.now),
            datetime(2026, 7, 8, 9, 0),
        )

    def test_accepts_seconds(self):
        self.assertEqual(
            next_occurrence("10:30:20", self.now),
            datetime(2026, 7, 7, 10, 30, 20),
        )

    def test_rejects_invalid_time(self):
        with self.assertRaises(AlarmInputError):
            next_occurrence("25:00", self.now)


class FormatRemainingTests(unittest.TestCase):
    def test_rounds_up_and_clamps_at_zero(self):
        self.assertEqual(format_remaining(61.01), "00:01:02")
        self.assertEqual(format_remaining(-1), "00:00:00")


if __name__ == "__main__":
    unittest.main()

