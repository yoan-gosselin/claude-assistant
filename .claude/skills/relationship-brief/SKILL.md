---
name: relationship-brief
description: >
  On-demand unified contact picture. Pulls from your CRM, Gmail, Todoist, and
  a LinkedIn data source to produce a full relationship brief with strategic suggestions.
  Use when the user says "who is [person]," "I'm about to call [person],"
  "[person] just reached out," "what do we know about [company]," "give me
  context on [person]," "prep me for my call with [person]," or any variation
  asking about a specific contact or company.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: relationships
  updated: 2026-03-25
---

# relationship-brief

Full picture of any person or company in under 30 seconds. Unified context from
all data sources with a strategic angle and suggested next action.

## When to Use

- "Who is [person/company]?"
- "I'm about to call [person]"
- "[Person] just reached out"
- "What do we know about [company]?"
- "Give me context on [name]"
- "Prep me for my call with [person]"

## Data Sources

- **CRM API** via a CRM MCP server (canonical contact/lead record, proposals,
  meetings, activity log)
- **Gmail** via `gws` CLI (recent email threads)
- **Todoist** via Todoist MCP (open tasks linked to this person)
- **LinkedIn data source** (e.g. a cached LinkedIn inbox JSON file, if available)

## Execution Steps

### 1. Search your CRM

Using your CRM MCP server tools:

**By name:** search for contacts or leads matching the person or company name.
**By email:** if an email is provided, search by email.

If found: pull the full contact record with all relations (proposals, meetings,
emails, activity log, campaigns).

If not found: note "Not in CRM" and continue with other sources. At the
end, suggest creating a contact record.

If a CRM record was found and contains an email address, use that email
as the search term for Step 2.

### 2. Pull Gmail history

Search Gmail for threads involving this person's email or domain:

```bash
gws gmail users threads list --params '{"userId":"me","q":"from:EMAIL_OR_DOMAIN OR to:EMAIL_OR_DOMAIN","maxResults":10}'
```

For each thread found, get the metadata:

```bash
gws gmail users threads get --params '{"userId":"me","id":"THREAD_ID","format":"metadata","metadataHeaders":["From","Subject","Date","To"]}'
```

Summarize the email history: how many threads, most recent date, key subjects.
Do not dump full email content unless asked.

If no email address is known (name-only lookup), skip this step and note
"No email on file, skipped Gmail search."

### 3. Pull Todoist tasks

Using Todoist MCP, search for tasks that reference this person by name in the
task content or description. Surface any open tasks.

### 4. Check LinkedIn data source

Read the LinkedIn inbox cache if it exists (e.g. at a configured path such as
`docs/cache/linkedin-inbox.json`):

```bash
cat docs/cache/linkedin-inbox.json 2>/dev/null
```

Search the parsed JSON for entries where the `name` or participant fields match
the contact name. Extract only the matching thread(s) -- do not load the full
file into context. If found, note the last message date and preview.

If the cache file doesn't exist or has no match, note "No LinkedIn data
available" and move on. This is optional context.

### 5. Synthesize the relationship brief

Produce a structured brief:

---

## [Person/Company Name]

### CRM Record
- **Stage:** [current stage]
- **Source:** [how they entered the pipeline]
- **Last activity:** [date and what happened]
- **Notes:** [any stored notes, summarized]
- **In pipeline since:** [created_at date]

*(If not in CRM: "No CRM record. Suggest creating one.")*

### Email History
- **Threads:** [X threads total]
- **Most recent:** [date, subject]
- **Key threads:** [2-3 most relevant subjects with dates]

*(If no email data: "No email address on file.")*

### Meeting History
- **Meetings:** [X total from CRM meeting records]
- **Most recent:** [date, title]
- **Key outcomes:** [decisions or action items from last meeting if available]

*(If no meetings: "No recorded meetings.")*

### Campaign Activity
- **Outreach campaign:** [campaign name and status if available from your CRM or email outreach tool]
- **Email opens/replies:** [if tracked]

*(If not in any campaign: "Not in an outreach campaign.")*

### LinkedIn
- **Last DM:** [date, preview from cache]

*(If no LinkedIn data: "No LinkedIn data available.")*

### Open Tasks
- [List any Todoist tasks referencing this person]

*(If none: "No open tasks.")*

---

### 6. Strategic angle

Based on all the data, provide:

**Relationship summary:** One paragraph covering how long they've been in the
pipeline, frequency of contact, momentum (increasing, stagnant, declining),
and any open commitments.

**Strategic angle:** Given their stage, history, and recent activity, what is
the right approach right now? Be specific:
- If they've gone quiet: suggest a re-engagement angle
- If they're close to a decision: suggest what might tip them
- If they just had a meeting: reference outcomes and next steps
- If they're brand new: suggest the right first move

**Suggested next action:** One of:
- Draft follow-up email (include the draft)
- Draft LinkedIn DM (include the draft)
- Talking points for an upcoming call (bullet list)
- "No action needed right now" with reasoning

Choose the channel based on most recent touchpoint: if last contact was via
email, draft an email. If last contact was LinkedIn, draft a LinkedIn DM. If
unclear, default to email.

All drafts follow `.claude/rules/communication-style.md` for the appropriate
channel.

## Output Rules

- Keep the brief scannable. Use the structured sections above.
- Don't dump raw data. Synthesize into readable context.
- If running this before a call, lead with the strategic angle and talking
  points. Move the data sections below.
- If the person/company is completely unknown (no CRM record, no email, no
  LinkedIn data), say so directly and ask if the user wants to create a record.
- When context is missing from any source, say so. Don't infer or fabricate
  relationship history.
