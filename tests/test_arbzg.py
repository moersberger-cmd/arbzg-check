import unittest
from datetime import datetime
from arbzg_check import Shift, check_shift, check_rest_period, required_break_minutes


class TestArbZG(unittest.TestCase):
    def test_break_thresholds(self):
        self.assertEqual(required_break_minutes(360), 0)
        self.assertEqual(required_break_minutes(361), 30)
        self.assertEqual(required_break_minutes(541), 45)
        self.assertEqual(required_break_minutes(271, is_youth=True), 30)
        self.assertEqual(required_break_minutes(361, is_youth=True), 60)

    def test_valid_8h_shift(self):
        s = Shift(datetime(2026, 12, 10, 8, 0), datetime(2026, 12, 10, 16, 30), break_minutes=30)
        self.assertEqual(check_shift(s), [])

    def test_over_10h_and_short_break(self):
        s = Shift(datetime(2026, 12, 10, 7, 0), datetime(2026, 12, 10, 18, 0), break_minutes=30)
        codes = {f.code for f in check_shift(s)}
        self.assertIn("BREAK_TOO_SHORT", codes)
        self.assertIn("MAX_DAILY_HOURS_EXCEEDED", codes)

    def test_rest_period_violation(self):
        s1 = Shift(datetime(2026, 12, 10, 14, 0), datetime(2026, 12, 10, 23, 0), break_minutes=30)
        s2 = Shift(datetime(2026, 12, 11, 8, 0), datetime(2026, 12, 11, 16, 30), break_minutes=30)
        res = check_rest_period(s1, s2)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].code, "REST_PERIOD_TOO_SHORT")


if __name__ == "__main__":
    unittest.main()
