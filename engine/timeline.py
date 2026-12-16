import re
from dataclasses import dataclass

STAMP = re.compile(r"^\[(\d{2}:\d{2}|\d{2}:\d{2}:\d{2})\s+–\s+(\d{2}:\d{2}|\d{2}:\d{2}:\d{2})\]$")

@dataclass(frozen=True)
class Segment:
    start: int
    end: int
    heading: str

def to_seconds(value: str) -> int:
    parts = [int(x) for x in value.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        if seconds >= 60: raise ValueError("Seconds must be below 60.")
        return minutes * 60 + seconds
    if len(parts) == 3:
        hours, minutes, seconds = parts
        if minutes >= 60 or seconds >= 60: raise ValueError("Minutes and seconds must be below 60.")
        return hours * 3600 + minutes * 60 + seconds
    raise ValueError("Invalid timestamp.")

def format_time(seconds: int, long: bool) -> str:
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if long else f"{seconds // 60:02d}:{s:02d}"

def format_range(start: int, end: int, duration: int) -> str:
    long = duration >= 3600
    return f"[{format_time(start, long)} – {format_time(end, long)}]"

def validate_timeline(text: str, duration_seconds: int) -> list[Segment]:
    if duration_seconds <= 0: raise ValueError("Duration must be greater than zero.")
    segments = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("["): continue
        match = STAMP.match(line)
        if not match: raise ValueError(f"Invalid timestamp format: {line}")
        start, end = map(to_seconds, match.groups())
        if end <= start: raise ValueError("Timeline intervals must have positive duration.")
        if end > duration_seconds: raise ValueError("Timeline exceeds requested duration.")
        segments.append(Segment(start, end, line))
    if not segments: raise ValueError("No timestamped sequence was generated.")
    if segments[0].start != 0: raise ValueError("Timeline must begin at zero.")
    for previous, current in zip(segments, segments[1:]):
        if current.start < previous.start: raise ValueError("Timeline intervals are out of chronological order.")
        if current.start < previous.end: raise ValueError("Timeline intervals overlap.")
        if current.start != previous.end: raise ValueError("Timeline contains an unexplained gap.")
    if segments[-1].end != duration_seconds: raise ValueError("Timeline must cover the requested duration exactly.")
    return segments

def extract_timeline(text: str) -> str:
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip().startswith("[")), None)
    return "\n".join(lines[start:]).strip() if start is not None else ""
