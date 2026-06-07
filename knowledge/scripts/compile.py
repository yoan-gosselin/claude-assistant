"""
Compile source files into structured knowledge articles.

Usage:
    uv run python scripts/compile.py                       # compile new/changed daily logs only
    uv run python scripts/compile.py --sources             # compile files listed in sources.md
    uv run python scripts/compile.py --all                 # compile daily logs + sources
    uv run python scripts/compile.py --file path/to/file   # compile a specific file
    uv run python scripts/compile.py --sources --force     # recompile even if hash unchanged
    uv run python scripts/compile.py --dry-run             # show what would be compiled
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from config import (
    AGENTS_FILE,
    PROJECT_ROOT,
    BUSINESS_DIR,
    COMPANIES_DIR,
    DAILY_DIR,
    KNOWLEDGE_DIR,
    PEOPLE_DIR,
    SOURCES_FILE,
    now_iso,
)
from utils import (
    file_hash,
    list_raw_files,
    list_wiki_articles,
    load_state,
    read_wiki_index,
    save_state,
)


def load_sources() -> list[Path]:
    """Parse sources.md and return a deduplicated list of existing source paths."""
    if not SOURCES_FILE.exists():
        print(f"Error: {SOURCES_FILE} not found")
        sys.exit(1)

    paths: list[Path] = []
    seen: set[Path] = set()

    for line in SOURCES_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("- "):
            continue
        pattern = line[2:].strip()
        if not pattern:
            continue

        if "*" in pattern:
            # Expand glob relative to project root
            matched = sorted(PROJECT_ROOT.glob(pattern))
            for p in matched:
                if p not in seen:
                    seen.add(p)
                    paths.append(p)
        else:
            p = PROJECT_ROOT / pattern
            if p.exists():
                if p not in seen:
                    seen.add(p)
                    paths.append(p)
            else:
                print(f"  Warning: source not found: {pattern}")

    return paths


def _build_existing_context() -> str:
    """Read all existing wiki articles into a single context block."""
    existing = {}
    for article_path in list_wiki_articles():
        rel = article_path.relative_to(KNOWLEDGE_DIR)
        existing[str(rel)] = article_path.read_text(encoding="utf-8")

    if not existing:
        return "(No existing articles yet)"

    parts = []
    for rel_path, content in existing.items():
        parts.append(f"### {rel_path}\n```markdown\n{content}\n```")
    return "\n\n".join(parts)


async def compile_source_file(source_path: Path, state: dict) -> float:
    """Compile a repo source file into knowledge articles. Returns API cost."""
    from claude_agent_sdk import (
        AssistantMessage,
        ClaudeAgentOptions,
        ResultMessage,
        TextBlock,
        query,
    )

    rel_path = source_path.relative_to(PROJECT_ROOT)
    source_content = source_path.read_text(encoding="utf-8")
    schema = AGENTS_FILE.read_text(encoding="utf-8")
    wiki_index = read_wiki_index()
    existing_context = _build_existing_context()
    timestamp = now_iso()

    prompt = f"""You are a knowledge compiler for an AI operations assistant.
Your job is to read a repo source file and extract business intelligence into structured wiki articles.

## Schema (AGENTS.md)

{schema}

## Current Wiki Index

{wiki_index}

## Existing Wiki Articles

{existing_context}

## Source File to Compile

**File path (relative to project root):** {rel_path}

{source_content}

## Your Task

Read the source file above and compile it into wiki articles following the AGENTS.md schema exactly.
Use the source file path to infer the relation type per Section 3 of AGENTS.md.

### Steps:

1. Identify all companies, people, and business topics in the source
2. For each company: CREATE or UPDATE a `companies/` article using the Company Article Format (Section 4)
3. For each qualifying KDM (Section 7): CREATE or UPDATE a `people/` article using the People Article Format (Section 5)
4. For each business topic: CREATE or UPDATE a `business/` article using the Business Article Format (Section 6)
5. UPDATE `knowledge/index.md` -- add new rows, update `updated` dates on modified rows
6. APPEND to `knowledge/log.md`:
   ```
   ## [{timestamp}] compile | {rel_path}
   - Source: {rel_path}
   - Articles created: [[companies/x]], [[people/y]], [[business/z]]
   - Articles updated: (list any)
   ```

### File paths to write to:
- Company articles: {COMPANIES_DIR}/
- People articles: {PEOPLE_DIR}/
- Business articles: {BUSINESS_DIR}/
- Index: {KNOWLEDGE_DIR / 'index.md'}
- Log: {KNOWLEDGE_DIR / 'log.md'}

### Quality standards:
- Follow AGENTS.md article formats exactly -- complete YAML frontmatter, all required sections
- Use `(none yet)` for empty sections rather than leaving them blank
- Wikilinks use `[[path/slug]]` format without `.md` extension
- If the source has nothing worth extracting, write ONLY to the log: "No extractable knowledge found"
- Do not create articles for information that is already fully captured in existing articles
"""

    cost = 0.0

    try:
        async for message in query(
            prompt=prompt,
            options=ClaudeAgentOptions(
                cwd=str(PROJECT_ROOT),
                system_prompt={"type": "preset", "preset": "claude_code"},
                allowed_tools=["Read", "Write", "Edit", "Glob", "Grep"],
                permission_mode="acceptEdits",
                max_turns=40,
            ),
        ):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        pass
            elif isinstance(message, ResultMessage):
                cost = message.total_cost_usd or 0.0
                print(f"  Cost: ${cost:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
        return 0.0

    state_key = str(rel_path)
    state.setdefault("ingested", {})[state_key] = {
        "hash": file_hash(source_path),
        "compiled_at": now_iso(),
        "cost_usd": cost,
    }
    state["total_cost"] = state.get("total_cost", 0.0) + cost
    save_state(state)

    return cost


async def compile_daily_log(log_path: Path, state: dict) -> float:
    """Compile a daily session log into knowledge articles. Returns API cost."""
    from claude_agent_sdk import (
        AssistantMessage,
        ClaudeAgentOptions,
        ResultMessage,
        TextBlock,
        query,
    )

    log_content = log_path.read_text(encoding="utf-8")
    schema = AGENTS_FILE.read_text(encoding="utf-8")
    wiki_index = read_wiki_index()
    existing_context = _build_existing_context()
    timestamp = now_iso()

    prompt = f"""You are a knowledge compiler for an AI operations assistant.
Your job is to read a daily session log and extract business intelligence into structured wiki articles.

## Schema (AGENTS.md)

{schema}

## Current Wiki Index

{wiki_index}

## Existing Wiki Articles

{existing_context}

## Daily Log to Compile

**File:** {log_path.name}

{log_content}

## Your Task

Read the daily log above and compile it into wiki articles following the AGENTS.md schema exactly.

### Steps:

1. Identify business decisions, entity intelligence, and operational patterns
2. For any company mentioned with new information: CREATE or UPDATE a `companies/` article
3. For any qualifying KDM (Section 7 of AGENTS.md): CREATE or UPDATE a `people/` article
4. For business topics, decisions, or patterns: CREATE or UPDATE a `business/` article
5. UPDATE `knowledge/index.md`
6. APPEND to `knowledge/log.md`:
   ```
   ## [{timestamp}] compile | {log_path.name}
   - Source: daily/{log_path.name}
   - Articles created: (list)
   - Articles updated: (list)
   ```

### File paths to write to:
- Company articles: {COMPANIES_DIR}/
- People articles: {PEOPLE_DIR}/
- Business articles: {BUSINESS_DIR}/
- Index: {KNOWLEDGE_DIR / 'index.md'}
- Log: {KNOWLEDGE_DIR / 'log.md'}

### Quality standards:
- Follow AGENTS.md article formats exactly
- If nothing worth saving was in this log, write ONLY to the log: "No extractable knowledge found"
"""

    cost = 0.0

    try:
        async for message in query(
            prompt=prompt,
            options=ClaudeAgentOptions(
                cwd=str(PROJECT_ROOT),
                system_prompt={"type": "preset", "preset": "claude_code"},
                allowed_tools=["Read", "Write", "Edit", "Glob", "Grep"],
                permission_mode="acceptEdits",
                max_turns=30,
            ),
        ):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        pass
            elif isinstance(message, ResultMessage):
                cost = message.total_cost_usd or 0.0
                print(f"  Cost: ${cost:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
        return 0.0

    state_key = log_path.name
    state.setdefault("ingested", {})[state_key] = {
        "hash": file_hash(log_path),
        "compiled_at": now_iso(),
        "cost_usd": cost,
    }
    state["total_cost"] = state.get("total_cost", 0.0) + cost
    save_state(state)

    return cost


def _needs_compile(path: Path, state_key: str, state: dict, force: bool) -> bool:
    if force:
        return True
    prev = state.get("ingested", {}).get(state_key, {})
    if not prev:
        return True
    return prev.get("hash") != file_hash(path)


def main():
    parser = argparse.ArgumentParser(description="Compile source files into knowledge articles")
    parser.add_argument("--sources", action="store_true", help="Compile files listed in sources.md")
    parser.add_argument("--all", action="store_true", help="Compile daily logs + sources")
    parser.add_argument("--file", type=str, help="Compile a specific file (path relative to project root or absolute)")
    parser.add_argument("--force", action="store_true", help="Recompile even if hash is unchanged")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be compiled without running")
    args = parser.parse_args()

    state = load_state()

    # -- Single file mode --
    if args.file:
        target = Path(args.file)
        if not target.is_absolute():
            target = PROJECT_ROOT / args.file
            if not target.exists():
                target = DAILY_DIR / Path(args.file).name
        if not target.exists():
            print(f"Error: {args.file} not found")
            sys.exit(1)

        if args.dry_run:
            print(f"[DRY RUN] Would compile: {target}")
            return

        print(f"Compiling {target}...")
        if target.parent == DAILY_DIR:
            cost = asyncio.run(compile_daily_log(target, state))
        else:
            cost = asyncio.run(compile_source_file(target, state))
        print(f"Done. Cost: ${cost:.4f}")
        return

    # -- Build work queue --
    daily_queue: list[Path] = []
    source_queue: list[Path] = []

    if args.sources or args.all:
        all_sources = load_sources()
        for p in all_sources:
            key = str(p.relative_to(PROJECT_ROOT))
            if _needs_compile(p, key, state, args.force):
                source_queue.append(p)

    if not args.sources or args.all:
        for log_path in list_raw_files():
            if _needs_compile(log_path, log_path.name, state, args.force):
                daily_queue.append(log_path)

    to_compile = daily_queue + source_queue

    if not to_compile:
        print("Nothing to compile -- everything is up to date.")
        return

    print(f"{'[DRY RUN] ' if args.dry_run else ''}Files to compile ({len(to_compile)}):")
    for f in daily_queue:
        print(f"  [daily]  {f.name}")
    for f in source_queue:
        print(f"  [source] {f.relative_to(PROJECT_ROOT)}")

    if args.dry_run:
        return

    total_cost = 0.0
    total = len(to_compile)
    errors = 0

    for i, log_path in enumerate(daily_queue, 1):
        print(f"\n[{i}/{total}] {log_path.name}", flush=True)
        try:
            cost = asyncio.run(compile_daily_log(log_path, state))
            total_cost += cost
        except Exception as e:
            print(f"  SKIP (unhandled error): {e}", flush=True)
            errors += 1

    offset = len(daily_queue)
    for i, source_path in enumerate(source_queue, 1):
        rel = source_path.relative_to(PROJECT_ROOT)
        print(f"\n[{offset + i}/{total}] {rel}", flush=True)
        try:
            cost = asyncio.run(compile_source_file(source_path, state))
            total_cost += cost
        except Exception as e:
            print(f"  SKIP (unhandled error): {e}", flush=True)
            errors += 1

    articles = list_wiki_articles()
    print(f"\nDone. {len(articles)} articles in knowledge base. Total cost: ${total_cost:.4f}. Errors: {errors}")


if __name__ == "__main__":
    main()
