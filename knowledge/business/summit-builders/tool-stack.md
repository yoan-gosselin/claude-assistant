---
title: "Summit Builders -- Tool Stack"
category: tool
tags: [tools, integrations, crm, gmail, calendar, automation]
sources: []
created: 2026-01-01
updated: 2026-06-01
---

# Summit Builders -- Tool Stack

## Key Points
The operations assistant integrates with a small, focused set of tools. All credentials are stored in `.env` (git-ignored). MCP servers connect the assistant directly to live data.

## Details

### CRM (via MCP server)
Internal web app that functions as the central hub for pipeline tracking, lead management, and project status. The assistant can read and write records directly via an MCP server. All companies and contacts in this knowledge base have corresponding records in the CRM.

- Read: company records, contact records, project status, interaction history
- Write: new contacts, interaction log entries, pipeline stage updates, notes

### Gmail
Business email account. The assistant drafts outbound emails (prospect outreach, subcontractor follow-ups, client updates) and can read the inbox to surface action items.

- Drafts are reviewed by the principal before sending
- Used for: cold outreach campaigns, client correspondence, subcontractor bid requests

### Google Calendar
Primary scheduling tool. The assistant can read today's schedule and create events or blocks on request.

- Used for: client meetings, site visits, bid deadline tracking, follow-up reminders

### Task Manager
Simple task list for daily action items that are not time-blocked in the calendar. The assistant can add tasks and mark them complete.

- Used for: follow-up reminders, procurement tasks, document requests

### Web Scraping (lead discovery)
On-demand scraping tool to pull business listings, member directories, and careers pages. Used when building prospect lists (e.g., finding retail chains with active buildout programs).

- Not run automatically; triggered on demand for specific research tasks
- Output: raw contact list enriched with company context

### Email-Finder Tool
Looks up verified or probable email addresses for named contacts at a given company domain. Used before cold outreach when a direct email is not available.

- Confidence ratings returned; treat medium-confidence addresses as unverified until the contact replies

## Related
- [[business/summit-builders/gtm-notes]]
- [[business/summit-builders/overview]]

## Sources
- Tool setup docs: `docs/tools/tool-stack-setup.md`
