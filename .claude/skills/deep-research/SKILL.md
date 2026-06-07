---
name: deep-research
description: Extraction toolkit for the search-specialist agent. Provides Firecrawl (JS scraping), Tavily (AI search), and YouTube transcripts. Invoked internally by search-specialist -- do NOT dispatch directly. Also auto-triggers for standalone research tasks when search-specialist agent is not running.
---

# Deep Research

Tavily finds pages. Firecrawl extracts them. The YouTube transcript API pulls video content. Sonnet synthesizes into a structured report.

## Role in the Research Stack

**Primary role:** Extraction toolkit invoked by the `search-specialist` agent. When called by search-specialist, run Phases 1-3 (Decompose, Discover, Extract) and return all content + source URLs. Search-specialist handles synthesis.

**Standalone role:** Auto-triggers for direct research tasks when search-specialist agent is not orchestrating.

## Auto-Trigger Conditions

Activate automatically (no invocation needed) when the task includes any of:
- "research / find out / look into / investigate / deep dive"
- "analyze / compare [X vs Y]"
- "background on [topic/company/person]"
- "what is / how does / who is / what are the best"
- "summarize [topic or URL]"
- "learn about / understand [topic]"
- "pain points / market / competitors / tools / resources"
- "common issues / trends / landscape"
- Any URL where the task implies reading or understanding it
- Called by `search-specialist` with "Run Phases 1-3 on [topic]"

Also auto-triggers before completing a task queue item tagged as research-type (task involves gathering information to produce an output).

Announce before starting: "Using skill: `deep-research`"

## Agent Routing

- **Phase 1-2 (Decompose + Discover):** Sonnet inline -- requires judgment to frame sub-questions
- **Phase 3 (Extract):** Delegate parallel URL fetches to a parallel research subagent when 3+ URLs
  - Announce: "Routing to: parallel research subagent | Reason: parallel URL extraction, read-only"
- **Phase 4 (Synthesize):** Sonnet inline -- requires reasoning

## Environment Check

Before starting, check which API keys are available:

```bash
echo "Firecrawl: ${FIRECRAWL_API_KEY:+configured}" && \
echo "Tavily: ${TAVILY_API_KEY:+configured}"
```

| Keys available | Tier | Announce |
|---|---|---|
| Tavily + Firecrawl | Full | "Research tier: Full (Tavily + Firecrawl)" |
| Tavily only | Partial | "Research tier: Partial (Tavily + WebFetch)" |
| Neither | Minimal | "Research tier: Minimal (WebSearch + WebFetch)" |

Always announce the tier before starting.

## Tool Routing by Source Type

| Source | Primary tool | Fallback |
|---|---|---|
| General web pages | Tavily (find) -> Firecrawl (extract) | Tavily -> WebFetch |
| YouTube videos | YouTube transcript API (free, no key) | Note in report |
| GitHub repos | WebFetch raw README/source URL | GitHub MCP plugin (if available) |
| Local files / docs | Grep + Read | -- |
| News / recent events | Tavily with `topic: news` | WebSearch |

---

## Phase 1: Decompose

Break the research topic into 3-5 focused sub-questions covering:
- Core facts and definitions needed
- Context and background
- Competing perspectives or alternatives (if applicable)
- Recency requirements (is freshness critical?)
- Source types needed (repos, videos, company sites, industry reports)

Do not show this decomposition to the user unless asked.

---

## Phase 2: Discover (Tavily)

Run one Tavily search per sub-question:

```bash
curl -s -X POST https://api.tavily.com/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TAVILY_API_KEY" \
  -d '{
    "query": "<sub-question or topic>",
    "search_depth": "advanced",
    "include_answer": true,
    "include_raw_content": false,
    "max_results": 5
  }'
```

Capture from response:
- `answer` -- Tavily's synthesized answer (use as quick-win summary for that sub-question)
- `results[].url` -- URLs to extract in Phase 3
- `results[].title` + `results[].snippet` -- for relevance scoring before scraping

Classify each URL before scraping:
- Contains `youtube.com/watch` -> YouTube path (Phase 3b)
- Contains `github.com/<user>/<repo>` -> GitHub path (Phase 3c)
- Everything else -> Firecrawl/WebFetch path (Phase 3a)

Deduplicate URLs across sub-questions. Target 5-10 total URLs.

For time-sensitive topics, add `"topic": "news"` to the request body.
For competitive research, use `"include_domains": ["competitor.com"]` to focus.

---

## Phase 3: Extract

Delegate to a parallel research subagent when 3+ URLs exist. For 1-2 URLs, handle inline.

### 3a: Standard Web Pages (Firecrawl)

Firecrawl is the primary extractor -- handles JavaScript-rendered pages.

**Scrape a single URL:**

```bash
curl -s -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -d '{
    "url": "<target URL>",
    "formats": ["markdown"],
    "onlyMainContent": true,
    "timeout": 30000
  }'
```

**Crawl a full site (use sparingly -- costs more credits):**

```bash
curl -s -X POST https://api.firecrawl.dev/v1/crawl \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -d '{
    "url": "<base URL>",
    "limit": 5,
    "scrapeOptions": {
      "formats": ["markdown"],
      "onlyMainContent": true
    }
  }'
```

If Firecrawl key is missing: fall back to WebFetch tool with the URL directly.

### 3b: YouTube Videos (free transcript API)

Extract VIDEO_ID from the URL (`youtube.com/watch?v=VIDEO_ID`), then:

```bash
curl -s "https://www.youtube-transcript-api.andrej-hucko.workers.dev/?videoId=<VIDEO_ID>"
```

Fallback endpoint:
```bash
curl -s "https://yt-transcript-api.vercel.app/api/transcript?video_id=<VIDEO_ID>"
```

If both fail: note in report "Transcript unavailable for [URL] -- summarized from title/description only."

### 3c: GitHub Repositories

Read public repos directly, no auth required.

**For a specific repo:** WebFetch the raw README at
`https://raw.githubusercontent.com/<user>/<repo>/main/README.md` (try `master`
if `main` 404s). Fetch other raw files the same way (`package.json`, config
files) when project structure matters.

**For finding repos on a topic:** use Tavily or WebSearch scoped to `github.com`,
then pull each candidate's raw README and note its star count from the repo page.

If a GitHub MCP plugin is available, prefer its tools -- they handle search, file
reads, and commit history more cleanly. The skill works without it via the raw
fetches above.

---

## Phase 4: Synthesize

Sonnet handles this inline. Combine all extracted content into a structured report:

```markdown
# Research: [Topic]
Date: [YYYY-MM-DD] | Sources: [N] | Tier: [Full/Partial/Minimal]

## TL;DR
- [Key finding 1]
- [Key finding 2]
- [Key finding 3]

## Key Findings

### [Sub-topic or question]
[2-4 sentences synthesizing findings across sources] [1][2]

### [Sub-topic or question]
[Content] [3]

## Source Index
| # | Source | Type | Quality |
|---|--------|------|---------|
| 1 | [Title](URL) | Article/Repo/Video | High/Medium/Low |

## Gaps and Caveats
- [What was not found or remains unclear]
- [Conflicting information between sources]
- [Date-sensitivity notes -- "as of [date]"]
- [Sources that were paywalled or failed to load]
```

Quality signals:
- **High:** Primary source, official docs, < 6 months old
- **Medium:** Secondary analysis, 6-18 months old
- **Low:** Unverified, outdated, or indirectly relevant

---

## Notes

- Always use `search_depth: advanced` in Tavily -- significantly better results
- Always use `onlyMainContent: true` in Firecrawl -- strips nav/footer noise
- Do not crawl full sites unless the user explicitly asks for site-wide research
- YouTube auto-generated captions are often inaccurate for technical content -- flag this in the report
- If researching something time-sensitive, add `"topic": "news"` to Tavily request
- For competitive research tasks, use `include_domains` to focus Tavily on specific sites
- Firecrawl free tier: 500 credits/month. Tavily free tier: 1,000 searches/month. Use judiciously.
- Get API keys: firecrawl.dev and tavily.com -- both have free tiers sufficient for this use case
