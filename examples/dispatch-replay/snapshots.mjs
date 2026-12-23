import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync, copyFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { buildBox } from '@knolo/box';
import { search } from './search.mjs';
import { depots, receipt, root, verify } from './verify.mjs';
import { notices } from './history.mjs';

export const days = [5, 10, 31];
export const date = day => '2026-01-' + String(day).padStart(2, '0');
export const directory = day => join(root, 'evidence', day === 31 ? '' : date(day));
export const read = path => JSON.parse(readFileSync(path, 'utf8'));
export const save = (path, data) => writeFileSync(path, JSON.stringify(data, null, 2) + '\n', {flag:'wx'});

const sourceText = name => readFileSync(join(root, 'records', name), 'utf8');

export function project(text, day) {
  return text.split('\n').filter(line => {
    if (!line.includes(' | ')) return true;
    const fields = line.split(' | ');
    assert.equal(fields.length, 5);
    assert.match(fields[3], /^2026-01-(0[1-9]|[12]\d|3[01])$/);
    return fields[3] <= date(day);
  }).join('\n');
}

// Give each mount a new input directory, root, audit log and MCP process.
// The reader only receives rows in this mount's actual search excerpts.
export async function rebuild(day, {pinOnly = false, transform = text => text} = {}) {
  const work = mkdtempSync(join(tmpdir(), 'dispatch-'));
  const source = join(work, 'records');
  const output = join(work, 'box');
  const folder = join(work, 'proof');
  try {
    mkdirSync(source);
    mkdirSync(folder);
    for (const depot of depots) {
      const filename = depot.toLowerCase() + '.md';
      const text = project(transform(sourceText(filename)), day);
      writeFileSync(join(source, filename), text);
    }
    writeFileSync(join(source, 'schema.md'), sourceText('schema.md'));
    const pins = await buildBox({
      output, grokHome:work, agentId:'reader', agents:['reader'], autoRebuild:false,
      scopes:{files:{roots:[source]}, skills:{roots:[]}, memory:{roots:[]}, transcripts:{roots:[]}}
    }, new Date(date(day) + 'T00:00:00Z'));
    assert.deepEqual(Object.keys(pins.scopes), ['files']);
    const {sha256, stateRoot} = pins.scopes.files;
    const pin = {sha256, stateRoot};
    if (pinOnly) return pin;
    save(join(folder, 'pin.json'), pin);
    for (const file of ['files.v5','policy.json']) {
      copyFileSync(join(output, file), join(folder, file));
    }
    const config = join(output, 'knolo-mcp.json');
    const results = await search(config, depots);
    const logs = {};
    for (const [index, depot] of depots.entries()) {
      const result = results[index];
      assert.equal(result.hits.length, 1);
      const [hit] = result.hits;
      assert.equal(hit.stateRoot, stateRoot);
      logs[depot] = notices(result, depot);
      assert(logs[depot].every(r => r.recorded <= date(day)));
      receipt('export', hit.receiptId, '--config', config, '--redact',
        '--out', join(folder, depot + '.receipt.json'));
    }
    save(join(folder, 'checks.json'), verify(folder));
    return {pin, logs};
  } finally {
    rmSync(work, {recursive:true, force:true});
  }
}

// Re-open the delivered bytes without loading the notice source files.
export async function mount(day, folder = directory(day)) {
  const pin = read(join(folder, 'pin.json'));
  const work = mkdtempSync(join(tmpdir(), 'dispatch-replay-'));
  try {
    const config = join(work, 'config.json');
    save(config, {agentId:'reader', grokHome:work, auditDir:join(work,'audit'), mounts:[{
      id:'files', path:join(folder, 'files.v5'), ...pin, agents:['reader'],
      principal:'box:reader', policyPath:join(folder, 'policy.json')
    }]});
    const results = await search(config, depots);
    const logs = {};
    for (const [index, depot] of depots.entries()) {
      const result = results[index];
      assert.equal(result.hits.length, 1);
      const [hit] = result.hits;
      assert.equal(hit.stateRoot, pin.stateRoot);
      const bundle = read(join(folder, depot + '.receipt.json'));
      assert.equal(hit.objectId, bundle.receipt.queryResult.hits[0].objectId);
      logs[depot] = notices(result, depot);
      assert(logs[depot].every(row => row.recorded <= date(day)));
    }
    return {pin, logs};
  } finally {
    rmSync(work, {recursive:true, force:true});
  }
}
