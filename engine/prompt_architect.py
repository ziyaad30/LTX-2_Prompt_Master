import re
from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline

def _scene(text: str) -> str:
    match = re.search(r"Scene Description:\s*(.*?)(?=\n\s*Timestamped Sequence:)", text, re.S | re.I)
    return match.group(1).strip() if match else ""

def _negative(text: str) -> str:
    match = re.search(r"Negative Prompt:\s*(.*)$", text, re.S | re.I)
    return match.group(1).strip() if match else ""

def create_prompt(llm, prompt, duration, image_path=None, options=None):
    errors = []
    for attempt in range(2):
        result = generate(llm, prompt, duration, image_path, options)
        scene, timeline = _scene(result), extract_timeline(result)
        try:
            if not scene: raise ValueError("Scene Description must be present before the timeline.")
            validate_timeline(timeline, duration)
            return {"scene": scene, "timeline": timeline, "negative": _negative(result), "raw": result}
        except ValueError as exc:
            errors.append(str(exc))
            prompt = (prompt + "\n\nCORRECTION REQUIRED: Previous output failed validation: " +
                      str(exc) + ". Regenerate with a complete, continuous, correctly formatted timeline.")
    raise ValueError("Timeline validation failed after one retry: " + "; ".join(errors))
