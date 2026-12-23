import assert from 'node:assert/strict';
import { join } from 'node:path';
import { writeFileSync, readFileSync, mkdtempSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { checkExercise, writeExercise } from './exercise.mjs';
import { render } from './render.mjs';
import { answer, cases } from './history.mjs';
import { audit, openArchive, score } from './audit.mjs';
import { date, days, directory, read, rebuild } from './snapshots.mjs';
import { depots, receipt, root } from './verify.mjs';

const archive = await openArchive();
const expectedIDs = {
  5: ['E1','E2','P1','R1','R2'],
  10:['E1','E2','E3','P1','P2','R1','R2','R3'],
  31:['E1','E2','E3','P1','P2','P3','R1','R2','R3','R4']
};
for (const day of days) {
  const {pin, logs} = archive[day];
  assert.deepEqual(Object.values(logs).flat().map(r => r.id).sort(), expectedIDs[day]);
  assert.deepEqual(await rebuild(day), {pin, logs});
  console.log('Rebuilt and replayed', date(day), pin.sha256);
}

// A real receipt from a different image must fail even for the same depot.
for (const op of ['verify', 'cite']) {
  assert.throws(() => receipt(op, join(directory(31), 'Rivermark.receipt.json'),
    '--pack', join(directory(10), 'files.v5')),
    error => error.status > 0 && /pin|hash|pack|digest/i.test(error.stderr + error.stdout));
}

// Change the Jan 12 correction. Both earlier images must remain byte-identical.
// A different final pin proves the perturbation actually reached the builder.
const transform = text => text.replace('2026-01-12 | Bay D', '2026-01-12 | Bay X');
for (const day of days) {
  const pin = await rebuild(day, {pinOnly:true, transform});
  if (day === 31) assert.notEqual(pin.sha256, archive[day].pin.sha256);
  else assert.deepEqual(pin, archive[day].pin);
}

const full = archive[31].logs;
let snapshotHits = 0;
const regression = cases.map(([depot, service, cutoff, value, ids]) => {
  const rows = full[depot];
  const actual = answer(rows, date(service), date(cutoff));
  assert.deepEqual(actual, [value, ids]);
  assert.deepEqual(answer([...rows].reverse(), date(service), date(cutoff)), actual);
  if (answer(rows, date(31), date(31))[0] === value) snapshotHits++;
  return {depot, service:date(service), knownThrough:date(cutoff), answer:value, notices:ids};
});
assert.deepEqual(regression, read(join(directory(31), 'answers.json')));
assert.equal(snapshotHits, 3);

// Compare filtered full logs to physically separate images for every service day.
let comparisons = 0;
for (const cut of [5, 10]) {
  for (const depot of depots) {
    for (let day = 1; day <= 31; day++) {
      assert.deepEqual(answer(archive[cut].logs[depot], date(day), date(31)),
        answer(full[depot], date(day), date(cut)));
      comparisons++;
    }
  }
}

const report = audit(archive);
assert.deepEqual(report.map(r => [r.id, r.then.notices.join(','), r.later.notices.join(','), r.verdict]), [
  ['D41','R2','R4','False blame'], ['D42','R1','R3','False credit'],
  ['D43','E1,E2','E3','False blame'], ['D44','P2','P3','False credit'],
  ['D45','P2','P3','Unsupported'], ['D46','E3','E3','Supported'],
  ['D47','R2','R4','Unsupported'], ['D48','P1','P1','Supported']
]);
const predictions = read(join(root, 'predictions.json'));
assert(score(report, predictions).every(r => r.pass));
const laterReceipt = structuredClone(predictions);
laterReceipt[0].receipt = report[0].later.receipt;
assert.deepEqual(laterReceipt, read(join(root, 'wrong-day.json')));
assert.deepEqual(score(report, laterReceipt)[0],
  {id:'D41', action:true, receipt:false, sources:true, pass:false});
const missingTie = structuredClone(predictions);
missingTie[2].notices.pop();
assert.equal(score(report, missingTie)[2].pass, false);
assert.throws(() => score(report, predictions.slice(1)));
assert.throws(() => score(report, [...predictions, predictions[0]]));
console.log('16 regressions in two orders,', comparisons, 'snapshot comparisons, 8 ticket audits.');
console.log('Cross-image receipt, missing source, duplicate ticket and future-edit controls passed.');

assert.equal(render(archive), readFileSync(join(root,'Dispatch-Replay.html'),'utf8'));
const work = mkdtempSync(join(tmpdir(), 'blind-dispatch-'));
try {
  for (const day of [5,10]) {
    const folder = join(work, date(day));
    writeExercise(day, archive[day], folder);
    assert.throws(() => writeExercise(day, archive[day], folder), {code:'EEXIST'});
    await checkExercise(day, folder);
    const path = join(folder, 'task.json');
    const task = read(path);
    const changed = structuredClone(task);
    changed.evidence[0].notices[0].bay = 'Bay X';
    writeFileSync(path, JSON.stringify(changed));
    await assert.rejects(checkExercise(day, folder), /Task changed/);
    writeFileSync(path, JSON.stringify(task));
    await assert.rejects(checkExercise(day === 5 ? 10 : 5, folder), /Wrong image/);
    assert.equal(readdirSync(folder).length,7);
    assert.equal(task.through,date(day));
    assert.equal(task.tasks.length,4);
    for (const row of task.tasks) assert.deepEqual(Object.keys(row), ['id','depot','service']);
    const ids = task.evidence.flatMap(e => e.notices.map(n => n.id));
    assert.deepEqual(ids.sort(), expectedIDs[day]);
    assert.equal(read(join(folder,'pin.json')).sha256,archive[day].pin.sha256);
  }
  console.log('Viewer matches the mounted evidence. Both isolated exercises passed.');
} finally {
  rmSync(work,{recursive:true, force:true});
}
