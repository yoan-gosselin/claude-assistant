---
name: gmail-triage
description: >
  Surface unanswered Gmail threads, cross-reference senders against your CRM
  contacts, and produce prioritized reply drafts. Use when the user says "check my
  email," "triage my inbox," "any emails I need to reply to," "gmail triage,"
  or any variation asking about unanswered emails or inbox status.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: communications
  updated: 2026-03-25
---

# gmail-triage

Surface unanswered Gmail threads from the last 48 hours, enrich each with
CRM relationship context, and produce prioritized draft replies.

## When to Use

- "Check my email"
- "Triage my inbox"
- "Any emails I need to reply to?"
- "What's in my Gmail?"
- Also called as a sub-routine by `daily-brief` during the morning session

## Data Sources

- **Gmail** via `gws` CLI (fetch script)
- **CRM API** via a CRM MCP server (lead lookup by email)

## Execution Steps

### 1. Fetch Gmail threads

Run the fetch script:

```bash
bash .claude/skills/gmail-triage/scripts/fetch_gmail_threads.sh
```

Parse the JSON output. You get an array of threads, each with: `threadId`,
`from`, `fromEmail`, `subject`, `snippet`, `date`, `messageCount`, `isUnread`,
`isUnanswered`.

If the script errors, report the error and stop. Do not guess at inbox contents.

### 2. CRM lookup for each sender

For each unique `fromEmail` in the results, search your CRM using the
CRM MCP server tools:

- Search by email: look for a contact or lead matching that email address
- If found: note their stage, last activity, any notes, and lead source
- If not found: flag as "Unknown contact, not in CRM"

### 3. Prioritize threads

Sort threads into priority tiers:

1. **Lead reply** - sender is a CRM lead in an active stage (qualified,
   proposal sent, in negotiation)
2. **Active client** - sender is a current client or in onboarding stage
3. **Warm contact** - sender is in the CRM but in an early or stale stage
4. **Vendor / partner** - sender is known but not a lead or client
5. **Unknown** - not in the CRM at all

Within each tier, unread threads rank above read-but-unanswered.

### 4. Produce output

For each thread, output:

**[Priority Tier] - [Subject]**
- **From:** [Name] ([email])
- **CRM:** [Stage, last activity, source] or "Not in CRM"
- **Thread:** [X messages, last activity date]
- **Snippet:** [Latest message preview]
- **Draft reply:**

> [Suggested reply following communication-style.md rules. Short, direct,
> appropriate tone for the relationship. Lead with the point. End with a clear
> next step.]

- **Suggested CRM action:** [Create lead / Update stage / Add note / None]

### 5. Summary

End with a count: "X threads need attention: Y lead replies, Z client emails,
W other."

If nothing needs attention: "Inbox is clear. No unanswered threads in the last
48 hours."

## Output Rules

- Never dump raw JSON output from the script
- Draft replies must follow `.claude/rules/communication-style.md`
- All draft replies end with the email signature block
- If a thread is clearly spam or automated (newsletters, notifications), skip it
  and note "X automated threads filtered out"
- When used as a sub-routine of daily-brief, produce the same output but skip
  the summary line (daily-brief handles its own summary)

## Standalone vs Sub-routine

When run standalone (user says "check my email"), produce the full output above.

When called as a sub-routine by daily-brief, the daily-brief skill handles
framing and summary. Just produce the thread-by-thread output.
