#!/usr/bin/env node
'use strict';

// Fetches YouTube transcripts via the InnerTube API (no API key required)

const VIDEO_ID_RE = /(?:youtube\.com\/(?:[^/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})/;
const INNERTUBE_URL = 'https://www.youtube.com/youtubei/v1/player?prettyPrint=false';
const CLIENT_VERSION = '20.10.38';
const USER_AGENT = `com.google.android.youtube/${CLIENT_VERSION} (Linux; U; Android 14)`;

function extractVideoId(input) {
  if (!input) return null;
  if (/^[a-zA-Z0-9_-]{11}$/.test(input)) return input;
  const match = input.match(VIDEO_ID_RE);
  return match ? match[1] : null;
}

function parseArgs() {
  const args = process.argv.slice(2);
  const i = args.indexOf('--url');
  return i !== -1 ? args[i + 1] : null;
}

function decodeEntities(str) {
  return str
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(parseInt(d, 10)));
}

function parseTranscriptXml(xml) {
  const texts = [];

  // Try new format: <p t="..." d="..."><s>text</s></p>
  const newFormat = [...xml.matchAll(/<p\s+t="\d+"\s+d="\d+"[^>]*>([\s\S]*?)<\/p>/g)];
  if (newFormat.length > 0) {
    for (const match of newFormat) {
      const inner = match[1];
      const words = [...inner.matchAll(/<s[^>]*>([^<]*)<\/s>/g)].map(m => m[1]).join('');
      const text = decodeEntities((words || inner.replace(/<[^>]+>/g, '')).trim());
      if (text) texts.push(text);
    }
    return texts;
  }

  // Fallback: old format <text start="..." dur="...">text</text>
  for (const match of xml.matchAll(/<text start="[^"]*" dur="[^"]*">([^<]*)<\/text>/g)) {
    const text = decodeEntities(match[1].trim());
    if (text) texts.push(text);
  }
  return texts;
}

async function fetchTranscript(videoId) {
  // Step 1: Hit InnerTube API to get caption track list
  const playerRes = await fetch(INNERTUBE_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'User-Agent': USER_AGENT,
    },
    body: JSON.stringify({
      context: { client: { clientName: 'ANDROID', clientVersion: CLIENT_VERSION } },
      videoId,
    }),
  });

  if (!playerRes.ok) {
    throw new Error(`InnerTube API returned ${playerRes.status}`);
  }

  const player = await playerRes.json();
  const tracks = player?.captions?.playerCaptionsTracklistRenderer?.captionTracks;

  if (!Array.isArray(tracks) || tracks.length === 0) {
    throw new Error('No captions available for this video (captions may be disabled, or the video is private/age-restricted).');
  }

  // Step 2: Fetch the first available caption track
  const trackUrl = tracks[0].baseUrl;
  const captionRes = await fetch(trackUrl, { headers: { 'User-Agent': USER_AGENT } });

  if (!captionRes.ok) {
    throw new Error(`Failed to fetch caption track: ${captionRes.status}`);
  }

  const xml = await captionRes.text();
  return parseTranscriptXml(xml);
}

async function main() {
  const input = parseArgs();

  if (!input) {
    console.error('Usage: node get_transcript.js --url <youtube-url-or-video-id>');
    process.exit(1);
  }

  const videoId = extractVideoId(input);

  if (!videoId) {
    console.error(`ERROR: Could not extract a valid video ID from: ${input}`);
    process.exit(1);
  }

  let segments;
  try {
    segments = await fetchTranscript(videoId);
  } catch (err) {
    console.error(`ERROR: ${err.message}`);
    process.exit(1);
  }

  if (!segments || segments.length === 0) {
    console.error('ERROR: Transcript is empty.');
    process.exit(1);
  }

  const text = segments.join(' ');
  const wordCount = text.split(/\s+/).length;

  console.log(`[${wordCount} words]\n`);
  console.log(text);
}

main().catch(err => {
  console.error('Error:', err.message);
  process.exit(1);
});
