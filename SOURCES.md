# Sanitization Audit Log

This repo is a sanitized, public copy of the Claude Code system I run to operate my business.
It is real production infrastructure (skills, knowledge hooks, an MCP layer), with all
confidential data removed and replaced by a coherent demo dataset.

## Ground rules

- Zero secrets, API keys, or real credentials.
- No real client, lead, or contact names or data.
- No real revenue, pricing, or strategy numbers.
- No private absolute filesystem paths.
- The knowledge base shipped here is entirely fabricated demo data for a fictional construction
  company, so the hooks and skills can be demonstrated end to end.

Every file below was reviewed and copied in deliberately. This log records what was included,
what was changed, and why.

## File-by-file

### Hooks, scripts, settings (mechanism, generic)

| File / area | Action | Notes |
|---|---|---|
| `knowledge/hooks/session-start.py` | Included as-is | Already generic; relative path discovery; injects index + recent daily log |
| `knowledge/hooks/pre-compact.py` | Included as-is | Generic transcript extraction before compaction |
| `knowledge/hooks/session-end.py` | Included as-is | Generic transcript extraction at session end |
| `knowledge/scripts/compile.py` | Sanitized | internal root-path constant -> `PROJECT_ROOT`; compiler prompt de-branded ("AI operations assistant"); private-name references genericized |
| `knowledge/scripts/config.py` | Sanitized | internal root-path constant -> `PROJECT_ROOT`; docstring de-branded; relative path constants only |
| `knowledge/scripts/utils.py` | Sanitized | Docstring de-branded; otherwise generic wiki helpers |
| `knowledge/scripts/flush.py` | Included as-is | Generic memory extraction; no branded or private content |
| `knowledge/scripts/lint.py` | Included as-is | Generic wiki linter |
| `knowledge/scripts/query.py` | Included as-is | Generic wiki query helper |
| `knowledge/pyproject.toml` | Included as-is | Generic (KB tooling deps) |
| `.claude/settings.json` | Sanitized | Hook wiring kept; absolute private home-directory paths replaced with repo-relative `./knowledge/...` |
| `.claude/rules/communication-style.md` | Sanitized (added) | Writing-style rules referenced by multiple skills; real email/phone -> placeholder signature block, teammate name removed, de-branded |
| `.claude/settings.local.json` | Excluded | Not copied: 100+ permission entries, absolute paths, internal API allowlists, key references |
| `knowledge/scripts/{*.log, state.json, last-flush.json, session-flush-*.md, __pycache__}` | Excluded | Runtime artifacts and real captured session content |

### Skills (`.claude/skills/`)

Every skill was copied then sanitized individually. `node_modules`, `__pycache__`, and real
generated output were excluded. The skill `name:` field (the trigger id) was preserved; brand
references in descriptions and bodies were genericized to a fictional operator ("Summit Builders")
and a generic CRM. Real person/company names found in examples were replaced.

| Skill | Tier | Notes |
|---|---|---|
| `skill-creator` | Light | Anthropic-authored, already generic; no changes needed |
| `youtube-transcript` | Light | `author` de-branded |
| `instagram-reel-transcript` | Light | `author` de-branded; help string root-path reference -> "repo root" |
| `playwright-cli` | Light | `author` de-branded; absolute `PLAYWRIGHT_MCP_OUTPUT_DIR` path -> repo-relative |
| `define-it` | Light | CRM/API examples genericized; "Yoan" -> "the operator"; private plan-path examples genericized |
| `calendar` | Light | Example slug genericized; assistant-name references -> "context handoff" |
| `find-email` | Light | Real example contact (a real person from lead research) -> "Jane Smith / acmeconstruction.example"; absolute `.env` path -> `source .env` |
| `email-draft` | Light | Real work email + phone removed from signatures -> placeholder block; two-account business context genericized |
| `carousel` | Light | Real brand logo asset DELETED + replaced with neutral placeholder; rendered-output folder with embedded logo DELETED; package name + brand voice genericized |
| `gmail-triage` | Heavy | private CRM lead references -> "CRM contacts"; MCP/API refs genericized; hardcoded user email -> env var; absolute script path -> relative |
| `relationship-brief` | Heavy | CRM/Gmail/Todoist/LinkedIn sources genericized; Instantly + Fireflies specifics removed; LinkedIn cache path -> relative |
| `deep-research` | Heavy (light touch) | Private `.env` path prefixes stripped; Notion-queue specifics genericized; "Yoan" -> "the user" |
| `prospecting` | Heavy | Internal API URL/endpoints -> generic CRM API; real verticals -> generic; internal logger name -> `assistant` |
| `opportunity-tracker` | Heavy | Reframed from an internal product-specific skill into a generic sales deal tracker; tokens `crm:deal:`/`crm:company:`; internal endpoints + MCP/CLI refs genericized |
| `cfo-advisor` | Heavy | All real financial figures and client data -> placeholders; revenue/invoice API genericized; Stripe public endpoint kept |
| `daily-brief` | Heavy | CRM/Fireflies/Instantly data sources genericized; absolute paths -> relative; real names in examples -> placeholders; MST/location signal removed |
| `meeting-debrief` | Heavy (added) | Internal CRM MCP refs -> generic CRM; Fireflies + Todoist genericized to a transcription provider + Tasks MCP; real operator/teammate names -> "the user"/"the assistant"; dangling rules-path reference dropped |

**Out of scope this phase** (deferred to a separate job-search-focused repo): `job-research`,
`job-triage`, `application-followup`, `build-report-deck`, `resume`. Not copied.

### Agents (`.claude/agents/`)

| File | Action | Notes |
|---|---|---|
| `search-specialist.md` | Included as-is | Generic web-research agent, no private content |
| `gtm-sourcing.md` | Sanitized | De-branded to a generic CRM; the two stages that referenced GTM skills not in this repo were reframed as conceptual discovery/enrichment steps; find-email + prospecting stages retained |

### Knowledge base (`knowledge/`) -- fully fabricated demo

The entire knowledge base is invented demo content for a fictional commercial general
contractor, **Summit Builders** (Denver, CO). No real companies, people, or numbers. It exists
so the hooks, compile, and query mechanisms can be demonstrated end to end. Verified: the
SessionStart hook loads `index.md` + the recent daily log and produces a coherent briefing.

| Path | Action | Notes |
|---|---|---|
| `knowledge/AGENTS.md` | Rewritten | Generic wiki schema (article formats); de-branded from the private version |
| `knowledge/index.md` | Fabricated | 12-row index over the demo articles; this is what SessionStart injects |
| `knowledge/companies/*.md` (4) | Fabricated | Cornerstone Developers, Acme Concrete, Northwind Mechanical, Ridgeline Retail Group |
| `knowledge/people/*.md` (3) | Fabricated | Jane Smith, John Doe, Maria Garcia (cross-linked to companies) |
| `knowledge/business/summit-builders/*.md` (4) | Fabricated | overview, services, gtm-notes, tool-stack |
| `knowledge/associations/*.md` (1) | Fabricated | Mountain West Builders Association |
| `knowledge/daily/2026-06-0{5,6}.md` (2) | Fabricated | Sample daily logs referencing the demo entities |
| `knowledge/sources.md`, `knowledge/README.md` | Fabricated | Demo source list + KB explainer |
| Real `knowledge/{business(real), log.md, AGENTS.md(real), reports/, qa/, index.md(real)}` | Excluded | Never copied |

### Top-level identity files

| File | Action | Notes |
|---|---|---|
| `CLAUDE.md` | Rewritten | Generic Summit Builders operating instructions; structural patterns (skills, hooks, KB, MCP) kept; all business specifics (revenue, pricing, team, priorities) stripped; "About this repo" sanitization note added |
| `README.md` | Written | First-person builder framing; explains the three core pieces and the sanitization-as-feature |
| `.env.example` | Sanitized | Generic var names only; removed the internal API key var, the two-account (org/personal) `CAL_API_KEY_*` split (-> single `CAL_API_KEY`), and value-revealing comments; added `API_SPEC_URL` / `API_BASE_URL` / `API_KEY` for the openapi-mcp-server |
| `.mcp.json.example` | Written | Pattern only: `openapi` (companion repo) + notion/apify/supabase/todoist; removed the two internal/private MCP servers; no real URLs or auth; real `.mcp.json` git-ignored, never shipped |
| `.gitignore` | Written | Ignores `.env`, real `.mcp.json`, `settings.local.json`, node_modules, dist, caches, session-flush artifacts |
