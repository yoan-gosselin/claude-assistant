---
name: youtube-transcript
description: >
  Pull the full transcript from any public YouTube video by URL or video ID.
  Use when the user says 'get transcript from [youtube url],' 'pull the transcript for [video],'
  'summarize this YouTube video [url],' 'what does this video say [url],' 'transcript of [youtube link],'
  'what is this video about [url],' or pastes a YouTube URL and asks about the content.
metadata:
  version: 1.0.0
  author: Yoan Gosselin
  category: research
  updated: 2026-03-19
---

# youtube-transcript

Fetch the transcript from any public YouTube video. No API key required. Works with auto-generated or manual captions.

## When to Use

- "Get the transcript from this video: [url]"
- "Summarize this YouTube video: [url]"
- "What does this video say? [url]"
- "Pull the transcript for [url]"
- User pastes a YouTube URL and asks about the content

## Script

```bash
node .claude/skills/youtube-transcript/scripts/get_transcript.js --url <youtube-url-or-video-id>
```

Accepts:
- Full YouTube URLs: `https://www.youtube.com/watch?v=VIDEO_ID`
- Short URLs: `https://youtu.be/VIDEO_ID`
- Bare video IDs: `VIDEO_ID` (11 characters)

## Workflow

**Getting a transcript:**
1. Run the script with the URL the user provided
2. Output includes word count and clean transcript text
3. Present the transcript -- summarize if over ~2000 words unless the user asked for the full thing

**When the user asks to summarize:**
1. Fetch the transcript first
2. Then summarize inline -- key points, main argument, notable quotes if relevant

**When no transcript is available:**
Tell the user clearly: the video may have captions disabled, be private, or age-restricted. Suggest they check if the video is publicly accessible.

## Output Rules

- Always show the word count at the top
- For short transcripts (<500 words): show the full text
- For medium transcripts (500-2000 words): show full text unless summarizing
- For long transcripts (>2000 words): summarize by default with bullet points, offer to show full text
- Never dump the raw script output verbatim -- clean it up if needed
- No timestamps in output (already stripped by the script)
- Always save a copy of the full transcript to `docs/transcripts/youtube/YYYY-MM-DD-[sanitized-title].md`
  - Sanitize title: lowercase, spaces to hyphens, strip special characters
  - Save the full transcript regardless of how much is shown in the conversation

## Saved File Format

```markdown
# [Video Title]

**URL:** [full YouTube URL]
**Date fetched:** YYYY-MM-DD
**Word count:** [N]

**TLDR:** [2-3 sentence summary of the video]

---

[full transcript text]
```

## No API Key Required

This skill uses no authentication. The `youtube-transcript` npm package fetches captions directly from YouTube's public data.
