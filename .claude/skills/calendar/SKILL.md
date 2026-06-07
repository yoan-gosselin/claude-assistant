---
name: calendar
description: >
  Read, create, and update Google Calendar events from natural language. Use whenever
  Yoan refers to his calendar in any way.

  CREATE triggers: "create a calendar event", "add to my calendar", "schedule X for Y",
  "book time for", "put X on my calendar", "set up an event", "find me time later today",
  "book it when I'm free", "add this as a task at [time]". Handles both explicit times
  and "find a free slot" requests by querying the agenda first.

  QUERY triggers: "the current event", "this event", "my [time] event", "my [time] task",
  "what am I doing now", "what's next", "what's on my calendar", "pull up the [name] event",
  or any raw event ID string pasted directly. When an event ID is pasted, fetch that exact
  event immediately -- check local handoff file first before making any API call.

  UPDATE_PROGRESS triggers: "update the handoff event", "move [X] from remaining to done",
  "mark [X] done on the current event", "log [SHA] on this event", "update progress on
  [event]". Updates the local handoff MD file first, then syncs to Calendar.

  Also handles context handoff events: the description must include structured
  project context (branch, repo, what's done, what's remaining) so a future cold session
  can resume immediately.
---

# Calendar Skill

Read, create, and update events on Yoan's Google Calendar via the `gws` CLI. Three modes:

1. **Create** — `gws calendar +insert` (or query `+agenda` first to find a free slot)
2. **Query** — check local handoff file first; fall back to `gws calendar events list`
3. **Update progress** — update local handoff MD file, then sync via `gws calendar events patch`

User timezone: **America/Denver**. April–October (DST): `-06:00`. November–March: `-07:00`.

---

## Local handoff file system

Handoff events have a corresponding local MD file. This is the primary source of truth for reading -- no API call needed.

**Location:** `docs/calendar/<slug>.md`
- Slug is kebab-case from the event title, e.g. `website-auth-fix`
- File header contains event ID and title for exact matching

**File format:**

```
---
event_id: <google_calendar_event_id>
title: <event summary>
date: <YYYY-MM-DD>
---

BRANCH: <branch-name>
REPO: <absolute path>
DEV SERVER: <command to start> → <local URL>

HANDOFF NOTE: This file is the live source of truth. Update it as work lands.
Calendar event description stays in sync.

DONE:
- <completed item> [<sha>]
  File: <path>
  <one line on what changed>

REMAINING (in order):
1. <next task> — <file path>
   <specific issue>

APPROACH: <pattern or method to follow>

<any other context>
```

**Query flow:**
1. Check `docs/calendar/` for a file whose `event_id` header matches the referenced event
2. If found: read the local file directly -- zero API calls, minimal tokens
3. If not found: fall back to Calendar API, then offer to create the local file

**Update flow:**
1. Edit the local MD file
2. Sync the body (everything after the `---` front matter) to the Calendar event description via `events patch`

**Listing all handoffs:**

```bash
grep -l "event_id:" docs/calendar/*.md 2>/dev/null | xargs grep -h "event_id:\|title:" | paste - -
```

---

## Create mode

### Finding a free slot

When the user says "later today when I'm free", "find me time", "book it when there's space", or similar, query first.

```bash
gws calendar +agenda --today --format table 2>&1
gws calendar +agenda --tomorrow --format table 2>&1
gws calendar +agenda --days 3 --format table 2>&1
```

Then:
1. Get current local time: `date "+%Y-%m-%d %H:%M %Z"`
2. Identify free slots between events (after current time, for "today")
3. Pick the best fit. Prefer slots that pair thematically with adjacent events
4. Leave a small buffer if the prior event might run over
5. State the chosen slot and reason before inserting so Yoan can redirect

### Time parsing

| Natural language | RFC3339 |
|---|---|
| "tonight at 6:30" | today's date, 18:30, -06:00 |
| "tomorrow 10am" | tomorrow's date, 10:00, -06:00 |
| "Friday 2pm" | next Friday, 14:00, -06:00 |
| "6:30" (no AM/PM, personal event) | PM |
| "9:00" (no AM/PM, meeting) | AM |

### Duration defaults

| Event type | Default |
|---|---|
| watch / video / movie / training / course | 90 min |
| meeting / call / sync / interview | 60 min |
| work block / session / finish / review | infer from scope; ask if unclear |
| no clear type | 60 min |

### Two event types

**Standard event (no MD file).** For quick blocks, one-off tasks, or sessions where a full handoff file isn't needed. Do this in order:

1. Insert the Calendar event with NO description
2. Get the event ID from the insert response
3. Patch the event description with the bare event ID, two blank lines, then the context — goal, next steps, relevant URLs, tools to use. Keep it scannable so Yoan can open the event and jump straight into the session.

```
<event_id>

GOAL: <what this session is for>

NEXT STEPS:
1. <first thing to do>
2. <second thing to do>

<any relevant URLs, tools, or resources — no local file paths>
```

Never add local file paths to the description — they render as broken links in Google Calendar. URLs are fine.

**Context handoff event.** When the event involves work that needs context for a future Claude session:

1. Insert the Calendar event with NO description
2. Get the event ID from the insert response
3. Write the full handoff content to `docs/calendar/<slug>.md` with the event ID in the front matter
4. Patch the event description with the event ID + two blank lines + the body content from the MD file (everything after the `---` front matter), stripping any lines that contain local file paths (lines with BRANCH path values, REPO absolute paths, DEV SERVER paths starting with `/`). All other content — goals, instructions, email templates, contact lists, next steps — goes in the description as-is.
5. Confirm to Yoan with: title, time, slug, and event ID

**Calendar description rule:** All events get the event ID + two blank lines + full context. Never add local filesystem paths to the description (they render as broken links). URLs, email templates, instructions, and any other content are fine.

### Confirmation

After a successful insert: title, day and time ("Tomorrow, April 30 at 10:00am MST"), duration. For handoff events, also show the local file path and event ID.

---

## Query mode

Use when Yoan refers to an event without a full title, wants to load handoff context, or pastes a raw event ID.

### Step 1: check local handoff files first

```bash
# Match by event ID
grep -rl "event_id: <EVENT_ID>" docs/calendar/ 2>/dev/null

# Match by title keyword
grep -rl "<keyword>" docs/calendar/ 2>/dev/null
```

If a local file matches: read it and return. No API call needed.

### Step 2: fall back to Calendar API

**Direct event ID lookup:**

```bash
gws calendar events get \
  --params '{"calendarId":"primary","eventId":"<EVENT_ID>"}' \
  --format json 2>&1
```

**List today's events:**

```bash
gws calendar events list --params '{
  "calendarId":"primary",
  "timeMin":"<TODAY>T00:00:00-06:00",
  "timeMax":"<TODAY>T23:59:59-06:00",
  "singleEvents":true,
  "orderBy":"startTime"
}' --format json 2>&1
```

### Resolution rules

| Reference | Match rule |
|---|---|
| raw event ID pasted directly | check local handoff file first; then `events get` |
| "the current event", "this event", "what am I doing now" | event where `start <= now < end` |
| "my [time] event", "my [time] task" | event whose `start` matches that time today |
| "next event", "what's next" | first event with `start > now` |
| "the [name] event" / partial title | event whose `summary` contains the phrase |

When multiple events match: list and ask. When zero match: say so. Never silently pick.

### Output format

Always include the event ID. For lists, put the ID on its own line directly under the title as a standalone code block so it can be double-clicked to select the whole ID:

```
**Event Title** (10:00am – 11:00am)
`<event_id>`
```

For handoff events: output the full content from the local MD file (or Calendar description if no local file). For standard events: summarize unless Yoan asks for the full description.

---

## Update progress mode

### Procedure

1. **Resolve the event.** Find the local handoff file by event ID or title keyword. If ambiguous, ask.
2. **Edit the local MD file.** Preserve every section not being changed:
   - Keep BRANCH, REPO, DEV SERVER, HANDOFF NOTE, APPROACH, and free-form notes intact
   - Move only named items from REMAINING to DONE
   - Append commit SHA in `[brackets]` when adding to DONE
   - Renumber REMAINING to stay 1, 2, 3...
3. **Show the diff.** Print lines being changed (old → new) before writing.
4. **Write the local file.**
5. **Sync to Calendar.**

```bash
gws calendar events patch \
  --params '{"calendarId":"primary","eventId":"<EVENT_ID>"}' \
  --json '{"description":"<body content without front matter>"}' \
  2>&1
```

The front matter (`---` block) stays in the local file only. The Calendar description gets the body content.

### Common edits

- **Item shipped:** move from REMAINING to DONE, append commit SHA
- **Plan changed:** edit REMAINING and APPROACH
- **Block done:** add a STATUS line at the top of the body

### Proactive update offer

After committing work that maps to an active handoff event, offer: "Want me to update the handoff event to mark [item] done with [SHA]?" Skip if no handoff event is in play.
