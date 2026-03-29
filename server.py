from __future__ import annotations

from typing import Any
from urllib.parse import parse_qs, urlparse

from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)


mcp = FastMCP("youtube-transcript")


def extract_video_id(url_or_id: str) -> str:
    value = url_or_id.strip()
    if not value:
        raise ValueError("A YouTube URL or video ID is required.")

    if "://" not in value and "/" not in value and "?" not in value:
        return value

    parsed = urlparse(value)
    host = parsed.netloc.lower()
    path = parsed.path.strip("/")

    if host in {"youtu.be", "www.youtu.be"}:
        if path:
            return path.split("/")[0]
        raise ValueError("Could not extract a video ID from the short YouTube URL.")

    if host in {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
    }:
        if path == "watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if video_id:
                return video_id
        if path.startswith("embed/") or path.startswith("shorts/") or path.startswith(
            "live/"
        ):
            parts = path.split("/")
            if len(parts) >= 2 and parts[1]:
                return parts[1]

    raise ValueError("Input must be a valid YouTube URL or bare video ID.")


def normalize_transcript(transcript: Any) -> str:
    """Join transcript segments into reflowed paragraphs.

    Strategy (fully deterministic, no AI):
    - Collect all segments as cleaned strings.
    - Join consecutive segments with a space UNLESS the previous segment ends
      with sentence-ending punctuation (. ! ?), in which case start a new line.
    - Collapse runs of whitespace within each segment.
    - Strip filler artifacts like music notation [Music], [Applause], etc.
    """
    import re

    FILLER = re.compile(r'^\[.*?\]$', re.IGNORECASE)
    SENTENCE_END = re.compile(r'[.!?]["\')\]]?$')

    raw: list[str] = []
    for item in transcript:
        text = getattr(item, "text", None)
        if text is None and isinstance(item, dict):
            text = item.get("text")
        if not text:
            continue
        cleaned = " ".join(str(text).split())
        if not cleaned or FILLER.match(cleaned):
            continue
        raw.append(cleaned)

    if not raw:
        return ""

    lines: list[str] = []
    current: list[str] = [raw[0]]

    for segment in raw[1:]:
        prev = current[-1]
        if SENTENCE_END.search(prev):
            lines.append(" ".join(current))
            current = [segment]
        else:
            current.append(segment)

    if current:
        lines.append(" ".join(current))

    return "\n\n".join(lines).strip()


@mcp.tool(
    name="get_youtube_transcript",
    description="Fetch the transcript of a YouTube video given its URL or video ID",
)
def get_youtube_transcript(url: str) -> str:
    """Return the transcript text for a YouTube video without timestamps."""
    try:
        video_id = extract_video_id(url)
    except ValueError as exc:
        return f"Error: {exc}"

    try:
        transcript = YouTubeTranscriptApi().fetch(video_id)
    except VideoUnavailable:
        return "Error: The video is unavailable, private, or does not exist."
    except TranscriptsDisabled:
        return "Error: Transcripts are disabled for this video."
    except NoTranscriptFound:
        return "Error: No transcript is available for this video."
    except Exception as exc:
        return f"Error: Unexpected failure while fetching transcript. {exc}"

    content = normalize_transcript(transcript)
    if not content:
        return "Error: Transcript was retrieved but did not contain readable text."

    return content


if __name__ == "__main__":
    mcp.run()
