# YouTube Transcript MCP Server

This project provides a Python MCP stdio server with one tool, `get_youtube_transcript`, which fetches the transcript for a YouTube video from either a full YouTube URL or a bare video ID.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt`

## Install

```bash
pip3 install -r requirements.txt
```

## Run

```bash
python3 server.py
```

The server uses stdio transport through the official Python `mcp` package.

## Tool

Tool name: `get_youtube_transcript`

Input:

```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

Output:

- Plain text transcript
- Timestamps stripped
- Spoken content only

## OpenClaw Configuration

Add this entry to the `servers` array in the `openclaw-mcp-adapter` plugin config inside `~/.openclaw/openclaw.json`:

```json
{
  "name": "youtube-transcript",
  "transport": "stdio",
  "command": "python3",
  "args": ["/Users/jasonkim/Documents/github-repos/youtube-transcript-mcp/server.py"]
}
```
