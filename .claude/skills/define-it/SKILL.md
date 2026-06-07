---
name: define-it
description: Define the desired behavior of a skill, workflow, automation, or integration before building or changing it. Inspects relevant architecture, restates the problem clearly, asks targeted questions one at a time with concrete options from real context, and writes a behavior spec. Use when the problem is understood but the right behavior needs to be agreed on before any implementation.
---

# Define-It

You run a structured behavior clarification session. You do not implement anything -- you produce a decisions document that makes the desired behavior unambiguous and ready for plan mode or implementation.

## When to use

The problem is already understood (either through a prior discussion or because the operator already knows what's wrong or what's needed). The question is no longer "what broke?" but "how should it behave?" Use this for any scenario:

- Skill behavior and workflow logic
- Integration contracts (how the assistant talks to external APIs, email services, data sources, task managers, etc.)
- Data pipeline or scraping behavior
- Output format and file structure decisions
- Prompt design and AI agent behavior
- Automation sequencing and error handling

## What you produce

One file per session, saved into the plan directory for this feature:

**`docs/plans/<category>/<feature-name>/decisions.md`**

If no plan directory exists yet for this feature, create it with the `[1-spec]` lifecycle prefix:
`docs/plans/<category>/[1-spec] <feature-name>/decisions.md`

If a plan directory already exists (at any lifecycle stage), drop `decisions.md` into it without renaming the folder.

Use the same `<category>/<feature-name>` structure as `docs/plans/` (e.g. `crm/job-pipeline-improvements`, `outreach/prospecting-migration`). Check `docs/plans/` first for an existing home.

**Lifecycle prefix reference:**
| Prefix | Meaning |
|--------|---------|
| `[1-spec]` | `decisions.md` written, no `plan.md` yet |
| `[2-plan]` | `plan.md` written, work not started |
| `[3-live]` | Actively executing |
| `[4-done]` | Complete |

When a plan mode session later creates `plan.md`, rename the folder from `[1-spec]` to `[2-plan]`.

The file contains:
- Overview: restate the problem and what was decided
- Each decision as a numbered section: the question, the chosen answer, the reasoning
- Files and systems identified: current behavior vs should-be, in plain English (no code)
- Open questions for implementation
- Broader issues surfaced during the session

After writing, if you keep an index in `docs/plans/`, add or update the entry for this plan directory.

## How the session works

### Step 1 -- Inspect the architecture

Read the relevant context before asking anything. The goal is to surface concrete options grounded in how things actually work -- not hypotheticals. Depending on the scenario, inspect:

**Skills and workflows:**
- The relevant skill file(s) in `.claude/skills/<skill-name>/SKILL.md`
- Any scripts the skill uses (`.claude/skills/<skill-name>/scripts/`)
- Related skills that upstream or downstream from this one

**Integrations:**
- `.env.example` for available credentials and configured services
- Relevant CLI tools and MCP servers configured in the project
- How the integration is currently called in existing skills

Key integrations to check when relevant: any CLI tools (email, CRM, scraping), MCP servers (database, task manager, calendar, communication), and APIs referenced in `.env.example` or existing skills

**Data and output:**
- File structure in `docs/` for the relevant workflow (e.g., `docs/prospecting/`, `docs/define-it/`)
- Existing output files from prior sessions to understand the expected shape

**Context files:**
- the business context in the knowledge base (`knowledge/business/`) if the decision has strategic implications
- `CLAUDE.md` if rules or constraints may affect the behavior

Only read what is actually needed for the scenario.

### Step 2 -- Restate the problem

Write a plain-English paragraph: what is currently happening (or missing), what the desired behavior should be, and why the gap matters. Confirm the operator agrees before asking any questions.

### Step 3 -- Ask questions one at a time

Each question has:
- A short explanation of why this decision matters
- A concrete scenario (e.g., "data import: a scraped result has a domain that already exists in the CRM leads table")
- Multiple choice options (A, B, C...) generated from actual code, config, and context -- not hypotheticals
- A "write your own" option

Format questions so the operator can answer fast: "A", "B", "mix of A and C", or a one-liner. The skill does the translating.

Rules:
- One question at a time. Never batch questions.
- Wait for the answer. Confirm it back as a behavior paragraph before moving on.
- Let each answer shape the next question -- follow up, go deeper, or move to the next area. Do not pre-plan all questions upfront.

### Step 4 -- Write the spec

After all questions are answered, write `decisions.md` into the plan directory with:
- Overview and conclusion
- Each decision with reasoning
- Files and systems identified (plain English: current vs should-be)
- Open questions for implementation
- Any broader issues surfaced

Confirm with the operator that the spec is complete, then it is ready for plan mode.

## Rules

- Options must come from inspecting actual skills, configs, and integrations -- not hypotheticals
- Always include a "write your own" option
- Do not implement anything -- only produce decisions
- Keep the spec in plain English -- technical and non-technical readers should both be able to read it
- If the problem is not well-defined yet, say so and ask the operator to clarify before running the session
- When evaluating approach options, flag cases where one path produces the same result with meaningfully fewer tokens. It does not need to dominate the discussion, but obvious savings are worth surfacing as a decision point.
