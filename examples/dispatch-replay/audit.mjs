import assert from 'node:assert/strict';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { answer } from './history.mjs';
import { date, days, directory, mount, read } from './snapshots.mjs';
import { root, verify } from './verify.mjs';

export const tickets = read(join(root, 'dispatches.json'));

export async function openArchive() {
  const archive = {};
  for (const day of days) {
    const folder = directory(day);
    const checks = verify(folder);
    assert.deepEqual(checks, read(join(folder, 'checks.json')));
    archive[day] = {...await mount(day), checks};
  }
  return archive;
}

export function decision(snapshot, ticket) {
  const rows = snapshot.logs[ticket.depot];
  // No cutoff filter here. If the historical mount leaks a future notice
  // the decision can change and the replay test must catch it.
  const [value, ids] = answer(rows, date(ticket.service), date(31));
  const action = value.startsWith('Bay ') ? value : 'Hold';
  const {check, cite} = snapshot.checks[ticket.depot];
  return {
    action, value, notices:ids ? ids.split(',') : [],
    supported: action === ticket.sent, receipt:check.receiptId,
    pin:snapshot.pin.sha256, bundle:cite.bundleSha256
  };
}

export function audit(archive, jobs = tickets) {
  return jobs.map(job => {
    const then = decision(archive[job.logged], job);
    const later = decision(archive[31], job);
    let verdict = then.supported ? 'Supported' : 'Unsupported';
    if (then.supported !== later.supported) {
      verdict = then.supported ? 'False blame' : 'False credit';
    }
    return {...job, then, later, verdict};
  });
}

// Score a host's proposed actions separately from evidence attribution.
// One genuine receipt for the wrong snapshot is still the wrong evidence.
export function score(report, predictions) {
  assert(Array.isArray(predictions), 'Expected a JSON array');
  const byId = new Map(predictions.map(p => [p.id, p]));
  assert.equal(byId.size, predictions.length, 'Duplicate ticket');
  assert.equal(predictions.length, report.length, 'Include each ticket once');
  return report.map(({id, then}) => {
    const p = byId.get(id);
    assert(p && typeof p.action === 'string' && typeof p.receipt === 'string' &&
      Array.isArray(p.notices) && p.notices.every(n => typeof n === 'string'), 'Invalid row for ' + id);
    const action = p.action === then.action;
    const receipt = p.receipt === then.receipt;
    const sources = p.notices.length === then.notices.length &&
      then.notices.every(n => p.notices.includes(n));
    return {id, action, receipt, sources, pass:action && receipt && sources};
  });
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const report = audit(await openArchive());
  const input = process.argv[2];
  if (input) {
    const result = score(report, read(input));
    console.table(result);
    if (result.some(r => !r.pass)) process.exitCode = 1;
  } else {
    console.table(report.map(r => ({
      ticket:r.id, depot:r.depot, logged:r.logged, service:r.service,
      sent:r.sent, then:r.then.value, later:r.later.value, verdict:r.verdict
    })));
  }
}
