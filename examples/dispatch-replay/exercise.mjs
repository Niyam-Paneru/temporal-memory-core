import assert from 'node:assert/strict';
import { copyFileSync, mkdirSync, rmSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { tickets } from './audit.mjs';
import { date, directory, mount, read, save } from './snapshots.mjs';
import { depots, verify } from './verify.mjs';

// Select a single saved mount. The receiving host needs only this folder.
function assignment(day, snapshot) {
  assert([5, 10].includes(day), 'Choose January 5 or 10');
  const tasks = tickets.filter(t => t.logged === day).map(({id, depot, service}) => ({
    id, depot, service:date(service)
  }));
  const evidence = depots.map(depot => ({
    depot, receipt:snapshot.checks[depot].check.receiptId, notices:snapshot.logs[depot]
  }));
  return {
    through:date(day),
    rule:'Keep notices effective by the service date. Take the latest effective date, then the latest recorded date. Cite every tied notice. Return Hold for disagreement, withdrawal (-) or missing evidence.',
    output:'Return one JSON array. Each object needs id, action (Bay plus its letter, or Hold), notices (array of notice IDs) and receipt (supplied search ID for the depot).',
    tasks, evidence
  };
}

export function writeExercise(day, snapshot, folder) {
  const task = assignment(day, snapshot);
  const source = directory(day);
  // Exclusive creation protects an existing export or unrelated directory.
  mkdirSync(folder);
  try {
    save(join(folder, 'task.json'), task);
    const files = ['files.v5','pin.json','policy.json', ...depots.map(d => d+'.receipt.json')];
    for (const name of files) copyFileSync(join(source, name), join(folder, name));
  } catch (error) {
    rmSync(folder, {recursive:true, force:true});
    throw error;
  }
}

// A valid search receipt alone cannot catch a changed question or excerpt.
export async function checkExercise(day, folder) {
  const source = directory(day);
  const expected = read(join(source, 'checks.json'));
  assert.deepEqual(read(join(folder, 'pin.json')), read(join(source, 'pin.json')), 'Wrong image');
  assert.deepEqual(read(join(folder, 'policy.json')), read(join(source, 'policy.json')), 'Policy changed');
  const checks = verify(folder);
  assert.deepEqual(checks, expected, 'Receipt changed');
  const snapshot = {...await mount(day, folder), checks};
  assert.deepEqual(read(join(folder, 'task.json')), assignment(day, snapshot), 'Task changed');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [, , mode, target, existing] = process.argv;
  const check = mode === 'check';
  const day = Number(check ? target : mode);
  const folder = check ? existing : target;
  assert([5, 10].includes(day) && folder, 'Usage: node exercise.mjs [check] 5 folder');
  if (check) {
    await checkExercise(day, resolve(folder));
    console.log('Verified', date(day), 'exercise in', folder);
  } else {
    const checks = verify(directory(day));
    assert.deepEqual(checks, read(join(directory(day), 'checks.json')));
    writeExercise(day, {...await mount(day), checks}, folder);
    console.log('Wrote', date(day), 'exercise to', folder);
  }
}
