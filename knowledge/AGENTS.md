# Knowledge Base -- AGENTS.md

This file is the schema for the knowledge base. The compile and flush scripts read it and
follow these formats exactly. It is intentionally generic: swap in your own business and the
same structure works unchanged.

## 1. Overview and Purpose

The knowledge base is a markdown wiki the assistant maintains automatically. Conversations and
source documents are compiled into structured articles so the assistant "remembers" companies,
people, and decisions across sessions. The `index.md` file is injected at the start of every
session by the SessionStart hook.

This demo is populated for a fictional operator, **Summit Builders**, a commercial general
contractor. All companies, people, and numbers below are invented.

## 2. Wiki Structure

### `knowledge/companies/`
One article per company (prospects, partners, clients, suppliers).

### `knowledge/people/`
One article per person (decision makers, contacts).

### `knowledge/business/`
Articles about the operator's own business: strategy, services, decisions, tooling.

### `knowledge/daily/`
Dated daily logs (`YYYY-MM-DD.md`). Raw session notes; the source the flush step compiles from.

### `knowledge/associations/`
Industry associations and partner organizations.

## 3. Relation Type Inference

Infer the `relation` field from how the entity relates to the operator:
- `prospect` -- a potential customer not yet engaged
- `client` -- an active or past paying customer
- `partner` -- a subcontractor, supplier, or referral partner
- `association` -- an industry group or trade body
- `strategy` / `decision` / `workflow` / `tool` -- categories for `business/` articles

## 4. Company Article Format

```
---
title: "Company Name"
relation: prospect
industry: construction
location: City, State
tags: [tag1, tag2]
sources: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Company Name

## Relation
(one line: how they relate to us)

## Key Decision Makers
(wikilinks to people/ articles)

## What We Know
(bulleted intelligence)

## Fit Assessment
(why they are / are not a good fit)

## Pain Points
(problems we could solve)

## Interaction History
(dated log of touchpoints)

## Sources
(URLs or source files)
```

## 5. People Article Format

```
---
title: "First Last"
relation: decision-maker
company: "[[companies/company-slug]]"
tags: [tag1]
sources: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# First Last

## Contact Info
- Role:
- Email:
- Phone:

## Interaction Log
(dated entries)

## Strategic Context
(how to work with them)

## Sources
```

## 6. Business Article Format

```
---
title: "Article Title"
category: strategy
tags: [tag1]
sources: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Article Title

## Key Points
(the headline facts)

## Details
(the body)

## Related
(wikilinks)

## Sources
```

## 7. KDM Extraction Rule

Create a `people/` article only for a real, named decision maker with at least a role or a
contact detail. Do not create stub people articles for unnamed "the owner" mentions.

## 8. Compile Operation

`compile.py` reads a source file (or daily log) and CREATEs/UPDATEs articles per the formats
above, updates `index.md`, and appends a line to `log.md`:

```
## [YYYY-MM-DDTHH:MM:SS] compile | source-filename.md
- Articles created: [[companies/x]], [[people/y]]
- Articles updated: (list)
```

## 9. Flush Prompt (Session Capture)

The SessionEnd / PreCompact hooks extract durable knowledge from a conversation transcript
into the day's daily log, which `compile.py` later promotes into articles.

## 10. Query Operation

`query.py` reads the index and articles to answer a question with citations to article slugs.

## 11. Index Format

```
# Knowledge Base Index

| Article | Summary | Relation/Category | Updated |
|---------|---------|-------------------|---------|
| [[companies/acme-concrete]] | One-line summary | partner | YYYY-MM-DD |
```
