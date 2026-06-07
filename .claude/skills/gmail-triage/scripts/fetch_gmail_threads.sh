#!/bin/bash
# Fetch unread and unanswered Gmail threads from the last 48 hours via gws CLI.
# Outputs JSON: {"threads": [{threadId, from, subject, snippet, date, labels, isUnread}]}
# Requires gws CLI configured at ~/.config/gws/credentials.json
# Set USER_EMAIL to the Gmail address you want to triage.

set -euo pipefail

USER_EMAIL="${GMAIL_USER_EMAIL:-name@example.com}"

python3 << 'PYEOF'
import json, subprocess, sys, re, os

USER_EMAIL = os.environ.get("GMAIL_USER_EMAIL", "name@example.com")

def gws(resource_path, method, params):
    """Call gws gmail CLI and return parsed JSON."""
    cmd = ["gws", "gmail", "users"] + resource_path.split("/") + [method, "--params", json.dumps(params)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(json.dumps({"error": f"gws failed: {result.stderr.strip()}"}), file=sys.stderr)
        sys.exit(1)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        print(json.dumps({"error": f"Invalid JSON from gws: {result.stdout[:200]}"}), file=sys.stderr)
        sys.exit(1)

# Fetch threads from the last 48 hours that are in the inbox
list_result = gws("threads", "list", {
    "userId": "me",
    "q": "in:inbox newer_than:2d",
    "maxResults": 50
})

raw_threads = list_result.get("threads", [])
if not raw_threads:
    print(json.dumps({"threads": []}))
    sys.exit(0)

threads = []
for t in raw_threads:
    thread_id = t.get("id")
    if not thread_id:
        continue

    detail = gws("threads", "get", {
        "userId": "me",
        "id": thread_id,
        "format": "metadata",
        "metadataHeaders": ["From", "Subject", "Date", "To"]
    })

    messages = detail.get("messages", [])
    if not messages:
        continue

    # Use the latest message for triage context
    latest = messages[-1]
    headers = {h["name"]: h["value"] for h in latest.get("payload", {}).get("headers", [])}
    labels = latest.get("labelIds", [])

    from_header = headers.get("From", "")
    # Extract email from "Name <email>" format
    email_match = re.search(r'<([^>]+)>', from_header)
    from_email = email_match.group(1) if email_match else from_header

    # Determine if this needs attention
    is_unread = "UNREAD" in labels
    is_from_user = USER_EMAIL.lower() in from_header.lower()

    # Skip threads where the latest message is from the operator (already replied)
    if is_from_user and not is_unread:
        continue

    # Use the first message for the original subject
    first_headers = {h["name"]: h["value"] for h in messages[0].get("payload", {}).get("headers", [])}

    threads.append({
        "threadId": thread_id,
        "from": headers.get("From", ""),
        "fromEmail": from_email,
        "subject": first_headers.get("Subject", headers.get("Subject", "")),
        "snippet": latest.get("snippet", ""),
        "date": headers.get("Date", ""),
        "messageCount": len(messages),
        "isUnread": is_unread,
        "isUnanswered": not is_from_user,
        "labels": labels
    })

# Sort: unread first, then newest first within each group
threads.sort(key=lambda t: (t["isUnread"], t.get("date", "")), reverse=True)

print(json.dumps({"threads": threads, "count": len(threads)}, indent=2))
PYEOF
