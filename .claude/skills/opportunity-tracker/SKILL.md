---
name: opportunity-tracker
description: >
  Navigate the sales opportunity tracker directly. Triggers when the user pastes a
  crm:deal:{uuid} or crm:company:{uuid} token copied from the Kanban board. Also
  handles natural requests like "pull up the [Company] deal", "show me the [Company]
  opportunity", "what's the status of [Company]", "move this deal to proposal", or any
  direct CRM lookup or update task.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: productivity
  updated: 2026-05-28
---

# opportunity-tracker

Direct, token-efficient interface to the sales opportunity tracker. Uses
`crm_call` for all API operations — no spec traversal overhead.

## Trigger Patterns

| Input | What it means |
|-------|---------------|
| `crm:deal:{uuid}` | Load and summarize that deal |
| `crm:company:{uuid}` | Load and summarize that company + its deals |
| "pull up the [Company] deal" / "show me [Company] opportunity" | Search then load |
| "move to proposal", "update status to X" | Transition the active deal |
| "add note to this deal" | PATCH notes_md on the active deal |
| "who are the contacts at [Company]" | List people for that company_id |
| "show pipeline" / "what's in [status]" | List deals filtered by status |

---

## CLI (prefer for simple writes)

A shell wrapper script wraps the most common operations.
Use it via Bash when the task is a single write or lookup — it's faster and uses fewer tokens
than a full MCP round-trip. Replace `$CRM` with the path to your local wrapper script.

```bash
CRM=/path/to/your/crm-cli-wrapper

# Full context dump — deal + company + contacts + activity as markdown
# Accepts a raw UUID, crm:deal: token, or CRM URL
$CRM ctx <deal_id | crm:deal:uuid | url>

# Log a touchpoint (auto-fetches company_id from deal)
$CRM tp -o <deal_id> -t <type> -s "<summary>" [-d inbound|outbound]

# Update deal status
$CRM status -o <deal_id> --set <status>

# Show deal or company (compact one-liner)
$CRM show deal <deal_id>
$CRM show company <id|name>

# Append a note to deal notes_md
$CRM note -o <deal_id> -a "<text>"

# List deals by status
$CRM pipeline [status]   # default: qualified
```

**When to use CLI vs MCP:**
- CLI: logging touchpoints, flipping status, quick lookups, appending notes
- MCP (`crm_call`): complex reads, bulk operations, anything needing the full response payload

---

## API Quick Reference

All calls go through the CRM MCP server's `crm_call` tool.
Auth is handled by the MCP server — do not pass the API key manually.

### Deals

```
GET  /deals/{id}                         # fetch one deal
GET  /deals?status={status}              # filter pipeline by status
GET  /deals?company_id={uuid}            # all deals for a company
PATCH /deals/{id}                        # update fields (title, notes_md, deal_value, etc.)
POST /deals/{id}/transition              # body: { status: "proposal_sent" }
```

Valid deal statuses (pipeline order):
`new` → `qualified` → `proposal_sent` → `negotiation` → `won` → `lost`

Side states (not in the linear flow): `nurture` (early or gone quiet), `on_hold`.

**UI label to API status mapping** — the Kanban UI uses different names than the API codes.
Translate the user's words to the correct API value before calling transition:

| User says | API status |
|-----------|------------|
| "proposal sent" | `proposal_sent` |
| "on hold" | `on_hold` |

When the user references a stage name not in this table and it doesn't match an API status
exactly, ask for clarification rather than guessing.

### Companies

```
GET  /companies/{id}                     # fetch one company
GET  /companies?q={name}                 # search by name
PATCH /companies/{id}                    # update fields
```

### People (decision makers)

```
GET  /people?company_id={uuid}           # contacts at a company
GET  /people/{id}
POST /people                             # create/upsert
```

### Touchpoints (activity log)

```
GET  /touchpoints?deal_id={uuid}         # activity for a deal
POST /touchpoints                        # log an event
```

Valid `type` values: `call_attempt` | `voicemail` | `email` | `linkedin_connection` | `linkedin_message` | `linkedin_company_follow` | `meeting` | `proposal_sent` | `note`

### Documents (proposals / contracts)

```
GET  /documents?deal_id={uuid}           # docs for a deal
GET  /documents/{id}
POST /documents                          # create version
```

---

## Workflow: crm:deal:{uuid} pasted

1. Call `GET /deals/{id}`
2. With the `company_id` from the response, call `GET /people?company_id={company_id}` in parallel with `GET /touchpoints?deal_id={id}` if there is activity to show
3. Present a compact summary:

```
[Deal Title] — [Company] | Status: [status] | Value: [deal_value or —]
[Location] | [opened_date]

Notes: [notes_md trimmed to 2 lines, or "none"]

Contacts: [name, title — one per line, or "none on file"]
Last activity: [most recent touchpoint, or "none"]
```

4. Offer relevant next actions based on current status:
   - `new`/`qualified`: "Research this company", "Move to qualified", "Send proposal"
   - `proposal_sent`: "Move to negotiation", "Log follow-up"
   - `negotiation`: "Mark won", "Mark lost", "Add note"
   - Any status: "Add note", "View contacts", "Show all docs"

---

## Workflow: crm:company:{uuid} pasted

1. Call `GET /companies/{id}` and `GET /deals?company_id={id}` in parallel
2. Present compact summary:

```
[Company Name]
[website_url | linkedin_url if present]

Deals on file: [count]
  [status] [Deal Title] (value: [deal_value])   ← one line per deal, sorted by status
```

3. Offer: "Show contacts", "Add note to company", "Research this company"

---

## Workflow: status filter / pipeline view

When the user asks "what's in [status]" or "show me the [status] deals":

1. Call `GET /deals?status={status}`
2. Present as a compact numbered list: `[n]. [Title] — [Company] (value: [deal_value])`
3. Offer: "Pull up #X" to load a specific deal

---

## Workflow: transition / update

When the user says "move to proposal", "mark this as negotiation", etc.:

- If context has an active deal (just fetched), use its id
- Otherwise ask: "Which deal? Paste a crm:deal: token or give me the title."
- Call `POST /deals/{id}/transition` with `{ status: "{new_status}" }`
- Confirm: "Done. [Title] is now [status]."

For notes:
- PATCH `/deals/{id}` with `{ notes_md: "{existing + new content}" }`
- Always append, never overwrite, unless the user says to replace

---

## Efficiency Rules

- Always use `crm_call` directly with the paths above. Do not call discovery endpoints to find routes — the routes are defined above.
- Make parallel calls when loading related data (deal + people, company + deals).
- Keep summaries compact — one screen. Offer "show full notes" or "show all docs" rather than dumping everything.
- If a UUID looks malformed (not 36 chars, wrong format), say so before calling the API.
- If the API returns 404, say: "[Resource] not found. The ID may be stale or from a deleted record."
