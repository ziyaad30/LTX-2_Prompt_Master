# LTX-2 Prompt Master

A local Flask interface for turning a user's original idea and optional reference image into a cinematic LTX-2.3 / Sulphur 2 generation prompt using Qwen3-VL through `llama-cpp-python`.

## Prompt behaviour

- Preserves the original story, characters, actions and supplied dialogue.
- With an image, begins with an untimestamped **Initial visual reference** describing only visible content.
- Uses timestamped events for multiple distinct developments; simple continuous actions and static scenes remain untimestamped.
- Calculates event timing from the action and dialogue rather than dividing the duration into equal blocks.
- An optional user-specified duration is a hard upper limit. A sequence may naturally finish earlier; it is never padded with invented events.
- Keeps camera direction, subject movement, expressions, sound and continuity relevant to the supplied idea.
- Returns only the final generation prompt: no caption, JSON, analysis, or separate negative-prompt section.

## Run

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask app:

```bash
python main.py
```

Open `http://127.0.0.1:7860`, load the configured local model, enter a video idea, optionally attach an image and optionally set a duration.

## Tests

```bash
python -m unittest discover -s tests -v
```

Model paths and llama.cpp inference settings remain in `management/settings.py`.
