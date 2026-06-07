#!/usr/bin/env python3
"""
sync_to_drive.py -- Sync local financial files to Google Drive.

Usage:
  python3 sync_to_drive.py --month 2026-03
  python3 sync_to_drive.py --quarter 2026-Q1

Requires: gws CLI configured with Drive access (gws --help to verify)
Uploads structured-financials.csv as a Google Sheet and summary.md as a Google Doc
under Financials/<period>/ in Drive.
"""

import argparse
import subprocess
import json
import sys
import os


def run_gws(args):
    """Run a gws CLI command and return parsed JSON output."""
    result = subprocess.run(
        ["gws"] + args,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"gws error: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    output = result.stdout.strip()
    return json.loads(output) if output else {}


def find_or_create_folder(name, parent_id=None):
    """Find a Drive folder by name (optionally under a parent), create if not found."""
    query = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    result = run_gws([
        "drive", "files", "list",
        "--params", json.dumps({"q": query, "fields": "files(id,name)"})
    ])

    files = result.get("files", [])
    if files:
        folder_id = files[0]["id"]
        print(f"Found folder: {name} (id: {folder_id})")
        return folder_id

    body = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        body["parents"] = [parent_id]

    result = run_gws([
        "drive", "files", "create",
        "--json", json.dumps(body)
    ])
    folder_id = result["id"]
    print(f"Created folder: {name} (id: {folder_id})")
    return folder_id


def upload_or_update_file(local_path, name, drive_mime_type, parent_id):
    """Upload a file as a Google Workspace type, or update it if it already exists."""
    if not os.path.exists(local_path):
        print(f"Skipping {name}: {local_path} not found", file=sys.stderr)
        return None

    query = f"name='{name}' and '{parent_id}' in parents and trashed=false"
    result = run_gws([
        "drive", "files", "list",
        "--params", json.dumps({"q": query, "fields": "files(id,name)"})
    ])

    files = result.get("files", [])

    if files:
        file_id = files[0]["id"]
        run_gws([
            "drive", "files", "update",
            "--params", json.dumps({"fileId": file_id}),
            "--upload", local_path
        ])
        print(f"Updated: {name} (id: {file_id})")
        return file_id
    else:
        body = {
            "name": name,
            "mimeType": drive_mime_type,
            "parents": [parent_id]
        }
        result = run_gws([
            "drive", "files", "create",
            "--json", json.dumps(body),
            "--upload", local_path
        ])
        file_id = result["id"]
        print(f"Created: {name} (id: {file_id})")
        return file_id


def main():
    parser = argparse.ArgumentParser(
        description="Sync financial files to Google Drive"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--month", help="Month period (e.g. 2026-03)")
    group.add_argument("--quarter", help="Quarter period (e.g. 2026-Q1)")
    parser.add_argument(
        "--base-dir",
        default="docs/financials",
        help="Local base directory (default: docs/financials)"
    )
    args = parser.parse_args()

    period = args.month or args.quarter
    local_dir = os.path.join(args.base_dir, period)

    if not os.path.isdir(local_dir):
        print(f"Error: local directory {local_dir} does not exist", file=sys.stderr)
        sys.exit(1)

    print(f"Syncing {period} to Google Drive...")

    # Ensure root Financials folder exists in Drive
    root_id = find_or_create_folder("Financials")

    # Ensure period subfolder exists
    period_id = find_or_create_folder(period, parent_id=root_id)

    # Upload structured-financials.csv as Google Sheet
    upload_or_update_file(
        local_path=os.path.join(local_dir, "structured-financials.csv"),
        name="structured-financials",
        drive_mime_type="application/vnd.google-apps.spreadsheet",
        parent_id=period_id
    )

    # Upload summary.md as Google Doc
    upload_or_update_file(
        local_path=os.path.join(local_dir, "summary.md"),
        name="summary",
        drive_mime_type="application/vnd.google-apps.document",
        parent_id=period_id
    )

    print(f"\nSync complete: Drive/Financials/{period}/")


if __name__ == "__main__":
    main()
