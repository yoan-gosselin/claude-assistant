#!/bin/bash
# Fetch today's + overdue Todoist tasks via API v1
# Handles pagination via next_cursor
# Requires TODOIST_API_KEY in environment

set -euo pipefail

if [ -z "${TODOIST_API_KEY:-}" ]; then
  echo '{"error": "TODOIST_API_KEY not set"}' >&2
  exit 1
fi

python3 << 'EOF'
import json, os, urllib.request, urllib.parse

API_KEY = os.environ["TODOIST_API_KEY"]
BASE_URL = "https://api.todoist.com/api/v1/tasks"

all_tasks = []
cursor = None

while True:
    params = {"filter": "today|overdue"}
    if cursor:
        params["cursor"] = cursor

    url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())

    tasks = data.get("results", [])
    all_tasks.extend(tasks)
    cursor = data.get("next_cursor")
    if not cursor:
        break

# Only keep tasks with an explicit due date (filters out undated inbox items)
dated = [t for t in all_tasks if t.get("due") and t["due"].get("date")]
print(json.dumps({"results": dated}))
EOF