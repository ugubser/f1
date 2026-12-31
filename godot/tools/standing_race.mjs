// Build a standing-start challenge and an independent, offline grid.
// Motion is always streamed from the authenticated replay API at run time.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {HistoryService} from '../../services/history.mjs';
import {pitWindow, upperBound} from '../../domain/replay.mjs';
import {upstream} from '../../providers.mjs';

export async function challenge(key, distance, lap, pitStarts = {}) {
  const load = (endpoint) => upstream(endpoint, {session_key: String(key)});
  const [laps, classification] = await Promise.all([load('laps'), load('session_result')]);
  const grid = laps.filter(l => l.lap_number === 1 && !pitStarts[l.driver_number]);
  const starts = new Set(grid.map(l => Date.parse(l.date_start)));
  assert.equal(starts.size, 1, 'Expected a common standing start');
  const [start] = starts;
  assert.ok(Number.isFinite(start) && grid.length + Object.keys(pitStarts).length === 20);
  const targets = {};
  for (const row of classification) {
    assert.equal(row.session_key, key);
    const n = row.driver_number;
    assert.ok(!targets[n] && !row.dns && !row.dsq);
    const elapsed = (lap) => {
      const l = laps.find(l => l.driver_number === n && l.lap_number === lap);
      if (lap === 1 && pitStarts[n]) {
        // No opening duration for the pit starter. The recorded start of
        // lap two still measures his first crossing on the common clock.
        assert.ok(l && l.date_start == null && l.lap_duration == null);
        const crossing = Date.parse(laps.find(r => r.driver_number === n && r.lap_number === 2)?.date_start);
        assert.ok(crossing > start + pitStarts[n].releaseMs);
        return crossing - start;
      }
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
    if (pitStarts[n]) targets[n].pitStart = pitStarts[n];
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

export async function recording(session) {
  const service = new HistoryService();
  const race = service.acquire(session);
  try {
    await race.task;
    assert.equal(race.status, 'ready', race.message);
  } finally {
    service.release(race);
  }
  const stops = await upstream('pit', {session_key: String(session)});
  return {race, stops};
}

export function completeLap(samples, reference) {
  const first = upperBound(samples, reference.start) - 1;
  const last = upperBound(samples, reference.start + reference.durationMs);
  if (first < 0 || last >= samples.length || last - first <= 200) return false;
  for (let i = first + 1; i <= last; i++) {
    if (samples[i][0] - samples[i - 1][0] > 1100) return false;
  }
  return true;
}

// Project each stationary fix onto the service lane in the survey's own
// coordinate frame. Team-mates must agree on a door group.
export function assignBays(grid, {fit: [a, b], offset: [east, south], pit}, [start, end], draft = null) {
  const teams = new Map(), bays = new Map();
  for (const car of grid) {
    for (const visit of car.strategy) {
      const [x, y] = visit.box;
      const distances = pit.map(([px, , pz]) => Math.hypot(.1*x-east-(a*px-b*pz), -.1*y-south-(b*px+a*pz)));
      const closest = Math.min(...distances);
      const index = distances.indexOf(closest);
      assert.ok(closest < 1 && start <= index && index <= end, 'Check the recorded bay for ' + car.chassis);
      if (!teams.has(car.chassis)) teams.set(car.chassis, []);
      teams.get(car.chassis).push(index);
    }
  }
  for (const [team, indices] of teams) {
    // The reviewed Miami bake pins the first observed stop. In a new
    // survey suggest the central stop with the range visible for review.
    const first = indices[0];
    indices.sort((a, b) => a - b);
    const bay = draft ? indices[indices.length >> 1] : first;
    if (draft) draft.push({team, first: indices[0], last: indices.at(-1), bay});
    assert.ok(indices.every(i => Math.abs(i - bay) <= (draft ? 5 : 2)), 'Review differing service locations for ' + team);
    bays.set(team, bay);
  }
  assert.equal(new Set(bays.values()).size, bays.size, 'Two teams share one bay');
  for (const car of grid) {
    for (const visit of car.strategy) {
      visit.bay = bays.get(car.chassis);
      delete visit.box;
    }
  }
  return bays;
}

export async function field({session, start, targets, reference}, minMs, maxMs, bays, transits = [], source) {
  const catalog = JSON.parse(await readFile(new URL('../art/cars/catalog.json', import.meta.url)));
  const {race, stops} = source ?? await recording(session);
  assert.equal(start, race.start);
  assert.equal(session, race.id);

  const grid = race.drivers.map(driver => {
    const {driver_number: number, name_acronym: code, team_name: team, team_colour: color} = driver;
    const entry = catalog['2024/' + team];
    assert.ok(targets[number] && entry.numbers.includes(number), 'Missing car ' + number);
    const slot = race.positions.get(number).findLast(p => Date.parse(p.date) <= start)?.position;
    const rows = race.points.get(number);
    const plan = race.linePlan.get(number);
    let box;
    const launch = targets[number].pitStart;
    if (launch) {
      const {pitIndex, firstFixMs, releaseMs} = launch;
      const i = upperBound(rows, start + firstFixMs) - 1;
      assert.equal(rows[i][0], start + firstFixMs);
      const j = upperBound(rows, start + releaseMs) - 1;
      assert.ok(i < j && rows[j][0] === start + releaseMs);
      if (firstFixMs > 0) {
        // Las Vegas has a discontinuity from Sands to the lane after lights out.
        assert.ok(Math.hypot(rows[i][1] - rows[i-1][1], rows[i][2] - rows[i-1][2]) > 10000);
      } else {
        // At Baku both cars are already queued on the last pre-start fix.
        assert.equal(i, upperBound(rows, start) - 1);
        const still = p => p[1] === rows[i][1] && p[2] === rows[i][2];
        assert.ok(rows.slice(i, j + 1).every(still) && !still(rows[j + 1]));
      }
      box = {pitIndex, releaseMs};
    } else {
      const offset = plan.find(p => p.grid && p.launch === start)?.grid;
      const [, x, y] = rows[upperBound(rows, start) - 1];
      box = {x, y, offset};
      assert.ok(race.geometry.gridBoxes.some(b => b.x === x && b.y === y && b.offset === offset));
    }
    const tyres = race.stints.get(number).sort((a, b) => a.stint_number - b.stint_number);
    const visits = stops.filter(p => p.driver_number === number).sort((a, b) => a.lap_number - b.lap_number);
    assert.equal(tyres.length, visits.length + 1);
    const strategy = visits.map((visit, i) => {
      const lap = visit.lap_number;
      assert.equal(lap, tyres[i].lap_end);
      const {entry, exit, lane} = pitWindow(visit);
      const standstill = plan.find(p => p.full >= entry && p.release <= exit && Math.abs(p.offset) === 2.65);
      // A recorded passage without service stays in replay. It must not
      // turn into a tyre change in the independent strategy.
      const excluded = transits.find(t => t.driver === number && t.lap === lap);
      if (excluded) {
        assert.equal(tyres[i].compound, tyres[i + 1].compound);
        if (excluded.sameSet) {
          assert.ok(standstill, 'Expected a stationary penalty');
          assert.equal(tyres[i + 1].tyre_age_at_start, tyres[i].tyre_age_at_start + lap - tyres[i].lap_start + 1);
        } else {
          assert.ok(!standstill);
        }
        return null;
      }
      // These are estimates from stationary fixes, never official service times.
      assert.ok(standstill, `No service location for #${number} on lap ${lap}`);
      const [, bx, by] = rows[upperBound(rows, standstill.full) - 1];
      const stationary = standstill.release - standstill.full;
      assert.ok(Number.isFinite(bx) && Number.isFinite(by) && stationary > 0 && stationary < lane);
      const location = bays ? {bay: bays.get(team)} : {box: [bx, by]};
      if (bays) assert.ok(Number.isInteger(location.bay), 'Missing bay for ' + team);
      return {lap, compound: tyres[i + 1].compound, lane, stationary, ...location};
    }).filter(Boolean);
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

  assert.ok(completeLap(race.points.get(reference.driverNumber), reference), 'Incomplete reference lap');
  assert.equal(grid.flatMap(r => r.strategy).length + transits.length, stops.length);
  return {session, grid};
}

export async function emit(destination, data) {
  const result = JSON.stringify(data, null, 2) + '\n';
  if (process.argv.includes('--check')) assert.equal(await readFile(destination, 'utf8'), result);
  else await writeFile(destination, result);
}
