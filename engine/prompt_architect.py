import re

from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline


def _validate_output(output, duration, image_path):
    if not output:
        raise ValueError("The model returned an empty prompt.")
    if output.lower().startswith("initial visual reference:"):
        raise ValueError("Do not output an Initial visual reference heading; begin directly with the visual description.")

    first_stamp = re.search(r"\[\d{2}:\d{2}(?::\d{2})?\s+–", output)
    first_line_end = output.find("\n")
    if first_stamp and (first_line_end < 0 or first_stamp.start() < first_line_end):
        raise ValueError("The initial visual reference must be separate and untimestamped.")

    validate_timeline(extract_timeline(output), duration)
    return output


def create_prompt(llm, prompt, duration=None, image_path=None, options=None):
    last_error = None
    for attempt in range(2):
        try:
            output = generate(llm, prompt, duration, image_path, options).strip()
            return {"prompt": _validate_output(output, duration, image_path)}
        except (ValueError, TypeError) as exc:
            last_error = str(exc)
            if attempt == 0:
                prompt = (
                    prompt + "\n\nCORRECTION REQUIRED: " + last_error
                    + " Begin directly with the untimestamped opening visual description, without a heading. "
                    "whether or not an image was supplied. Do not add filler events."
                )
    raise ValueError("LTX-2.3 prompt validation failed after one retry: " + str(last_error))
