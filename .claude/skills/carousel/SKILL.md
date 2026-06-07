---
name: carousel
description: >
  Generate branded social media carousels (Instagram, LinkedIn) as PNG slides on demand.
  Writes the copy in a hook -> value -> CTA structure, builds a slide spec, and renders branded
  PNGs via an HTML/CSS template screenshotted with headless Chromium. Use when Yoan says
  "make a carousel", "make a LinkedIn/Instagram carousel about X", "turn this into a carousel",
  "carousel slides for [topic]", or pastes content and asks to make it a carousel.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: content-generation
  updated: 2026-05-31
---

# carousel

Produce on-brand carousel slides from a topic or a piece of content. The look is typography-first
(no mascot): bold Inter headlines, brand blue accent on the key line, a hand-drawn underline,
slide counter, and the company logo. Output is PNG slides ready to post.

The engine is HTML/CSS rendered to PNG with Puppeteer. HTML is reproducible and on-brand every
time, unlike image generation. Copy is written by the assistant; layout comes from the template.

## When to Use

- "Make a carousel about [topic]"
- "Turn this [article/post/idea] into a LinkedIn carousel"
- "Carousel slides for [topic]"
- Any request to produce multi-slide social content

## One-time Setup

Puppeteer must be installed in the skill folder (downloads/reuses cached Chromium):

```bash
cd .claude/skills/carousel && npm install
```

If `npm install` was already run, skip it. The renderer falls back to a project-level
Puppeteer install if the skill's local install is missing.

## Workflow

1. **Get the brief.** Topic, angle, target platform, and CTA. If the user pasted content,
   extract the core points. If the angle or CTA is unclear, ask, do not invent.
2. **Write the copy.** 5-7 slides. Structure:
   - **Slide 1 (hook):** stop-the-scroll headline + one-line promise. This is 80% of performance.
   - **Slides 2-N (value):** one idea per slide. Use `point`, `stat`, or `chart` types.
   - **Last slide (cta):** one clear action ("Comment 'X' for the link", "DM me 'audit'").
   - Keep headlines short. Bold the payoff. Lead with the point (no filler,
     no em dashes, no double dashes).
3. **Build the spec.** Write a JSON file to `examples/<name>.json` (or `output/<name>.json`)
   following the schema below.
4. **Render.**
   ```bash
   cd .claude/skills/carousel
   node scripts/render.mjs <path-to-spec.json>
   ```
   PNGs land in `output/<spec-name>/slide-NN.png` plus a `_preview.html`.
5. **Review.** Read the PNGs back, check each visually, fix copy/layout, re-render. Then give
   Yoan the output folder path.

## Spec Schema

```json
{
  "format": "instagram_portrait",   // instagram_portrait | instagram_square | linkedin | story
  "logo": true,                      // show company logo top-left (default true)
  "accent": "#ea580c",               // optional brand overrides
  "slides": [ ... ]
}
```

`headline` is an array of lines. `accentLine` is the 0-based index of the line rendered in
accent blue. Keep 2-3 lines per headline.

### Slide types

**hook** - opening slide
```json
{ "type": "hook", "headline": ["Most crews quit", "within 18 months."], "accentLine": 1,
  "subtext": "Ours don't. Here's why.", "underlineSubtext": true }
```

**point** - one idea, optional bullets
```json
{ "type": "point", "headline": ["It starts with", "the schedule."],
  "accentLine": 1, "bullets": ["Shifts posted three weeks out", "No surprise weekend calls"] }
```

**stat** - big number callout
```json
{ "type": "stat", "headline": ["We keep", "our people."], "accentLine": 1,
  "stat": "92%", "statUnit": "crew retention" }
```

**chart** - simple bar chart (1 or 2 bars per group; `b` optional for before/after)
```json
{ "type": "chart", "headline": ["Turnover, before", "we fixed scheduling."], "accentLine": 1,
  "note": "(annual turnover %, before vs after)",
  "bars": [ { "label": "Laborers", "a": 34, "b": 12 }, { "label": "Foremen", "a": 22, "b": 6 } ] }
```

**cta** - closing action
```json
{ "type": "cta", "headline": ["Hiring carpenters", "and foremen now."], "accentLine": 1,
  "cta": { "comment": "Build", "text": "and we'll send the openings" } }
```

Any slide also accepts `subtext`, `note`, and `bullets` regardless of type.

## Brand (defaults)

- Background `#F8FAFC`, text `#0F172A`, accent `#ea580c`, primary `#1e293b`, secondary `#f59e0b`
- Fonts: Inter (loaded from Google Fonts at render time)
- Logo: `assets/logo-placeholder.png` (replace with your own logo asset)
- Subtle noise overlay for a premium finish

## Notes

- Output PNGs are 2x (e.g. 2160x2700 for instagram_portrait) for crisp retina posting.
- `--out <dir>` overrides the output folder; `--scale 1` for 1x.
- LinkedIn carousels post as a PDF document; assemble the PNGs into a PDF before uploading
  (the docx/pdf skills can do this) or upload individually on Instagram.
- `output/` is git-ignored. Keep brand changes in `scripts/render.mjs` (the CSS block).
