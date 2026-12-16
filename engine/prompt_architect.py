import re

from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline


# Multiple independent kinds of progression indicate distinct video events.
_EVENT_GROUPS = (
    r"\b(?:then|after(?:wards)?|before|by the time|once|finally|next)\b",
    r"\b(?:camera|shot|framing)\b.{0,100}\b(?:begins?|starts?|moves?|tracks?|pans?|tilts?|pushes?|pulls?|reaches?)\b",
    r"\b(?:speaks?|says?|asks?|replies?|whispers?|shouts?|laughs?|chuckles?)\b",
    r"\b(?:turns?|shifts?|walks?|runs?|reaches?|raises?|lowers?|looks?|smiles?|reacts?|nods?|gestures?)\b",
)


def _requires_timestamps(text):
    return sum(bool(re.search(pattern, text, re.IGNORECASE | re.DOTALL)) for pattern in _EVENT_GROUPS) >= 2


def _validate_output(output, duration, image_path):
    if not output:
        raise ValueError("The model returned an empty prompt.")
    if output.lower().startswith("initial visual reference:"):
        raise ValueError("Do not output an Initial visual reference heading; begin directly with the visual description.")

    first_stamp = re.search(r"\[\d{2}:\d{2}(?::\d{2})?\s+–", output)
    first_line_end = output.find("\n")
    if first_stamp and (first_line_end < 0 or first_stamp.start() < first_line_end):
        raise ValueError("The initial visual reference must be separate and untimestamped.")

    timeline = extract_timeline(output)
    if not timeline and _requires_timestamps(output):
        raise ValueError(
            "This prompt contains multiple distinct actions, camera developments, or dialogue/reaction events. "
            "Add a chronological timestamped section for each distinct event after the untimestamped opening visual reference."
        )
    validate_timeline(timeline, duration)
    return output


def create_prompt(llm, prompt, duration=None, image_path=None, options=None):
    last_error = None
    original_prompt = prompt
    for attempt in range(2):
        try:
            output = generate(llm, prompt, duration, image_path, options).strip()
            return {"prompt": _validate_output(output, duration, image_path)}
        except (ValueError, TypeError) as exc:
            last_error = str(exc)
            if attempt == 0:
                prompt = (
                    original_prompt + "\n\nCORRECTION REQUIRED: " + last_error
                    + " Preserve the untimestamped opening visual reference, then put every distinct event "
                    "in chronological [START TIME – END TIME] sections. Do not combine separate camera "
                    "developments, actions, dialogue, or reactions into one untimestamped paragraph. "
                    "Do not add filler events."
                )
    raise ValueError("LTX-2.3 prompt validation failed after one retry: " + str(last_error))
