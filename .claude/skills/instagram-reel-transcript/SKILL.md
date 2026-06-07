---
name: instagram-reel-transcript
description: >
  Transcribe any public Instagram reel by URL. Downloads the video via instaloader,
  extracts audio with ffmpeg, and runs OpenAI Whisper locally for transcription.
  Use when the user says 'transcribe this reel,' 'get the transcript of this Instagram video,'
  'what does this reel say,' 'summarize this reel,' or pastes an instagram.com/reel/... URL
  and asks about the content.
metadata:
  version: 1.0.0
  author: Yoan Gosselin
  category: research
  updated: 2026-05-26
---

# instagram-reel-transcript

Pull the transcript from any public Instagram reel. No API key required. Runs Whisper locally on CPU.

## When to Use

- "Transcribe this reel: [url]"
- "What does this Instagram video say? [url]"
- "Summarize this reel: [url]"
- User pastes an `instagram.com/reel/...` or `instagram.com/p/...` URL and asks about the content

## Script

```bash
.claude/skills/instagram-reel-transcript/scripts/transcribe_reel.py <instagram-url-or-shortcode>
```

Optional flags:
- `--model {tiny,base,small,medium,large}` - Whisper model. Default `tiny` (fast on CPU). Use `base` or `small` when accuracy matters.

Accepts:
- Full reel URLs: `https://www.instagram.com/reel/SHORTCODE/`
- Post URLs: `https://www.instagram.com/p/SHORTCODE/`
- Bare shortcodes: `SHORTCODE`

The script is a `uv` single-file script: dependencies (`instaloader`, `openai-whisper`) auto-install on first run into a uv-managed cache. Requires `ffmpeg` on PATH (already installed via Homebrew).

## Output

The script prints JSON to stdout:

```json
{
  "shortcode": "...",
  "url": "https://www.instagram.com/reel/.../",
  "owner": "username",
  "caption": "...",
  "word_count": 123,
  "saved_to": "docs/transcripts/instagram/2026-05-26-SHORTCODE-slug.md",
  "transcript": "..."
}
```

A full markdown copy is always saved to `docs/transcripts/instagram/YYYY-MM-DD-SHORTCODE-[caption-slug].md`.

## Workflow

1. Run the script with the URL the user provided
2. Read the saved markdown file if you need to reference the transcript again
3. Present results following the same rules as the youtube-transcript skill:
   - Short (<500 words): show full text
   - Medium (500-2000): show full text unless summarizing
   - Long (>2000): summarize with bullets, offer full text

## Failure Modes

- **Private account or removed post:** instaloader will raise. Tell the user the reel is not publicly accessible.
- **No audio / silent reel:** Whisper returns empty text. Surface the caption instead and tell the user the reel has no spoken audio.
- **403 on GraphQL:** instaloader retries and falls back to CDN automatically. If it persists, the post may be geo-restricted.

## Notes

- First run is slow because uv installs `openai-whisper` and downloads the Whisper model weights (~75MB for tiny, ~140MB for base)
- Subsequent runs reuse the cached model and dependencies
- All processing is local; no audio leaves the machine
