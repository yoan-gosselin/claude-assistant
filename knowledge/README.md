# Knowledge Base -- Demo

This is a sanitized demonstration knowledge base for a fictional commercial general contractor, **Summit Builders**, based in Denver, CO. All companies, people, project details, and numbers are entirely invented. Any resemblance to real businesses or individuals is coincidental.

The knowledge base is populated to illustrate how an AI operations assistant maintains structured memory across sessions.

---

## What This Is

A markdown wiki the assistant reads and writes automatically. Conversations and source documents are compiled into structured articles so the assistant "remembers" companies, people, and business decisions across sessions.

## How It Works

### Session Start
`hooks/session-start.py` injects `index.md` at the beginning of every session. The assistant gets a one-page overview of every known entity before the conversation starts.

### Session End / Pre-Compact
`hooks/session-end.py` and `hooks/pre-compact.py` extract durable knowledge from the conversation transcript and append it to the day's daily log (`daily/YYYY-MM-DD.md`).

### Compile
`scripts/compile.py` reads a source file (a daily log or an uploaded document) and creates or updates structured articles in `companies/`, `people/`, `business/`, and `associations/`. It also updates `index.md` and appends a line to `log.md`.

Run it:
```
uv run --directory /path/to/knowledge python scripts/compile.py --sources
```

### Query
`scripts/query.py` reads the index and articles to answer a question with citations to article slugs.

---

## Directory Structure

```
knowledge/
  index.md                        -- session-start injection point
  sources.md                      -- source document registry
  AGENTS.md                       -- schema definitions for compile/query scripts
  README.md                       -- this file
  companies/                      -- one article per company
  people/                         -- one article per person
  associations/                   -- trade bodies and partner orgs
  business/summit-builders/       -- articles about the operator itself
  daily/                          -- dated raw session logs
  hooks/                          -- session-start, session-end, pre-compact scripts
  scripts/                        -- compile, query, flush, lint utilities
```

## Article Formats
See `AGENTS.md` for the exact YAML frontmatter and section structure each article type must follow. The compile script validates against these formats.
