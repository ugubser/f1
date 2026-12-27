// Reproducible, unprivileged build step. This emits timing targets and
// offline game specifications only. Motion always uses an authenticated view.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {HistoryService} from '../../services/history.mjs';
import {upstream} from '../../providers.mjs';
import {upperBound} from '../../domain/replay.mjs';

const session = 9523;
const art = new URL('../art/', import.meta.url);
const json = async path => JSON.parse(await readFile(new URL(path, art), 'utf8'));
const catalog = await json('cars/catalog.json');
const {path, pit} = await json('monaco.json');
const {service_bounds: [low, high]} = await json('monaco/pit.json');
assert.equal(path.length, 3277);
assert.equal(pit.length, 672);
const service = new HistoryService();
const race = service.acquire(session);
await race.task;
service.release(race);
assert.equal(race.status, 'ready', race.message);
const load = endpoint => upstream(endpoint, {session_key: String(session)});
const [result, stops] = await Promise.all([load('session_result'), load('pit')]);
assert.equal(result.length, 20);
assert.equal(race.drivers.length, result.length);
assert.equal(stops.filter(p => p.lap_number > 2).length, 7);

// Lap one has no measured duration. Lap two is the restart procedure.
// Anchor at the pole car's last stationary fix before launching. This is
// an estimate to the resolution of the recording, not an FIA lights time.
const skipped = 2;
const laps = 78;
const start = Date.parse('2024-05-26T13:47:04.470Z');
const pole = race.points.get(16);
const i = upperBound(pole, start) - 1;
assert.equal(pole[i][0], start);
assert.equal(race.start, Date.parse('2024-05-26T13:44:00.121Z'));
const moved = r => Math.hypot(r[1] - pole[i][1], r[2] - pole[i][2]);
assert.ok(pole.slice(i - 15, i).every(r => moved(r) === 0));
assert.ok(moved(pole[i + 1]) > 0 && moved(pole[i + 6]) > 50);
const targets = {};
const withdrawn = [];
const restart = [];
const ms = seconds => Math.round(seconds * 1000);
const lap = (n, k) => race.driverLaps.get(n).find(l => l.lap_number === k);
for (const row of result) {
  const {driver_number: n, number_of_laps: count, position: place} = row;
  assert.ok(row.session_key === session && !row.dns && !row.dsq);
  if (count === 0) {
    assert.ok(row.dnf && place == null);
    withdrawn.push(n);
    continue;
  }
  const slot = race.positions.get(n).findLast(p => Date.parse(p.date) <= start)?.position;
  assert.ok(slot >= 1 && slot <= 16 && !restart[slot - 1]);
  restart[slot - 1] = n;
  const elapsed = k => {
    const l = lap(n, k);
    assert.ok(l?.lap_duration && Date.parse(l.date_start) >= start);
    return Date.parse(l.date_start) - start + ms(l.lap_duration);
  };
  const end = elapsed(count);
  assert.ok(start + end <= race.end && count >= 76 && count <= laps);
  // Keep the official elapsed time (including the red flag) for the
  // original classification only. A local racer starts at the restart.
  const official = row.duration == null ? null : ms(row.duration);
  assert.equal(official !== null, count === laps);
  targets[n] = {first: elapsed(3), third: elapsed(5), laps: count - skipped, end, score: end, place, official};
}
assert.deepEqual(restart, [16, 81, 55, 4, 63, 1, 44, 22, 23, 10, 18, 3, 14, 2, 77, 24]);
assert.deepEqual(withdrawn.toSorted((a, b) => a - b), [11, 20, 27, 31]);
assert.equal(targets[16].official, 8595554);
assert.equal(targets[81].official - targets[16].official, 7152);
assert.equal(targets[16].end, 5962590);
const source = lap(16, 71);
const reference = {
  sessionKey: session, driverNumber: 16, lap: source.lap_number, start: Date.parse(source.date_start),
  durationMs: ms(source.lap_duration), sectorsMs: [1, 2, 3].map(n => ms(source['duration_sector_' + n])),
};
assert.deepEqual(reference.sectorsMs, [19719, 35501, 19942]);
assert.equal(reference.durationMs, reference.sectorsMs.reduce((a, b) => a + b));
assert.equal(reference.durationMs, 75162);
const sample = pole.slice(upperBound(pole, reference.start) - 1, upperBound(pole, reference.start + reference.durationMs) + 1);
assert.ok(sample.length > 200 && sample.every((r, j) => !j || r[0] - sample[j - 1][0] <= 1100));

// Interactive uses the original grid and original tyres. No scripted red
// flag. The simulator needs a strategy and a service bay even for cars
// which never visited one in the recording.
const garages = ['red bull racing', 'mercedes', 'ferrari', 'mclaren', 'aston martin',
  'alpine', 'williams', 'rb', 'kick sauber', 'haas f1 team'];
function bay(team) {
  // Midpoint of each pair of garage signs in blender/monaco/riviera.py.
  const garage = garages.indexOf(team.toLowerCase());
  assert.ok(garage >= 0);
  const z = 679 - 16 * garage;
  const index = pit.reduce((best, p, j) => Math.abs(p[2] - z) < Math.abs(pit[best][2] - z) ? j : best, 0);
  assert.ok(index > low + 9 && index < high - 8);
  return index;
}
const grid = race.drivers.map(driver => {
  const {driver_number: number, name_acronym: code, team_name: team, team_colour: color} = driver;
  const spec = catalog['2024/' + team];
  assert.ok(spec.numbers.includes(number));
  const slot = race.positions.get(number)[0].position;
  const compound = race.stints.get(number).find(t => t.stint_number === 1)?.compound;
  assert.ok(['HARD', 'MEDIUM'].includes(compound));
  const samples = race.driverLaps.get(number)
    .filter(l => l.lap_number > 3 && l.lap_duration && !l.is_pit_out_lap &&
      !stops.some(p => p.driver_number === number && Math.abs(p.lap_number - l.lap_number) <= 1))
    .map(l => ms(l.lap_duration)).sort((a, b) => a - b);
  assert.equal(samples.length === 0, withdrawn.includes(number));
  const mid = Math.floor(samples.length / 2);
  const median = samples.length ? Math.round((samples[mid] + samples[(samples.length - 1) >> 1]) / 2) : null;
  // Baked slots start 32 m before the line, 8 m apart. Centre the chassis
  // 3 m behind the stripe. These are local game stations, not recorded XY.
  const box = {station: path.length - 35 - (slot - 1) * 8, offset: slot % 2 ? 3.05 : -3.05};
  const hard = compound === 'HARD';
  const strategy = [{lap: (hard ? 44 : 27) + (7 * slot) % 8, compound: hard ? 'MEDIUM' : 'HARD',
    stationary: 2400 + (number * 59) % 550, bay: bay(team)}];
  return {slot, number, code, color, chassis: spec.chassis, box, median, compound, strategy};
}).sort((a, b) => a.slot - b.slot);
assert.deepEqual(grid.map(r => r.number), [16,81,55,4,63,1,44,22,23,10,31,3,18,14,2,11,77,24,27,20]);
assert.equal(new Set(grid.map(r => r.strategy[0].bay)).size, 10);
for (const row of grid) {
  if (!row.median) {
    // Explicit game-only pace for the four non-returning cars. Both Haas
    // cars retired together, so use the median of the last pair of starters
    // with measured race laps when there is no team-mate sample.
    const mate = grid.find(other => other.chassis === row.chassis && !withdrawn.includes(other.number));
    row.median = mate?.median ?? Math.round((grid[16].median + grid[17].median) / 2);
    row.estimatedPace = true;
  }
  assert.ok(row.median > 77000 && row.median < 82000);
}

async function emit(name, data) {
  const url = new URL('monaco/' + name + '.json', art);
  const text = JSON.stringify(data, null, 2) + '\n';
  if (process.argv.includes('--check')) assert.equal(await readFile(url, 'utf8'), text);
  else await writeFile(url, text);
}
await emit('grand_prix', {session, playbackStart: race.start, start, skipped, restart, withdrawn, targets, reference});
await emit('opponents', {session, grid});
console.log('Monaco 2024 verified. Restart with 16 cars, 76 laps, reference lap 71. Interactive grid with 20 cars.');
