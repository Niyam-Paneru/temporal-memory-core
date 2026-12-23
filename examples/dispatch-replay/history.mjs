// Notice order within a file has no meaning.
export function notices(result, depot) {
  const rows = [];
  for (const hit of result.hits) {
    for (const line of hit.excerpt.split('\n')) {
      if (!line.includes(' | ')) continue;
      const [id, site, effective, recorded, bay] = line.split(' | ');
      if (site === depot) rows.push({id, effective, recorded, bay});
    }
  }
  return rows;
}

export function answer(rows, day, cutoff) {
  const eligible = rows.filter(r => r.effective <= day && r.recorded <= cutoff);
  eligible.sort((a, b) => b.effective.localeCompare(a.effective) ||
    b.recorded.localeCompare(a.recorded));
  if (!eligible.length) return ['unknown', ''];
  const first = eligible[0];
  const latest = eligible.filter(r => r.effective === first.effective && r.recorded === first.recorded);
  const sources = latest.map(r => r.id).sort().join(',');
  if (latest.some(r => r.bay !== first.bay)) return ['conflict', sources];
  return [first.bay === '-' ? 'withdrawn' : first.bay, sources];
}

// Both dates below are day numbers in January 2026.
// depot, service day, recorded-through day, expected result, supporting notices
export const cases = [
  ['Rivermark', 3, 3, 'Bay A', 'R1'],
  ['Rivermark', 5, 5, 'Bay A', 'R1'],
  ['Rivermark', 5, 6, 'Bay C', 'R3'],
  ['Rivermark', 5, 15, 'Bay C', 'R3'],
  ['Rivermark', 10, 4, 'Bay B', 'R2'],
  ['Rivermark', 10, 10, 'Bay B', 'R2'],
  ['Rivermark', 10, 12, 'Bay D', 'R4'],
  ['Pinequay', 2, 2, 'unknown', ''],
  ['Pinequay', 2, 3, 'Bay A', 'P1'],
  ['Pinequay', 7, 7, 'withdrawn', 'P2'],
  ['Pinequay', 9, 10, 'withdrawn', 'P2'],
  ['Pinequay', 9, 11, 'Bay D', 'P3'],
  ['Pinequay', 8, 11, 'withdrawn', 'P2'],
  ['Eastmere', 1, 10, 'unknown', ''],
  ['Eastmere', 3, 5, 'conflict', 'E1,E2'],
  ['Eastmere', 3, 8, 'Bay M', 'E3'],
];
