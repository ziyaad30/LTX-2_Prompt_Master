import unittest
from unittest.mock import patch

from engine.prompt_architect import create_prompt


SIMPLE = "A close-up of a candle flame flickering in a dark room."
TIMED_EARLY_FINISH = (
    "[00:00 – 00:03] A woman walks through the doorway. "
    "[00:03 – 00:05] She pauses and looks toward the window."
)
IMAGE_PROMPT = (
    "Initial visual reference: A woman with short dark hair stands beside a red car "
    "on a wet street at night, wearing a long beige coat.\n\n"
    "[00:00 – 00:03] She turns toward the car and reaches for its door."
)


class PromptArchitectTests(unittest.TestCase):
    @patch("engine.prompt_architect.generate", return_value=SIMPLE)
    def test_simple_continuous_action_needs_no_timestamps(self, _generate):
        result = create_prompt(object(), "A candle flickers", 6)
        self.assertEqual(result["prompt"], SIMPLE)

    @patch("engine.prompt_architect.generate", return_value=TIMED_EARLY_FINISH)
    def test_timeline_may_finish_before_duration_without_filler(self, _generate):
        result = create_prompt(object(), "A woman enters and pauses", 8)
        self.assertEqual(result["prompt"], TIMED_EARLY_FINISH)

    @patch("engine.prompt_architect.generate", return_value=IMAGE_PROMPT)
    def test_image_description_precedes_timestamped_events(self, _generate):
        result = create_prompt(object(), "She opens the car door", 3, image_path="ref.png")
        self.assertEqual(result["prompt"], IMAGE_PROMPT)

    @patch("engine.prompt_architect.generate", return_value="[00:00 – 00:04] Action.")
    def test_image_requires_untimestamped_visual_reference(self, _generate):
        with self.assertRaisesRegex(ValueError, "failed after one retry"):
            create_prompt(object(), "Action", 4, image_path="ref.png")

    @patch("engine.prompt_architect.generate", return_value="Initial visual reference: A room.")
    def test_image_prompt_can_be_one_continuous_action_without_timestamps(self, _generate):
        result = create_prompt(object(), "A static room", 6, image_path="ref.png")
        self.assertEqual(result["prompt"], "Initial visual reference: A room.")

    @patch("engine.prompt_architect.generate", return_value="[00:00 – 00:07] Action.")
    def test_rejects_timestamp_beyond_duration(self, _generate):
        with self.assertRaisesRegex(ValueError, "failed after one retry"):
            create_prompt(object(), "Action", 6)

    @patch("engine.prompt_architect.generate", return_value="[00:00 – 00:02] Action.\\nNegative Prompt: blur")
    def test_rejects_separate_negative_prompt_section(self, _generate):
        with self.assertRaisesRegex(ValueError, "failed after one retry"):
            create_prompt(object(), "Action", 2)

    @patch("engine.prompt_architect.generate", return_value="[00:00 – 00:03] First. [00:02 – 00:04] Second.")
    def test_rejects_overlapping_intervals(self, _generate):
        with self.assertRaisesRegex(ValueError, "failed after one retry"):
            create_prompt(object(), "Two events", 4)


if __name__ == "__main__":
    unittest.main()
