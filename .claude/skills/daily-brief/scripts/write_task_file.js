#!/usr/bin/env node
// Write a formatted task file to docs/tasks/YYYY-WXX/
// Usage: node write_task_file.js --title "Task Name" [--who Assistant|User] [--status todo|brainstorm|in-progress|done] [--type "Quick task"] [--time "15 min"] [--linked "Lead Name"] [--purpose "Why"] [--context "What"] [--steps "1. Do X\n2. Do Y"]

const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);

function getArg(name) {
  const idx = args.indexOf(`--${name}`);
  return idx !== -1 && idx + 1 < args.length ? args[idx + 1] : '';
}

const title = getArg('title');
if (!title) {
  process.stderr.write('Error: --title is required\n');
  process.exit(1);
}

const who = getArg('who') || 'User';
const status = getArg('status') || 'todo';
const type = getArg('type') || 'Quick task';
const time = getArg('time') || '';
const linked = getArg('linked') || '';
const purpose = getArg('purpose') || '';
const context = getArg('context') || '';
const steps = getArg('steps') || '';

// ISO week calculation
function getISOWeek(date) {
  const d = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
  d.setUTCDate(d.getUTCDate() + 4 - (d.getUTCDay() || 7));
  const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
  const weekNo = Math.ceil(((d - yearStart) / 86400000 + 1) / 7);
  return { year: d.getUTCFullYear(), week: weekNo };
}

const { year, week } = getISOWeek(new Date());
const weekFolder = `${year}-W${String(week).padStart(2, '0')}`;

// Determine filename prefix
let prefix = 'todo';
if (status === 'brainstorm') prefix = 'brainstorm';
else if (status === 'done') prefix = 'done';
else if (status === 'in-progress') prefix = 'in-progress';
else if (who.toLowerCase() === 'assistant' && status === 'todo') prefix = 'assistant-todo';

// Slugify title for filename
const slug = title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
const filename = `${prefix}-${slug}.md`;

// Resolve paths relative to project root (4 levels up from this script's location)
const projectRoot = path.resolve(__dirname, '..', '..', '..', '..');
const tasksDir = path.join(projectRoot, 'docs', 'tasks', weekFolder);
fs.mkdirSync(tasksDir, { recursive: true });

const content = `# ${title}

**Who:** ${who}
**Status:** ${status}
**Type:** ${type}
**Time estimate:** ${time}
**Linked to:** ${linked}

## Purpose
${purpose}

## Context
${context}

## Steps
${steps.replace(/\\n/g, '\n')}
`;

const filepath = path.join(tasksDir, filename);
fs.writeFileSync(filepath, content);
process.stdout.write(JSON.stringify({ created: filepath }) + '\n');
