#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "instaloader>=4.13",
#   "openai-whisper>=20231117",
# ]
# ///
"""Download an Instagram reel, extract audio with ffmpeg, and transcribe with Whisper."""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

import instaloader
import whisper


SHORTCODE_RE = re.compile(r"(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)")


def extract_shortcode(url_or_code: str) -> str:
    url_or_code = url_or_code.strip()
    if "instagram.com" not in url_or_code and "/" not in url_or_code:
        return url_or_code
    m = SHORTCODE_RE.search(url_or_code)
    if not m:
        sys.exit(f"could not extract shortcode from: {url_or_code}")
    return m.group(1)


def fetch_post(shortcode: str):
    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
    )
    return instaloader.Post.from_shortcode(L.context, shortcode)


def download_video(video_url: str, dest: Path) -> None:
    req = urllib.request.Request(video_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
        f.write(r.read())


def extract_audio(video_path: Path, audio_path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-i", str(video_path),
            "-vn",
            "-ar", "16000",
            "-ac", "1",
            "-f", "mp3",
            str(audio_path),
            "-y",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def transcribe(audio_path: Path, model_name: str) -> str:
    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio_path), language="en")
    return result["text"].strip()


def sanitize(s: str, max_len: int = 60) -> str:
    s = re.sub(r"\s+", "-", s.strip().lower())
    s = re.sub(r"[^a-z0-9\-]", "", s)
    return s[:max_len].strip("-") or "untitled"


def save_transcript(
    shortcode: str,
    url: str,
    owner: str,
    caption: str,
    transcript: str,
    repo_root: Path,
) -> Path:
    out_dir = repo_root / "docs" / "transcripts" / "instagram"
    out_dir.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    caption_slug = sanitize(caption[:80]) if caption else "reel"
    fname = f"{today}-{shortcode}-{caption_slug}.md"
    path = out_dir / fname
    word_count = len(transcript.split())
    body = (
        f"# Instagram Reel by @{owner}\n\n"
        f"**URL:** {url}\n"
        f"**Shortcode:** {shortcode}\n"
        f"**Date fetched:** {today}\n"
        f"**Word count:** {word_count}\n\n"
        f"## Caption\n\n{caption or '(no caption)'}\n\n"
        f"---\n\n## Transcript\n\n{transcript}\n"
    )
    path.write_text(body)
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="Instagram reel URL or shortcode")
    parser.add_argument(
        "--model",
        default="tiny",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model (tiny = fastest, large = most accurate)",
    )
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parents[3].parent),
        help="Repo root for saving the transcript (default: repo root)",
    )
    args = parser.parse_args()

    shortcode = extract_shortcode(args.url)
    print(f"shortcode: {shortcode}", file=sys.stderr)

    post = fetch_post(shortcode)
    if not post.is_video:
        sys.exit(f"post {shortcode} is not a video")

    video_url = post.video_url
    caption = post.caption or ""
    owner = post.owner_username
    canonical_url = f"https://www.instagram.com/reel/{shortcode}/"

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        video_path = tmp / "reel.mp4"
        audio_path = tmp / "reel.mp3"
        print("downloading video...", file=sys.stderr)
        download_video(video_url, video_path)
        print("extracting audio...", file=sys.stderr)
        extract_audio(video_path, audio_path)
        print(f"transcribing with whisper-{args.model}...", file=sys.stderr)
        transcript = transcribe(audio_path, args.model)

    repo_root = Path(args.repo_root).resolve()
    saved = save_transcript(shortcode, canonical_url, owner, caption, transcript, repo_root)

    result = {
        "shortcode": shortcode,
        "url": canonical_url,
        "owner": owner,
        "caption": caption,
        "word_count": len(transcript.split()),
        "saved_to": str(saved),
        "transcript": transcript,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
