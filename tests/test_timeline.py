import unittest
from engine.timeline import validate_timeline, format_range

class TimelineTests(unittest.TestCase):
    def test_short_duration(self):
        text = "[00:00 – 00:03]\nOpening action\n[00:03 – 00:06]\nClosing action"
        self.assertEqual(len(validate_timeline(text, 6)), 2)

    def test_long_duration(self):
        text = "[00:00:00 – 00:30:00]\nScene one\n[00:30:00 – 01:00:00]\nScene two"
        self.assertEqual(len(validate_timeline(text, 3600)), 2)

    def test_reject_gap(self):
        with self.assertRaises(ValueError):
            validate_timeline("[00:00 – 00:02]\nA\n[00:03 – 00:06]\nB", 6)

    def test_reject_overrun(self):
        with self.assertRaises(ValueError):
            validate_timeline("[00:00 – 00:07]\nA", 6)

    def test_format_hour(self):
        self.assertEqual(format_range(0, 3600, 3600), "[00:00:00 – 01:00:00]")

if __name__ == "__main__":
    unittest.main()
