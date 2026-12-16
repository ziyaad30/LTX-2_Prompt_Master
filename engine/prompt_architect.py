import json

from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline


def create_prompt(llm, prompt, duration, image_path=None, options=None):
    errors = []
    current_prompt = prompt
    for attempt in range(2):
        result = generate(llm, current_prompt, duration, image_path, options)
        caption = result["caption"].strip()
        structured = result["structured"]
        try:
            if len(caption) > 1000:
                raise ValueError("Caption must be under 1000 characters.")
            timeline = extract_timeline(caption)
            validate_timeline(timeline, duration)
            if not isinstance(structured, dict):
                raise ValueError("Structured output must be a JSON object.")
            if structured.get("caption") != caption:
                raise ValueError("Structured JSON caption must preserve the original caption verbatim.")
            if structured.get("duration") != duration:
                raise ValueError("Structured JSON duration does not match the requested duration.")
            required = {"comprehensive_description", "prominent_elements", "camera_info"}
            if not required.issubset(structured):
                raise ValueError("Structured JSON is missing required Sulphur 2 fields.")
            if "negative_prompt" in structured or "audio" in structured:
                raise ValueError("Structured JSON must not contain negative-prompt or audio fields.")
            return {"caption": caption, "structured": structured, "raw": json.dumps(structured, ensure_ascii=False, indent=2)}
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            errors.append(str(exc))
            current_prompt = (
                prompt + "\n\nCORRECTION REQUIRED: Previous caption/JSON failed validation: "
                + str(exc) + f". Regenerate the one-paragraph caption with a complete continuous timeline "
                f"from 0 to exactly {duration} seconds, then produce matching structured JSON."
            )
    raise ValueError("Sulphur 2 prompt validation failed after one retry: " + "; ".join(errors))
