import re

from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline

NEGATIVE_SECTION = re.compile(r"^\s*(?:negative prompt|negative_prompt)\s*:", re.IGNORECASE | re.MULTILINE)


def _validate_output(output, duration, image_path):
    if not output:
        raise ValueError("The model returned an empty prompt.")
    if NEGATIVE_SECTION.search(output):
        raise ValueError("Do not output a separate negative-prompt section.")

    if image_path:
        if not output.startswith("Initial visual reference:"):
            raise ValueError("With an image, output must begin with 'Initial visual reference:'.")
        first_stamp = re.search(r"\[\d{2}:\d{2}(?::\d{2})?\s+–", output)
        first_line_end = output.find("\\n")
        if first_stamp and (first_line_end < 0 or first_stamp.start() < first_line_end):
            raise ValueError("Keep the untimestamped initial image description separate from video events.")
    elif output.startswith("Initial visual reference:"):
        raise ValueError("Do not invent an initial image description when no image was supplied.")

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
                    + " Follow the system instructions exactly. Do not add filler events "
                    "or force timestamps onto a simple continuous action."
                )
    raise ValueError("LTX-2.3 prompt validation failed after one retry: " + str(last_error))
