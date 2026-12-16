import base64
import mimetypes
from pathlib import Path

from management import settings
from prompts.system_prompt import SYSTEM_PROMPT


def _image_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def generate(llm, prompt: str, duration: int | None = None, image_path=None, options=None):
    options = options or {}
    brief_parts = [f"User's original video idea (preserve its intent and exact dialogue):\n{prompt}"]
    if duration is not None:
        brief_parts.append(
            f"User-specified video duration: {duration} seconds. This is a hard maximum. "
            "Do not extend the timeline beyond it. The final event may finish earlier if the "
            "described action naturally finishes earlier; do not invent filler."
        )

    direction = []
    for key, label in (("style", "Visual style"), ("mood", "Mood"),
                       ("camera", "Camera direction"), ("lighting", "Lighting")):
        value = options.get(key)
        if value and value not in {
            "Natural cinematic", "As appropriate to the prompt",
            "Motivated camera movement", "Cinematic natural lighting",
        }:
            direction.append(f"{label}: {value}")
    if direction:
        brief_parts.append("User-selected creative direction:\n" + "\n".join(direction))

    brief_parts.append(
        "Follow the system instructions exactly. Return only the final generation prompt. "
        "Do not force timestamps onto a single continuous action or static scene."
    )
    content = [{"type": "text", "text": "\n\n".join(brief_parts)}]
    if image_path:
        content.append({"type": "image_url", "image_url": {"url": _image_url(image_path)}})

    result = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        max_tokens=settings.MAX_TOKENS,
        temperature=settings.TEMPERATURE,
        top_p=settings.TOP_P,
        repeat_penalty=settings.REPEAT_PENALTY,
    )
    return result["choices"][0]["message"]["content"].strip()
