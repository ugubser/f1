// Produce the scoring targets and the reference timing for older API releases.
// Coordinates, tyre changes and the grid always come from the private view.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';

const key = 9590;
const path = new URL('../art/monza/grand_prix.json', import.meta.url);
const load = (endpoint) => upstream(endpoint, {session_key: String(key)});
const [laps, classification] = await Promise.all([load('laps'), load('session_result')]);
const starts = new Set(laps.filter(l => l.lap_number === 1).map(l => Date.parse(l.date_start)));
assert.equal(starts.size, 1, 'Expected a common standing start');
const [start] = starts;
const targets = {};
for (const row of classification) {
  assert.equal(row.session_key, key);
  const n = row.driver_number;
  assert.ok(!targets[n] && !row.dns && !row.dsq);
  const elapsed = (lap) => {
    const l = laps.find(l => l.driver_number === n && l.lap_number === lap);
    assert.ok(l?.lap_duration > 0 && Date.parse(l.date_start) >= start);
    return Date.parse(l.date_start) - start + Math.round(l.lap_duration * 1000);
  };
  const count = row.number_of_laps;
  const end = elapsed(count);
  // Lapped drivers have a lap deficit, not an official elapsed duration.
  // Their last measured crossing is only used for visibility and placement
  // relative to a player completing that same number of laps.
  const score = row.duration == null ? null : Math.round(row.duration * 1000);
  assert.ok((count === 53) === (score !== null));
  assert.ok(row.dnf ? row.position == null : row.position > 0);
  targets[n] = {first: elapsed(1), third: elapsed(3), laps: count, end, score, place: row.position};
}

assert.equal(Object.keys(targets).length, 20);
assert.equal(targets[16].score, 4480727);
assert.equal(targets[81].score - targets[16].score, 2664);
assert.equal(targets[22].laps, 7);
const source = laps.find(row => row.driver_number === 16 && row.lap_number === 29);
const reference = {
  sessionKey: key, driverNumber: 16, lap: 29, start: Date.parse(source.date_start),
  durationMs: Math.round(source.lap_duration * 1000),
  sectorsMs: [1, 2, 3].map(n => Math.round(source['duration_sector_' + n] * 1000)),
};
assert.deepEqual(reference.sectorsMs, [27336, 28301, 27592]);
assert.equal(reference.durationMs, reference.sectorsMs.reduce((a, b) => a + b));
const result = JSON.stringify({session: key, start, targets, reference}, null, 2) + '\n';
if (process.argv.includes('--check')) assert.equal(await readFile(path, 'utf8'), result);
else await writeFile(path, result);
console.log('Verified 20 Monza entrants at 1, 3 and 53 laps.');
