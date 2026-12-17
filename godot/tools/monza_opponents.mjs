// Build a small, deterministic starting spec for the offline game. Only the
// authenticated historical mode replays time series. A changed or incomplete
// event must fail the build instead of silently producing a different grid.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {HistoryService} from '../../services/history.mjs';
import {pitWindow, upperBound} from '../../domain/replay.mjs';
import {upstream} from '../../providers.mjs';

const monza = new URL('../art/monza/', import.meta.url);
const destination = new URL('opponents.json', monza);
const catalog = JSON.parse(await readFile(new URL('../art/cars/catalog.json', import.meta.url)));
const {session, start, targets} = JSON.parse(await readFile(new URL('grand_prix.json', monza)));
assert.equal(session, 9590);
const service = new HistoryService();
const race = service.acquire(session);
await race.task;
service.release(race);
assert.equal(race.status, 'ready', race.message);
assert.equal(start, race.start);
assert.equal(race.geometry.gridBoxes.length, 20);
const stops = await upstream('pit', {session_key: String(session)});

const grid = race.drivers.map(driver => {
  const {driver_number: number, name_acronym: code, team_name: team, team_colour: color} = driver;
  const entry = catalog['2024/' + team];
  assert.ok(targets[number] && entry.numbers.includes(number), 'Missing car ' + number);
  const slot = race.positions.get(number).findLast(p => Date.parse(p.date) <= start)?.position;
  const rows = race.points.get(number);
  const plan = race.linePlan.get(number);
  const offset = plan.find(p => p.grid && p.launch === start)?.grid;
  const [, x, y] = rows[upperBound(rows, start) - 1];
  const box = {x, y, offset};
  assert.ok(race.geometry.gridBoxes.some(b => b.x === x && b.y === y && b.offset === offset));
  const tyres = race.stints.get(number).sort((a, b) => a.stint_number - b.stint_number);
  const visits = stops.filter(p => p.driver_number === number).sort((a, b) => a.lap_number - b.lap_number);
  assert.equal(tyres.length, visits.length + 1);
  const strategy = visits.map((visit, i) => {
    const lap = visit.lap_number;
    assert.equal(lap, tyres[i].lap_end);
    const {entry, exit, lane} = pitWindow(visit);
    const standstill = plan.find(p => p.full >= entry && p.release <= exit && Math.abs(p.offset) === 2.65);
    // These are estimates from stationary fixes, never official service times.
    assert.ok(standstill, `No service location for #${number} on lap ${lap}`);
    const [, bx, by] = rows[upperBound(rows, standstill.full) - 1];
    const stationary = standstill.release - standstill.full;
    assert.ok(Number.isFinite(bx) && Number.isFinite(by) && stationary > 0 && stationary < lane);
    return {lap, compound: tyres[i + 1].compound, lane, stationary, box: [bx, by]};
  });
  assert.ok(tyres.every(t => ['SOFT', 'MEDIUM', 'HARD'].includes(t.compound)));
  const samples = race.driverLaps.get(number)
    .filter(row => row.lap_number > 1 && !row.is_pit_out_lap && row.lap_duration > 0
      && !visits.some(p => p.lap_number === row.lap_number || p.lap_number + 1 === row.lap_number))
    .map(row => Math.round(row.lap_duration * 1000))
    .sort((a, b) => a - b);
  assert.ok(samples.length >= 5);
  const median = Math.round((samples[(samples.length - 1) >> 1] + samples[samples.length >> 1]) / 2);
  assert.ok(median > 79000 && median < 95000);
  return {slot, number, code, color, chassis: entry.chassis, box, median, compound: tyres[0].compound, strategy};
}).sort((a, b) => a.slot - b.slot);

assert.deepEqual(grid.map(row => row.slot), Array.from({length: 20}, (_, i) => i + 1));
assert.equal(grid[3].number, 16);
assert.equal(grid[0].number, 4);
assert.equal(stops.length, 30);
const result = JSON.stringify({session, grid}, null, 2) + '\n';
if (process.argv.includes('--check')) assert.equal(await readFile(destination, 'utf8'), result);
else await writeFile(destination, result);
const timed = grid.flatMap(r => r.strategy).filter(s => s.stationary).length;
console.log(`Verified Monza 2024 grid, 20 pace estimates, 30 pit visits and ${timed} stationary estimates.`);
