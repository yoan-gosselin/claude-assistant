---
name: playwright-cli
description: >
  Drive a real browser to scrape websites, fill forms, click through pages, or extract data.
  Use when the user asks to scrape a website, pull data from a webpage, automate a browser
  task, fill out a form, or do anything that requires loading a real page in a browser.
  Also use when Apify or direct HTTP requests won't work (e.g. JS-heavy sites, login walls).
metadata:
  version: 1.0.0
  author: Yoan Gosselin
  category: browser-automation
  updated: 2026-03-15
---

# playwright-cli

Token-efficient browser automation. Drives headless Chromium via CLI. Keeps browser
state on disk instead of streaming it into context -- ~4x fewer tokens than Playwright MCP.

## When to Use

- "Scrape [website] for [data]"
- "Pull the list of companies from [URL]"
- "Go to [site] and fill out [form]"
- "Extract [info] from [page]"
- Any browser task where a direct HTTP/API approach won't work

## Binary Location

```bash
export PATH="$HOME/.npm-global/bin:$PATH"
export PLAYWRIGHT_MCP_OUTPUT_DIR=./docs/playwright-cli
playwright-cli --version
```

Both exports are required in each Bash session. Always prepend them.

## Core Workflow

Every session follows: **open → snapshot → interact → snapshot → close**

```bash
export PATH="$HOME/.npm-global/bin:$PATH"
export PLAYWRIGHT_MCP_OUTPUT_DIR=./docs/playwright-cli

# 1. Open browser and navigate
playwright-cli open https://example.com

# 2. Snapshot the page (returns element refs: e1, e2, e3...)
playwright-cli snapshot

# 3. Interact using element refs from snapshot
playwright-cli click e3
playwright-cli fill e5 "search term"
playwright-cli press Enter
playwright-cli type "text to type"

# 4. Navigate to new page
playwright-cli goto https://example.com/page

# 5. Capture screenshot (saved to docs/playwright-cli/)
playwright-cli screenshot

# 6. Close when done
playwright-cli close
```

## Session Management

For multi-step tasks, use named sessions to keep context across commands:

```bash
playwright-cli -s=mysession open https://example.com
playwright-cli -s=mysession snapshot
playwright-cli -s=mysession click e2
playwright-cli -s=mysession close
```

Named sessions prevent state loss between commands.

## Snapshot Output

After `snapshot`, the CLI returns element references like:

```
- e1: [link] "Home" /
- e2: [button] "Search"
- e3: [input] placeholder="Enter query"
- e4: [link] "About" /about
```

Reference these IDs directly in subsequent commands (`click e2`, `fill e3 "term"`).
Snapshots are also saved as YAML to `docs/playwright-cli/` -- read them if you need more detail.

## Data Extraction

To extract text content from the page:
```bash
playwright-cli snapshot  # read the YAML file path from output
# Then read the snapshot file to get full page content
```

Or use screenshot for visual verification:
```bash
playwright-cli screenshot  # saved to docs/playwright-cli/screenshot-*.png
```

## Output Rules

- Run the task end-to-end before reporting back
- Present extracted data clean (not raw YAML) -- tables, bullet lists, or CSV as appropriate
- If scraping multiple pages, loop through them in a single session
- Report counts ("found 47 companies") before dumping the full list
- If a page has JS-based pagination or infinite scroll, use `playwright-cli press End` then snapshot again

## Error Handling

- If `open` hangs: the site may block headless browsers -- try `--headed` flag or check if Apify has a ready-made scraper
- If element refs change after interaction: re-run `snapshot` to get fresh refs
- If snapshot is empty: the page likely didn't finish loading -- add `playwright-cli goto [same url]` to force reload
- Browser crashes or session lost: just `playwright-cli open [url]` again with a new session name

## Cleanup

Snapshots and screenshots go to `docs/playwright-cli/` (controlled by `PLAYWRIGHT_MCP_OUTPUT_DIR`).
These accumulate over time. Clear the folder periodically if it grows large.

## Environment

No API keys required. Chromium is installed at:
`~/Library/Caches/ms-playwright/chromium-1208`
