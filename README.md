# LTX-2 Prompt Master

A local Flask interface for turning a user's original idea and optional reference image into a cinematic LTX-2.3 / Sulphur 2 generation prompt using Qwen3-VL through `llama-cpp-python`.

## Prompt behaviour

- Every output begins with an untimestamped **Untimestamped opening visual description**, with or without an uploaded image.
- With an image, that opening description accurately describes the visible image.
- Without an image, it describes only the opening visual state supported by the user's written prompt.
- The opening visual description is context, never a timed event, and has no heading.
- Uses timestamped events for multiple distinct developments; simple continuous actions and static scenes remain untimestamped.
- Calculates event timing from the action and dialogue rather than dividing the duration into equal blocks.
- An optional user-specified duration is a hard upper limit. A sequence may naturally finish earlier; it is never padded with invented events.
- Preserves the original story, characters, actions and supplied dialogue.
- Keeps camera direction, subject movement, expressions, sound and continuity relevant to the supplied idea.
- Returns only the final generation prompt, without captions, JSON, analysis or extra sections.

## Run

```bash
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:7888`, load the configured local model, enter a video idea, optionally attach an image and optionally set a duration.

## Tests

```bash
python -m unittest discover -s tests -v
```

Model paths and llama.cpp inference settings remain in `management/settings.py`.
