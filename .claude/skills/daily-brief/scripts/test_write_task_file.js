const { describe, it, beforeEach, afterEach } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const SCRIPT = path.join(__dirname, 'write_task_file.js');
const TASKS_DIR = path.join(__dirname, '..', '..', '..', '..', 'docs', 'tasks');

// Helper: get ISO week folder name for a date
function getWeekFolder(date) {
  const d = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
  d.setUTCDate(d.getUTCDate() + 4 - (d.getUTCDay() || 7));
  const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
  const weekNo = Math.ceil(((d - yearStart) / 86400000 + 1) / 7);
  return `${d.getUTCFullYear()}-W${String(weekNo).padStart(2, '0')}`;
}

const WEEK_FOLDER = getWeekFolder(new Date());
const WEEK_DIR = path.join(TASKS_DIR, WEEK_FOLDER);

function run(args) {
  return execFileSync('node', [SCRIPT, ...args], { encoding: 'utf-8' });
}

function cleanup() {
  if (fs.existsSync(WEEK_DIR)) {
    const files = fs.readdirSync(WEEK_DIR);
    for (const f of files) {
      if (f !== '.gitkeep') fs.unlinkSync(path.join(WEEK_DIR, f));
    }
    // Only remove if empty (besides .gitkeep)
    const remaining = fs.readdirSync(WEEK_DIR);
    if (remaining.length === 0) fs.rmdirSync(WEEK_DIR);
  }
}

describe('write_task_file.js', () => {
  afterEach(cleanup);

  it('exits with error when --title is missing', () => {
    assert.throws(() => run([]), { status: 1 });
  });

  it('creates a todo file with correct prefix and content', () => {
    const output = run([
      '--title', 'Review Acme Proposal',
      '--who', 'User',
      '--status', 'todo',
      '--type', 'Quick task',
      '--time', '15 min',
      '--linked', 'Acme Concrete',
      '--purpose', 'Evaluate pricing and scope',
    ]);

    const result = JSON.parse(output);
    assert.ok(result.created);
    assert.ok(result.created.includes('todo-review-acme-proposal.md'));

    const content = fs.readFileSync(result.created, 'utf-8');
    assert.ok(content.includes('# Review Acme Proposal'));
    assert.ok(content.includes('**Who:** User'));
    assert.ok(content.includes('**Status:** todo'));
    assert.ok(content.includes('**Time estimate:** 15 min'));
  });

  it('creates assistant-todo prefix when who is assistant', () => {
    const output = run([
      '--title', 'Enrich Lead Batch',
      '--who', 'Assistant',
      '--status', 'todo',
    ]);

    const result = JSON.parse(output);
    assert.ok(result.created.includes('assistant-todo-enrich-lead-batch.md'));
  });

  it('creates brainstorm prefix for brainstorm status', () => {
    const output = run([
      '--title', 'Podcast Outreach Strategy',
      '--status', 'brainstorm',
    ]);

    const result = JSON.parse(output);
    assert.ok(result.created.includes('brainstorm-podcast-outreach-strategy.md'));
  });

  it('writes to the correct ISO week folder', () => {
    const output = run(['--title', 'Week Folder Test']);
    const result = JSON.parse(output);
    assert.ok(result.created.includes(WEEK_FOLDER));
  });
});
