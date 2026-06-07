#!/usr/bin/env python3
"""
One-time setup: authorize Google Calendar access and save GOOGLE_CALENDAR_REFRESH_TOKEN to .env.

Run this once:
  python .claude/skills/daily-brief/scripts/setup_calendar_auth.py

Opens a local server to capture the OAuth callback -- no copy/paste needed.

ENV_PATH resolves to the project root .env file (5 levels up from this script).
Adjust the number of .parent calls if your project structure differs.
"""

import json
import os
import sys
import webbrowser
import urllib.request
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

ENV_PATH = Path(__file__).parent.parent.parent.parent.parent / ".env"
PORT = 8765
REDIRECT_URI = f"http://localhost:{PORT}/callback"
SCOPE = " ".join([
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
])

def load_env_value(key):
    if not ENV_PATH.exists():
        return None
    for line in ENV_PATH.read_text().splitlines():
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    return None

CLIENT_ID = load_env_value("GOOGLE_CLIENT_ID")
CLIENT_SECRET = load_env_value("GOOGLE_CLIENT_SECRET")

if not CLIENT_ID or not CLIENT_SECRET:
    print("ERROR: GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be set in .env")
    sys.exit(1)

auth_code = None

class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        if "code" in params:
            auth_code = params["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>Authorized! You can close this tab.</h2>")
        else:
            error = params.get("error", ["unknown"])[0]
            self.send_response(400)
            self.end_headers()
            self.wfile.write(f"<h2>Error: {error}</h2>".encode())

    def log_message(self, *args):
        pass  # suppress server logs

auth_params = urllib.parse.urlencode({
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "response_type": "code",
    "scope": SCOPE,
    "access_type": "offline",
    "prompt": "consent",
})
auth_url = f"https://accounts.google.com/o/oauth2/auth?{auth_params}"

print("\n=== Google Calendar Auth Setup ===\n")
print("Opening your browser to authorize Google Calendar access...")
print("If it doesn't open automatically, visit:\n")
print(f"   {auth_url}\n")

webbrowser.open(auth_url)

server = HTTPServer(("localhost", PORT), CallbackHandler)
print("Waiting for authorization...")
server.handle_request()

if not auth_code:
    print("ERROR: No authorization code received.")
    sys.exit(1)

# Exchange code for tokens
data = urllib.parse.urlencode({
    "code": auth_code,
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "redirect_uri": REDIRECT_URI,
    "grant_type": "authorization_code",
}).encode()

req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
with urllib.request.urlopen(req) as resp:
    tokens = json.loads(resp.read())

if "refresh_token" not in tokens:
    print(f"ERROR: No refresh_token in response: {tokens}")
    sys.exit(1)

refresh_token = tokens["refresh_token"]

# Save to .env
env_content = ENV_PATH.read_text() if ENV_PATH.exists() else ""

if "GOOGLE_CALENDAR_REFRESH_TOKEN=" in env_content:
    lines = []
    for line in env_content.splitlines():
        if line.startswith("GOOGLE_CALENDAR_REFRESH_TOKEN="):
            lines.append(f"GOOGLE_CALENDAR_REFRESH_TOKEN={refresh_token}")
        else:
            lines.append(line)
    ENV_PATH.write_text("\n".join(lines) + "\n")
else:
    with open(ENV_PATH, "a") as f:
        f.write(f"\n# ─── Google Calendar (daily-brief skill) ──────────────────────\n")
        f.write(f"GOOGLE_CALENDAR_REFRESH_TOKEN={refresh_token}\n")

print(f"\nSuccess! Calendar access authorized and token saved.")
print("Run 'daily brief' to see your calendar.\n")