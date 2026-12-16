import base64
import json
import mimetypes
from pathlib import Path

from management import settings
from prompts.system_prompt import CAPTION_SYSTEM_PROMPT, STRUCTURE_SYSTEM_PROMPT


def _image_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def _chat(llm, system_prompt, user_content, temperature=None):
    result = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        max_tokens=settings.MAX_TOKENS,
        temperature=settings.TEMPERATURE if temperature is None else temperature,
        top_p=settings.TOP_P,
        repeat_penalty=settings.REPEAT_PENALTY,
    )
    return result["choices"][0]["message"]["content"].strip()


def generate(llm, prompt: str, duration: int, image_path=None, options=None):
    options = options or {}
    brief = f"""Video idea:
{prompt}

Exact requested duration: {duration} seconds.
Visual style: {options.get('style', 'Natural cinematic')}
Mood: {options.get('mood', 'As appropriate to the prompt')}
Camera direction: {options.get('camera', 'Choose motivated camera movement')}
Lighting: {options.get('lighting', 'Physically coherent cinematic lighting')}

Write the single-paragraph caption now. Every action must have timestamps covering exactly 0 through {duration} seconds."""
    content = [{"type": "text", "text": brief}]
    if image_path:
        content.append({"type": "image_url", "image_url": {"url": _image_url(image_path)}})

    caption = _chat(llm, CAPTION_SYSTEM_PROMPT, content)
    structure_request = (
        f"Requested duration: {duration} seconds.\n"
        "Convert this exact caption into the required JSON object. Preserve the caption verbatim. "
        "Do not introduce audio fields or a negative prompt.\n\nCAPTION:\n" + caption
    )
    structured = _chat(llm, STRUCTURE_SYSTEM_PROMPT, structure_request, temperature=0.1)
    # Strip only accidental outer markdown fences; JSON parsing remains strict.
    if structured.startswith("```"):
        structured = structured.split("\n", 1)[-1]
        if structured.endswith("```"):
            structured = structured[:-3].strip()
    return {"caption": caption, "structured": json.loads(structured)}
