import unittest
from engine.timeline import validate_timeline, format_range, extract_timeline


class TimelineTests(unittest.TestCase):
    def test_single_paragraph_timestamps(self):
        caption = "A woman stands in a garden. [00:00 – 00:03] She turns toward camera. [00:03 – 00:06] She smiles."
        self.assertEqual(len(validate_timeline(extract_timeline(caption), 6)), 2)

    def test_long_duration(self):
        text = "[00:00:00 – 00:30:00] First action. [00:30:00 – 01:00:00] Second action."
        self.assertEqual(len(validate_timeline(text, 3600)), 2)

    def test_reject_gap(self):
        with self.assertRaises(ValueError):
            validate_timeline("[00:00 – 00:02] A. [00:03 – 00:06] B.", 6)

    def test_reject_overrun(self):
        with self.assertRaises(ValueError):
            validate_timeline("[00:00 – 00:07] A.", 6)

    def test_reject_missing_action(self):
        with self.assertRaises(ValueError):
            validate_timeline("[00:00 – 00:03] [00:03 – 00:06] B.", 6)

    def test_format_hour(self):
        self.assertEqual(format_range(0, 3600, 3600), "[00:00:00 – 01:00:00]")


if __name__ == "__main__":
    unittest.main()
