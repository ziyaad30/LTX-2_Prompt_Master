import json

from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline


def create_prompt(llm, prompt, duration, image_path=None, options=None):
    errors = []
    current_prompt = prompt
    for attempt in range(2):
        try:
            result = generate(llm, current_prompt, duration, image_path, options)
            caption = result["caption"].strip()
            structured = result["structured"]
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
            if not isinstance(structured.get("comprehensive_description"), dict):
                raise ValueError("comprehensive_description must be a JSON object.")
            if not isinstance(structured.get("prominent_elements"), list):
                raise ValueError("prominent_elements must be a JSON array.")
            if not isinstance(structured.get("camera_info"), dict):
                raise ValueError("camera_info must be a JSON object.")
            if "negative_prompt" in structured or "audio" in structured:
                raise ValueError("Structured JSON must not contain negative-prompt or audio fields.")
            return {
                "caption": caption,
                "structured": structured,
                "raw": json.dumps(structured, ensure_ascii=False, indent=2),
            }
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            errors.append(str(exc))
            current_prompt = (
                prompt + "\n\nCORRECTION REQUIRED: Previous caption/JSON failed validation: "
                + str(exc) + f". Regenerate the one-paragraph caption with a complete continuous timeline "
                f"from 0 to exactly {duration} seconds, then produce matching valid Sulphur 2 JSON."
            )
    raise ValueError("Sulphur 2 prompt validation failed after one retry: " + "; ".join(errors))
