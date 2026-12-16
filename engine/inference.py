import base64
import mimetypes
from pathlib import Path

from management import settings
from prompts.system_prompt import SULPHUR2_PROMPT_SYSTEM


def _image_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def generate(llm, prompt: str, duration: int, image_path=None, options=None):
    options = options or {}
    brief = f"""User's video idea:
{prompt}

Exact requested duration: {duration} seconds.
Visual style: {options.get('style', 'Natural cinematic')}
Mood: {options.get('mood', 'As appropriate to the prompt')}
Camera direction: {options.get('camera', 'Choose motivated camera movement')}
Lighting: {options.get('lighting', 'Physically coherent cinematic lighting')}

Write the directly usable Sulphur 2 prompt now. The Scene Description must come first, followed by the Timestamped Sequence. The sequence must cover exactly 0 to {duration} seconds."""
    content = [{"type": "text", "text": brief}]
    if image_path:
        content.append({"type": "image_url", "image_url": {"url": _image_url(image_path)}})

    result = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SULPHUR2_PROMPT_SYSTEM},
            {"role": "user", "content": content},
        ],
        max_tokens=settings.MAX_TOKENS,
        temperature=settings.TEMPERATURE,
        top_p=settings.TOP_P,
        repeat_penalty=settings.REPEAT_PENALTY,
    )
    return result["choices"][0]["message"]["content"].strip()
