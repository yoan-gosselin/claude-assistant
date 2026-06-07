#!/usr/bin/env python3
"""
Create a Google Calendar event with optional attendees.

Usage:
  python create_calendar_event.py --title "Meeting" --start "2026-03-23T10:00:00" \
    --end "2026-03-23T11:00:00" --attendees "email1@example.com,email2@example.com" \
    --description "Agenda here" --location "Zoom link"

Requires GOOGLE_CALENDAR_REFRESH_TOKEN in .env (run setup_calendar_auth.py first).

ENV_PATH resolves to the project root .env file (5 levels up from this script).
Adjust the number of .parent calls if your project structure differs.
"""

import json, os, sys, argparse, urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime

ENV_PATH = Path(__file__).parent.parent.parent.parent.parent / ".env"
TIMEZONE = "America/Denver"  # Set to your local timezone (e.g. America/Chicago, America/New_York, America/Los_Angeles)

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

if not all([CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN]):
    print("ERROR: Missing Google Calendar credentials. Run setup_calendar_auth.py first.")
    sys.exit(1)

def get_access_token():
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN,
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["access_token"]

def create_event(title, start, end, attendees=None, description="", location=""):
    token = get_access_token()

    event = {
        "summary": title,
        "description": description,
        "location": location,
        "start": {"dateTime": start, "timeZone": TIMEZONE},
        "end": {"dateTime": end, "timeZone": TIMEZONE},
        "sendUpdates": "all",
    }

    if attendees:
        event["attendees"] = [{"email": e.strip()} for e in attendees.split(",") if e.strip()]

    body = json.dumps(event).encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/calendar/v3/calendars/primary/events",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())

    print(json.dumps({
        "id": result.get("id"),
        "title": result.get("summary"),
        "start": result.get("start"),
        "end": result.get("end"),
        "link": result.get("htmlLink"),
        "attendees": [a["email"] for a in result.get("attendees", [])],
    }, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--start", required=True, help="ISO format: 2026-03-23T10:00:00")
    parser.add_argument("--end", required=True, help="ISO format: 2026-03-23T11:00:00")
    parser.add_argument("--attendees", default="", help="Comma-separated emails")
    parser.add_argument("--description", default="")
    parser.add_argument("--location", default="")
    args = parser.parse_args()

    create_event(args.title, args.start, args.end, args.attendees, args.description, args.location)