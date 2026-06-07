// Carousel renderer.
// Usage: node scripts/render.mjs <spec.json> [--out <dir>] [--scale 2]
// Reads a slide spec, builds branded HTML, screenshots each slide to PNG.

import { readFileSync, mkdirSync, writeFileSync, existsSync } from "node:fs";
import { dirname, resolve, join, basename } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SKILL_DIR = resolve(__dirname, "..");

// --- args -------------------------------------------------------------------
const argv = process.argv.slice(2);
const specPath = argv.find((a) => !a.startsWith("--"));
if (!specPath) {
  console.error("Usage: node scripts/render.mjs <spec.json> [--out <dir>] [--scale 2]");
  process.exit(1);
}
const outFlag = argv.indexOf("--out");
const scaleFlag = argv.indexOf("--scale");
const scale = scaleFlag !== -1 ? Number(argv[scaleFlag + 1]) : 2;

const spec = JSON.parse(readFileSync(resolve(specPath), "utf8"));
const specName = basename(specPath).replace(/\.json$/, "");
const outDir =
  outFlag !== -1
    ? resolve(argv[outFlag + 1])
    : join(SKILL_DIR, "output", specName);
mkdirSync(outDir, { recursive: true });

// --- brand ------------------------------------------------------------------
const BRAND = {
  bg: spec.bg || "#F8FAFC",
  text: spec.text || "#0F172A",
  accent: spec.accent || "#ea580c",
  primary: spec.primary || "#1e293b",
  secondary: spec.secondary || "#f59e0b",
  muted: "#64748B",
};

const FORMATS = {
  instagram_portrait: { w: 1080, h: 1350 },
  instagram_square: { w: 1080, h: 1080 },
  linkedin: { w: 1080, h: 1350 },
  story: { w: 1080, h: 1920 },
};
const fmt = FORMATS[spec.format] || FORMATS.instagram_portrait;

const showLogo = spec.logo !== false;
const logoPath = join(SKILL_DIR, "assets", "logo-placeholder.png");
const logoData = showLogo && existsSync(logoPath)
  ? "data:image/png;base64," + readFileSync(logoPath).toString("base64")
  : null;

// --- helpers ----------------------------------------------------------------
const esc = (s = "") =>
  String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// headline is an array of lines; accentLine (0-based) is rendered in accent color.
function headlineHTML(lines = [], accentIndex = null) {
  return lines
    .map((line, i) => {
      const cls = i === accentIndex ? "hl-accent" : "";
      return `<span class="hl-line ${cls}">${esc(line)}</span>`;
    })
    .join("");
}

const squiggle = `<svg class="squiggle" viewBox="0 0 300 16" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg"><path d="M2 11 C 50 2, 90 2, 140 9 S 240 16, 298 6" fill="none" stroke="${BRAND.accent}" stroke-width="5" stroke-linecap="round"/></svg>`;

const chrome = (n, total) => `
  <div class="chrome">
    ${logoData ? `<img class="logo" src="${logoData}" alt="logo"/>` : `<div></div>`}
    <div class="counter">${n}/${total}</div>
  </div>`;

// --- per-slide-type renderers ----------------------------------------------
function renderSlide(slide, idx, total) {
  const n = idx + 1;
  const type = slide.type || "point";

  const headline = `<h1 class="headline">${headlineHTML(
    slide.headline || [],
    slide.accentLine ?? null
  )}</h1>`;

  let body = "";

  if (slide.subtext) {
    body += `<p class="subtext ${slide.underlineSubtext ? "underlined" : ""}">${esc(
      slide.subtext
    )}${slide.underlineSubtext ? squiggle : ""}</p>`;
  }

  if (slide.note) body += `<p class="note">${esc(slide.note)}</p>`;

  if (slide.bullets) {
    body += `<ul class="bullets">${slide.bullets
      .map((b) => `<li>${esc(b)}</li>`)
      .join("")}</ul>`;
  }

  if (type === "stat" && slide.stat) {
    body += `<div class="stat-box"><span class="stat-num">${esc(
      slide.stat
    )}</span>${slide.statUnit ? `<span class="stat-unit">${esc(slide.statUnit)}</span>` : ""}</div>`;
  }

  if (type === "chart" && slide.bars) {
    const max = Math.max(...slide.bars.flatMap((b) => [b.a || 0, b.b || 0]), 1);
    const bars = slide.bars
      .map((b) => {
        const ha = ((b.a || 0) / max) * 100;
        const hb = ((b.b || 0) / max) * 100;
        const second = b.b != null
          ? `<div class="bar bar-b" style="height:${hb}%"></div>`
          : "";
        return `<div class="bar-group"><div class="bars"><div class="bar bar-a" style="height:${ha}%"></div>${second}</div><span class="bar-label">${esc(
          b.label
        )}</span></div>`;
      })
      .join("");
    body += `<div class="chart">${bars}</div>`;
  }

  if (type === "cta" && slide.cta) {
    body += `<div class="cta-box"><span class="cta-pre">Comment</span> <span class="cta-word">"${esc(
      slide.cta.comment
    )}"</span> <span class="cta-text">${esc(slide.cta.text || "for the link")}</span></div>`;
  }

  return `
  <section class="slide ${type}" style="width:${fmt.w}px;height:${fmt.h}px">
    ${chrome(n, total)}
    <div class="content">
      ${headline}
      ${body}
    </div>
  </section>`;
}

// --- page -------------------------------------------------------------------
const HEAD = `<!doctype html><html><head><meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { height:100%; }
  body { background:${BRAND.bg}; font-family:'Inter',system-ui,sans-serif; }
  .slide {
    position:relative; background:${BRAND.bg}; color:${BRAND.text};
    display:flex; flex-direction:column; overflow:hidden;
    padding: 96px 90px;
  }
  .slide::after {
    content:""; position:absolute; inset:0; pointer-events:none; opacity:0.035; z-index:2;
    background:url('data:image/svg+xml,%3Csvg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg"%3E%3Cfilter id="n"%3E%3CfeTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="3"/%3E%3C/filter%3E%3Crect width="100%25" height="100%25" filter="url(%23n)"/%3E%3C/svg%3E');
  }
  .chrome { display:flex; justify-content:space-between; align-items:center; position:relative; z-index:3; }
  .logo { width:84px; height:84px; border-radius:20px; object-fit:cover; }
  .counter {
    background:${BRAND.text}; color:#fff; font-weight:700; font-size:30px;
    padding:8px 22px; border-radius:999px; letter-spacing:0.02em;
  }
  .content { flex:1; min-height:0; display:flex; flex-direction:column; justify-content:center; position:relative; z-index:3; }
  .headline { font-weight:900; line-height:1.02; letter-spacing:-0.02em; font-size:104px; }
  .hl-line { display:block; }
  .hl-accent { color:${BRAND.accent}; }
  .subtext {
    position:relative; display:inline-block; margin-top:44px;
    font-size:46px; font-weight:700; color:${BRAND.text}; line-height:1.15;
  }
  .subtext.underlined { padding-bottom:26px; }
  .squiggle { position:absolute; left:0; bottom:0; width:min(100%, 520px); height:20px; }
  .note { margin-top:28px; font-size:34px; font-weight:600; color:${BRAND.muted}; line-height:1.2; max-width:70%; }
  .bullets { margin-top:40px; list-style:none; display:flex; flex-direction:column; gap:26px; }
  .bullets li {
    font-size:42px; font-weight:600; padding-left:54px; position:relative; line-height:1.2;
  }
  .bullets li::before {
    content:""; position:absolute; left:0; top:14px; width:26px; height:26px;
    border-radius:8px; background:${BRAND.accent};
  }
  .stat-box {
    margin-top:52px; align-self:flex-start; display:flex; align-items:baseline; gap:14px;
    background:rgba(234,88,12,0.10); padding:32px 48px; border-radius:28px;
  }
  .stat-num { font-size:120px; font-weight:900; color:${BRAND.accent}; letter-spacing:-0.03em; }
  .stat-unit { font-size:52px; font-weight:800; color:${BRAND.text}; }
  .chart { margin-top:64px; height:480px; display:flex; align-items:flex-end; gap:54px; padding:0 10px; }
  .bar-group { flex:1; display:flex; flex-direction:column; align-items:center; height:100%; justify-content:flex-end; }
  .bars { display:flex; align-items:flex-end; gap:14px; height:100%; width:100%; justify-content:center; }
  .bar { width:46px; border-radius:12px 12px 0 0; }
  .bar-a { background:${BRAND.accent}; }
  .bar-b { background:${BRAND.secondary}; }
  .bar-label { margin-top:22px; font-size:30px; font-weight:700; color:${BRAND.muted}; text-align:center; }
  .cta-box {
    margin-top:56px; align-self:flex-start; background:rgba(234,88,12,0.10);
    padding:34px 46px; border-radius:28px; font-size:46px; font-weight:800; line-height:1.2;
  }
  .cta-word { color:${BRAND.accent}; }
  .cta-pre, .cta-text { color:${BRAND.text}; }
</style></head>`;

const slideDocs = (spec.slides || []).map((s, i) =>
  HEAD + `<body>${renderSlide(s, i, spec.slides.length)}</body></html>`
);

// Combined preview (all slides stacked) for quick visual review.
const previewBody = (spec.slides || [])
  .map((s, i) => renderSlide(s, i, spec.slides.length))
  .join("\n");
writeFileSync(join(outDir, "_preview.html"), HEAD + `<body>${previewBody}</body></html>`);

// --- render -----------------------------------------------------------------
async function loadPuppeteer() {
  try {
    return (await import("puppeteer")).default;
  } catch {
    // fall back to a project-level puppeteer install if the skill's isn't installed
    const fallback = resolve(
      SKILL_DIR,
      "../../../node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js"
    );
    return (await import(fallback)).default;
  }
}

const puppeteer = await loadPuppeteer();
const browser = await puppeteer.launch({ headless: true, args: ["--no-sandbox"] });
const page = await browser.newPage();
await page.setViewport({ width: fmt.w, height: fmt.h, deviceScaleFactor: scale });

// One slide per page load, screenshot the full viewport -> exact dimensions every time.
const files = [];
for (let i = 0; i < slideDocs.length; i++) {
  await page.setContent(slideDocs[i], { waitUntil: "networkidle0" });
  await page.evaluate(async () => {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
  });
  const file = join(outDir, `slide-${String(i + 1).padStart(2, "0")}.png`);
  await page.screenshot({ path: file, clip: { x: 0, y: 0, width: fmt.w, height: fmt.h } });
  files.push(file);
}
await browser.close();

console.log(`Rendered ${files.length} slide(s) -> ${outDir}`);
files.forEach((f) => console.log("  " + f));
console.log(`Preview HTML: ${join(outDir, "_preview.html")}`);
