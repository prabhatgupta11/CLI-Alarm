import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from alarm_clock.cli import main


class CliTests(unittest.TestCase):
    def test_invalid_duration_returns_usage_error(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            result = main(["in", "eventually"])
        self.assertEqual(result, 2)
        self.assertIn("positive duration", stderr.getvalue())

    @patch("alarm_clock.cli.wait_for_alarm")
    def test_relative_alarm_is_scheduled(self, wait_for_alarm):
        result = main(["in", "5m", "--message", "Tea"])
        self.assertEqual(result, 0)
        self.assertEqual(wait_for_alarm.call_args.args[1], "Tea")
        self.assertTrue(wait_for_alarm.call_args.kwargs["bell"])

    @patch("alarm_clock.cli.wait_for_alarm", side_effect=KeyboardInterrupt)
    def test_interrupt_returns_shell_interrupt_code(self, _wait_for_alarm):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            result = main(["in", "5m"])
        self.assertEqual(result, 130)
        self.assertIn("cancelled", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
