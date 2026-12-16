import unittest
from unittest.mock import patch

from engine.prompt_architect import create_prompt


VALID = (
    "Scene Description:\nA woman in a red coat stands on a rainy city street at night. "
    "Neon signs reflect in the wet pavement.\n\n"
    "Timestamped Sequence:\n"
    "[00:00 – 00:03] She walks toward the camera as rain falls. "
    "[00:03 – 00:06] She stops, looks up, and smiles."
)


class PromptArchitectTests(unittest.TestCase):
    @patch("engine.prompt_architect.generate", return_value=VALID)
    def test_returns_direct_sulphur_prompt(self, _generate):
        result = create_prompt(object(), "A woman walks in rain", 6)
        self.assertEqual(result["prompt"], VALID)

    @patch("engine.prompt_architect.generate", return_value="Caption: A scene.")
    def test_rejects_caption_format(self, _generate):
        with self.assertRaisesRegex(ValueError, "failed validation"):
            create_prompt(object(), "A scene", 6)

    @patch("engine.prompt_architect.generate", return_value=VALID + "\n\nNegative Prompt: blur")
    def test_rejects_negative_prompt_section(self, _generate):
        with self.assertRaisesRegex(ValueError, "negative prompt"):
            create_prompt(object(), "A scene", 6)

    @patch("engine.prompt_architect.generate", side_effect=[
        "Scene Description:\nA scene.\n\nTimestamped Sequence:\n[00:00 – 00:02] Action.",
        VALID,
    ])
    def test_retries_invalid_timeline_once(self, generate_mock):
        result = create_prompt(object(), "A scene", 6)
        self.assertEqual(result["prompt"], VALID)
        self.assertEqual(generate_mock.call_count, 2)


if __name__ == "__main__":
    unittest.main()
