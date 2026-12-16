import re
from dataclasses import dataclass

STAMP = re.compile(r"\[(\d{2}:\d{2}:\d{2}|\d{2}:\d{2})\s+–\s+(\d{2}:\d{2}:\d{2}|\d{2}:\d{2})\]")


@dataclass(frozen=True)
class Segment:
    start: int
    end: int
    description: str


def to_seconds(value: str) -> int:
    parts = [int(x) for x in value.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        if seconds >= 60:
            raise ValueError("Seconds must be below 60.")
        return minutes * 60 + seconds
    if len(parts) == 3:
        hours, minutes, seconds = parts
        if minutes >= 60 or seconds >= 60:
            raise ValueError("Minutes and seconds must be below 60.")
        return hours * 3600 + minutes * 60 + seconds
    raise ValueError("Invalid timestamp.")


def validate_timeline(text: str, duration_seconds: int | None = None) -> list[Segment]:
    """Validate timestamped events when present; simple continuous prompts need no timeline."""
    matches = list(STAMP.finditer(text))
    if not matches:
        return []

    segments = []
    for index, match in enumerate(matches):
        start_text, end_text = match.groups()
        start, end = to_seconds(start_text), to_seconds(end_text)
        if end <= start:
            raise ValueError("Timeline intervals must have positive duration.")
        if duration_seconds is not None and end > duration_seconds:
            raise ValueError("Timeline exceeds requested duration.")
        if (start >= 3600 or end >= 3600) and (len(start_text) != 8 or len(end_text) != 8):
            raise ValueError("Use HH:MM:SS when the timeline reaches one hour or longer.")
        next_start = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        description = text[match.end():next_start].strip(" \n\t,;.")
        if not description:
            raise ValueError("Every timestamp must be followed by an event description.")
        segments.append(Segment(start, end, description))

    if segments[0].start != 0:
        raise ValueError("The first timestamped event must normally begin at 00:00.")
    for previous, current in zip(segments, segments[1:]):
        if current.start < previous.start:
            raise ValueError("Timeline intervals are not chronological.")
        if current.start < previous.end:
            raise ValueError("Timeline intervals overlap.")
    return segments


def extract_timeline(text: str) -> str:
    first = STAMP.search(text)
    return text[first.start():] if first else ""
