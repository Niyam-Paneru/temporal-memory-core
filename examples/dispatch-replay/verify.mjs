import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = fileURLToPath(new URL('.', import.meta.url));
export const depots = ['Rivermark', 'Pinequay', 'Eastmere'];

export function receipt(...args) {
  const cli = join(root, 'node_modules/@knolo/cli/bin/knolo.mjs');
  const stdout = execFileSync(process.execPath, [cli, 'receipt', ...args], {
    encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']
  });
  return JSON.parse(stdout);
}

export function verify(folder) {
  const read = name => JSON.parse(readFileSync(join(folder, name), 'utf8'));
  const pin = read('pin.json');
  const pack = join(folder, 'files.v5');
  const checks = {};
  for (const depot of depots) {
    const name = depot + '.receipt.json';
    const bundle = join(folder, name);
    const query = read(name).receipt;
    assert.equal(query.query, depot);
    assert.equal(query.hitCount, 1);
    const check = receipt('verify', bundle, '--pack', pack);
    assert.equal(check.ok, true);
    assert.equal(check.decision, 'allow');
    assert.equal(check.integrity, 'record-and-replay');
    assert.equal(check.receiptId, query.receiptId);
    assert.equal(check.byteSha256, pin.sha256);
    assert.equal(check.stateRoot, pin.stateRoot);
    const cite = receipt('cite', bundle, '--pack', pack);
    assert.equal(cite.pack.byteSha256, pin.sha256);
    assert.equal(cite.pack.stateRoot, pin.stateRoot);
    checks[depot] = {check, cite};
  }
  return checks;
}
