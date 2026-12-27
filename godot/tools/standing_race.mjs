// Build a standing-start challenge and an independent, offline grid.
// Motion is always streamed from the authenticated replay API at run time.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {HistoryService} from '../../services/history.mjs';
import {pitWindow, upperBound} from '../../domain/replay.mjs';
import {upstream} from '../../providers.mjs';

export async function challenge(key, distance, lap) {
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
    assert.ok((count === distance) === (score !== null));
    // A retired car can still have a classified position.
    assert.ok(row.position > 0 || (row.dnf && row.position == null));
    targets[n] = {first: elapsed(1), third: elapsed(3), laps: count, end, score, place: row.position};
  }

  assert.equal(Object.keys(targets).length, 20);
  const source = laps.find(row => row.driver_number === 16 && row.lap_number === lap);
  const reference = {
    sessionKey: key, driverNumber: 16, lap, start: Date.parse(source.date_start),
    durationMs: Math.round(source.lap_duration * 1000),
    sectorsMs: [1, 2, 3].map(n => Math.round(source['duration_sector_' + n] * 1000)),
  };
  assert.equal(reference.durationMs, reference.sectorsMs.reduce((a, b) => a + b));
  return {session: key, start, targets, reference};
}

export async function field({session, start, targets, reference}, minMs, maxMs, bays) {
  const catalog = JSON.parse(await readFile(new URL('../art/cars/catalog.json', import.meta.url)));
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
      const location = bays ? {bay: bays.get(team)} : {box: [bx, by]};
      if (bays) assert.ok(Number.isInteger(location.bay), 'Missing bay for ' + team);
      return {lap, compound: tyres[i + 1].compound, lane, stationary, ...location};
    });
    assert.ok(tyres.every(t => ['SOFT', 'MEDIUM', 'HARD'].includes(t.compound)));
    const samples = race.driverLaps.get(number)
      .filter(row => row.lap_number > 1 && !row.is_pit_out_lap && row.lap_duration > 0
        && !visits.some(p => p.lap_number === row.lap_number || p.lap_number + 1 === row.lap_number))
      .map(row => Math.round(row.lap_duration * 1000))
      .sort((a, b) => a - b);
    assert.ok(samples.length >= 5);
    const median = Math.round((samples[(samples.length - 1) >> 1] + samples[samples.length >> 1]) / 2);
    assert.ok(median > minMs && median < maxMs);
    return {slot, number, code, color, chassis: entry.chassis, box, median, compound: tyres[0].compound, strategy};
  }).sort((a, b) => a.slot - b.slot);

  assert.deepEqual(grid.map(row => row.slot), Array.from({length: 20}, (_, i) => i + 1));

  const samples = race.points.get(reference.driverNumber);
  const until = reference.start + reference.durationMs;
  const first = upperBound(samples, reference.start) - 1;
  const last = upperBound(samples, until);
  assert.ok(first >= 0 && last < samples.length && last - first > 200);
  for (let i = first + 1; i <= last; i++) {
    assert.ok(samples[i][0] - samples[i - 1][0] <= 1100, 'Gap in reference lap');
  }
  assert.equal(grid.flatMap(r => r.strategy).length, stops.length);
  return {session, grid};
}

export async function emit(destination, data) {
  const result = JSON.stringify(data, null, 2) + '\n';
  if (process.argv.includes('--check')) assert.equal(await readFile(destination, 'utf8'), result);
  else await writeFile(destination, result);
}
