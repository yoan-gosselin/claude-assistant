# claude-assistant

This is how I build with Claude Code. Custom skills, automatic knowledge hooks, an OpenAPI-backed
MCP layer, and subagents, all running in production to operate a business. Sanitized for public
sharing.

It is a real system, not a toy demo. The skills and hooks below run my day to day. To publish it
I removed every piece of confidential data and replaced it with a coherent demo dataset for a
fictional construction company, **Summit Builders**, so the whole thing can be shown working end
to end. The sanitization is logged file by file in [`SOURCES.md`](./SOURCES.md).

## What's in here

```
.claude/
  skills/        17 auto-triggering skills (see below)
  agents/        gtm-sourcing + search-specialist subagents
  settings.json  hook wiring (SessionStart / PreCompact / SessionEnd)
knowledge/
  hooks/         Python hooks that inject + capture knowledge automatically
  scripts/       compile / flush / query the wiki
  AGENTS.md      the wiki schema
  index.md       retrieval index injected at session start
  companies/ people/ business/ associations/ daily/   the demo wiki
CLAUDE.md        the assistant's operating instructions
```

## The three pieces worth looking at

**1. Automatic knowledge base.** A markdown wiki the assistant maintains itself. Hooks wired into
Claude Code's lifecycle do the work: `SessionStart` injects the knowledge index plus the latest
daily log so the assistant always knows the state of the business; `SessionEnd` and `PreCompact`
extract durable facts from the conversation back into the wiki. Over time it builds a persistent
memory of every company, contact, and decision, with zero manual note-taking. See
`knowledge/hooks/` and `.claude/settings.json`.

**2. Skills.** Seventeen skills that auto-trigger on natural language. A sample:
- `daily-brief` -- a full morning operating session: calendar, tasks, inbox, CRM, day strategy
- `gmail-triage` / `email-draft` -- surface unanswered threads and draft replies to standard
- `find-email` -- verify a decision maker's direct email (Findymail + verification fallback)
- `prospecting` / `relationship-brief` -- read and write the CRM, build a full contact picture
- `meeting-debrief` -- pull action items from a call, sync tasks + CRM, draft the follow-up
- `cfo-advisor` -- monthly / quarterly / scenario financial analysis
- `deep-research` -- multi-source web research with synthesis
- `carousel` -- generate branded social slides as PNGs
- plus transcript extraction, browser automation, calendar, and skill authoring

Each `SKILL.md` is self-contained: a description that controls when it triggers, and the workflow
the model follows.

**3. MCP layer.** The assistant reaches its CRM and other services through MCP. The standout is the
companion [`openapi-mcp-server`](https://github.com/yoan-gosselin/openapi-mcp-server): point it at
any OpenAPI 3.x spec and it exposes the entire API to the model as tools, no hand-written tool per
endpoint. One server, the whole API, in sync with the spec.

## Running it

```bash
git clone https://github.com/yoan-gosselin/claude-assistant.git
cd claude-assistant
cp .env.example .env            # fill in the keys for the integrations you use
cp .mcp.json.example .mcp.json  # configure MCP servers
uv sync --directory knowledge   # hook + script dependencies
```

Open the folder in Claude Code. The SessionStart hook will inject the demo knowledge base, and the
skills are available immediately. Try the hook standalone to see what it injects:

```bash
python3 knowledge/hooks/session-start.py
```

## A note on the data

Everything in `knowledge/` is invented. Summit Builders, its clients, contacts, and any numbers
are fictional, written so the hooks and skills have realistic material to operate on. Nothing here
reflects a real business, client, or person.
