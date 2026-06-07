---
name: meeting-debrief
description: >
  After a meeting, extract action items and update all relevant systems. Creates
  tasks, logs a meeting summary to the CRM lead record, advances the lead stage
  if warranted, and drafts a follow-up email. Use when the user says "debrief my
  last meeting," "debrief my call with [person]," "what came out of that meeting,"
  "process my last call," "meeting action items," or any variation asking to
  extract outcomes from a recent meeting.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: meetings
  updated: 2026-03-25
---

# meeting-debrief

Extract action items from a meeting, create tasks, update the CRM, and draft
the follow-up.

## When to Use

- "Debrief my last meeting"
- "Debrief my call with [person]"
- "What came out of that meeting?"
- "Process my last call"
- "Meeting action items from [meeting]"

## Data Sources

- **CRM** via the CRM MCP server: lead records with a meetings relation (a
  transcription provider's webhooks can push meetings into the CRM automatically)
- **Meeting transcription provider**: fallback if the meeting isn't in the CRM
  yet (webhook delay) -- list recent meetings and pull the transcript
- **Tasks MCP**: create a task for each action item
- **CRM** via the CRM MCP server: update the lead record with the meeting summary

## Execution Steps

### 1. Find the meeting

**If the user specifies a person:**
Search the CRM for the lead by name using the CRM MCP tools. Pull the lead
record with relations. Look at the meetings relation for the most recent meeting
with that person.

**If the user says "last meeting" with no name:**
Use your meeting transcription provider to list the most recent meetings.
Present the list and ask which one to debrief.

**If the meeting isn't in the CRM yet:**
Transcription webhooks can have a delay. Fall back to the transcription
provider: list recent meetings, find the match, and pull the full transcript.

### 2. Extract structured outcomes

From the meeting transcript/summary, extract:

**Action Items** (for each):
- What: specific task description
- Who: the user, a teammate, the client, or another party
- By when: deadline if mentioned, otherwise "no deadline stated"

**Key Decisions:**
- What was decided and by whom

**Open Questions:**
- Unresolved items that need follow-up

**Follow-up Needed:**
- Does this meeting warrant a follow-up email? If yes, what should it cover?

Present all extracted items to the user for review before taking any actions.
Say: "Here's what I pulled from the meeting. Confirm and I'll create the tasks
and update the CRM."

### 3. Create tasks (after confirmation)

For each action item assigned to the user (or the assistant):
- Use the Tasks MCP to create a task
- Task name: clear, actionable phrasing
- Due date: as extracted, or leave blank if none stated
- Priority: p1 for urgent/time-sensitive, p2 for important, p3 for normal
- Description: include meeting context and any relevant details

Do not create tasks for action items assigned to the client or other external
parties. Those get noted in the CRM lead record only.

### 4. Update the CRM lead record

Using the CRM MCP tools:

**Add meeting note:** Log a structured summary on the lead record:

```
Meeting: [meeting title] ([date])
Key decisions: [list]
Action items: [list with owners]
Open questions: [list]
Follow-up: [yes/no, what]
```

**Advance lead stage if warranted:**
- Discovery call completed and went well: advance to the next stage
- Proposal discussed: advance to the proposal stage
- Deal closed: advance to won
- Only advance if the meeting outcome clearly justifies it. When unsure, ask the
  user before changing the stage.

### 5. Draft follow-up email

If a follow-up email is appropriate:

Draft an email to the meeting attendee(s) that:
- References the meeting briefly (no "as per our meeting" phrasing)
- Confirms key decisions and action items with owners
- States next steps clearly
- Follows the operating communication style (direct, no filler, no em dashes)
- Includes the user's email signature

Present the draft for the user to review and send manually.

### 6. Confirm completion

Summarize what was done:
- "Created X tasks"
- "Logged meeting summary to [lead name] in the CRM"
- "Advanced [lead name] from [old stage] to [new stage]" (if applicable)
- "Follow-up email drafted" (if applicable)

## Output Rules

- Always present extracted items for confirmation before creating tasks or
  updating the CRM
- Never auto-send emails. The assistant drafts, the user sends.
- Never auto-advance lead stage without asking if the outcome is ambiguous
- If the meeting transcript is very long, focus on the summary and action items
  from the transcription provider rather than processing the full transcript
- Keep the debrief output concise. No long meeting recaps.
