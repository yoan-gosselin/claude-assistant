#!/usr/bin/env python3
"""
Fetch today's Google Calendar events.
Uses GOOGLE_CALENDAR_REFRESH_TOKEN from .env (separate from the main gws token).
Run setup_calendar_auth.py once to generate this token.

ENV_PATH resolves to the project root .env file (5 levels up from this script).
Adjust the number of .parent calls if your project structure differs.
"""

import json
import os
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta
from pathlib import Path

ENV_PATH = Path(__file__).parent.parent.parent.parent.parent / ".env"

def load_env():
    if not ENV_PATH.exists():
        return {}
    result = {}
    for line in ENV_PATH.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            result[k.strip()] = v.strip()
    return result

env = load_env()
CLIENT_ID = env.get("GOOGLE_CLIENT_ID")
CLIENT_SECRET = env.get("GOOGLE_CLIENT_SECRET")
REFRESH_TOKEN = env.get("GOOGLE_CALENDAR_REFRESH_TOKEN")

def error(msg):
    print(json.dumps({"error": msg}))
    sys.exit(1)

if not all([CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN]):
    missing = [k for k, v in {
        "GOOGLE_CLIENT_ID": CLIENT_ID,
        "GOOGLE_CLIENT_SECRET": CLIENT_SECRET,
        "GOOGLE_CALENDAR_REFRESH_TOKEN": REFRESH_TOKEN,
    }.items() if not v]
    error(f"Missing env vars: {', '.join(missing)}. Run setup_calendar_auth.py first.")

def get_access_token():
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN,
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    if "access_token" not in result:
        error(f"Token refresh failed: {result.get('error_description', result)}")
    return result["access_token"]

def fetch_events(access_token):
    # Adjust tz_offset to match your local timezone (e.g. UTC-7 for MST, UTC-5 for EST)
    tz_offset = timedelta(hours=-7)
    now = datetime.now(timezone(tz_offset))
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + timedelta(days=1)

    params = urllib.parse.urlencode({
        "calendarId": "primary",
        "timeMin": day_start.isoformat(),
        "timeMax": day_end.isoformat(),
        "singleEvents": "true",
        "orderBy": "startTime",
        "maxResults": "20",
    })
    url = f"https://www.googleapis.com/calendar/v3/calendars/primary/events?{params}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

def main():
    token = get_access_token()
    events = fetch_events(token)
    if "error" in events:
        error(f"Calendar API error: {events['error']}")
    print(json.dumps(events.get("items", []), indent=2))

if __name__ == "__main__":
    main()
