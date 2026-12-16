from engine.inference import generate
from engine.timeline import extract_timeline, validate_timeline


def create_prompt(llm, prompt, duration, image_path=None, options=None):
    errors = []
    current_prompt = prompt
    for _attempt in range(2):
        try:
            output = generate(llm, current_prompt, duration, image_path, options).strip()
            if not output.startswith("Scene Description:"):
                raise ValueError("Output must begin with 'Scene Description:'.")
            marker = "Timestamped Sequence:"
            if marker not in output:
                raise ValueError("Output is missing the Timestamped Sequence section.")
            scene, sequence = output.split(marker, 1)
            if not scene[len("Scene Description:"):].strip():
                raise ValueError("Scene Description cannot be empty.")
            validate_timeline(extract_timeline(sequence), duration)
            if "Negative Prompt" in output or "negative_prompt" in output:
                raise ValueError("Sulphur 2 output must not contain a negative prompt.")
            return {"prompt": output}
        except (ValueError, TypeError) as exc:
            errors.append(str(exc))
            current_prompt = (
                prompt + f"\n\nCORRECTION REQUIRED: The previous output failed validation: {exc}. "
                f"Return only Scene Description followed by Timestamped Sequence. "
                f"Make the timestamp intervals continuous from 0 to exactly {duration} seconds."
            )
    raise ValueError("Sulphur 2 prompt validation failed after one retry: " + "; ".join(errors))
