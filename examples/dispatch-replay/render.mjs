import { readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { audit, openArchive } from './audit.mjs';
import { root } from './verify.mjs';

export function render(archive) {
  const report = audit(archive);
  const data = JSON.stringify({archive, report}).replaceAll('<', '\\u003c');
  return readFileSync(join(root, 'viewer.template'), 'utf8').replace('/*DATA*/', () => data);
}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  writeFileSync(join(root, 'Dispatch-Replay.html'), render(await openArchive()));
}
