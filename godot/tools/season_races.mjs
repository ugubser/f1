// Build the 18 G63 rounds. Only timing facts and independent game inputs
// are shipped. Historical motion still comes from the replay API.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';
import {upperBound, pitWindow} from '../../domain/replay.mjs';
import {assignBays, challenge, emit, field, recording} from './standing_race.mjs';
import {measure, projector} from './drive_event.mjs';

const art = new URL('../art/', import.meta.url);
const json = async path => JSON.parse(await readFile(new URL(path, art)));
const {studies} = await json('circuits.json');
const season = await json('season_2024.json');
const frames = await json('cars/catalog.json');
const ms = seconds => Math.round(seconds * 1000);
const slick = compound => ['MEDIUM', 'HARD', 'SOFT'].includes(compound);

// Reviewed in the pit survey's coordinates. The measured pair of service
// positions generally agrees within a few metres. Use the garage group
// between its neighbours for interrupted visits, e.g. Alpine at Interlagos,
// and for teams without a stationary observation (Haas at Jeddah).
const teams = ['Red Bull Racing', 'Mercedes', 'Ferrari', 'McLaren', 'Aston Martin',
  'Alpine', 'Williams', 'RB', 'Kick Sauber', 'Haas F1 Team'];
const bays = {
  Jeddah:      [337, 365, 387, 408, 431, 452, 476, 497, 519, 541],
  Melbourne:   [458, 440, 422, 405, 387, 370, 353, 338, 318, 299],
  Suzuka:      [528, 499, 473, 447, 421, 395, 368, 344, 319, 290],
  Shanghai:    [449, 467, 493, 518, 542, 567, 592, 617, 643, 667],
  Imola:       [326, 348, 371, 394, 417, 439, 462, 486, 509, 532],
  Montreal:    [414, 393, 363, 347, 326, 303, 281, 259, 236, 212],
  Barcelona:   [365, 390, 416, 441, 466, 491, 516, 543, 567, 591],
  Spielberg:   [392, 414, 435, 455, 475, 497, 519, 540, 560, 582],
  Silverstone: [631, 656, 694, 724, 778, 601, 517, 752, 574, 545],
  Hungaroring: [515, 539, 563, 587, 611, 634, 659, 683, 702, 731],
  Spa:         [295, 320, 346, 372, 397, 423, 450, 477, 502, 528],
  Zandvoort:   [266, 289, 312, 331, 348, 368, 386, 404, 420, 438],
  Austin:      [402, 429, 453, 478, 503, 527, 553, 573, 603, 627],
  Mexico:      [305, 330, 355, 379, 405, 421, 456, 482, 506, 531],
  Interlagos:  [405, 430, 455, 478, 502, 526, 551, 575, 599, 618],
  Lusail:      [711, 736, 762, 787, 813, 840, 866, 890, 917, 943],
  AbuDhabi:    [371, 395, 416, 438, 460, 483, 505, 527, 550, 571],
};

// Index at lights out and last observed stationary time on the replay
// clock. A car already rolling in the lane has no stationary hold. The
// local game uses a separate exit box where the recording starts inside
// the garage row. Do not move the recorded car to that box.
const queues = {
  Melbourne: {24: [384, 7371, 564, 11600]},
  Shanghai: {2: [602, 0, 734, 11200]},
  Imola: {14: [716, 11631]},
  Montreal: {77: [482, 10573], 24: [471, 10573]},
  Barcelona: {23: [565, 0, 645, 10400]},
  Spielberg: {24: [623, 9126]},
  Silverstone: {11: [814, 10951]},
  Hungaroring: {10: [776, 9831]},
  Zandvoort: {20: [462, 10764]},
  Austin: {63: [710, 6613]},
  Mexico: {31: [563, 7567]},
  Interlagos: {55: [667, 1388, 677, 13407]},
};

function pitLaunch(name, n, samples, start, pitAt) {
  const queue = queues[name]?.[n];
  if (!queue) return null;
  const [pitIndex, releaseMs] = queue;
  const i = upperBound(samples, start) - 1;
  const [time, x, y] = samples[i];
  assert.ok(time >= start - 600 && pitAt([x, y]) === pitIndex, 'Unexpected pit start #' + n);
  if (releaseMs) {
    const j = upperBound(samples, start + releaseMs) - 1;
    assert.equal(samples[j][0], start + releaseMs);
    assert.ok(samples.slice(i, j + 1).every(p => p[1] === x && p[2] === y));
  }
  return {pitIndex, firstFixMs: time - start, releaseMs};
}

// There is no lap time for an opening-lap retirement. Use the first
// stationary sample sustained for five seconds after the launch only to
// end visibility. Do not award a crossing or extrapolate any position.
function openingRetirement(points, start) {
  const fixes = points.slice(upperBound(points, start + 5000), upperBound(points, start + 140000));
  for (const [i, [t, x, y]] of fixes.entries()) {
    const j = upperBound(fixes, t + 5000);
    if (j >= fixes.length) break;
    if (fixes.slice(i + 1, j + 1).every(([time, u, v], k) =>
      time - fixes[i+k][0] <= 1100 && Math.hypot(u-x, v-y) <= 6)) return t - start;
  }
  assert.fail('Review first-lap retirement');
}

function history(name, course, survey, race, results, reference) {
  const session = course.session;
  const skipped = name === 'Suzuka' ? 2 : 0;
  // Lap 3 includes the slow return to the grid. Take the shared restart
  // anchor from the pole car and the first crossing from lap 4's start.
  const start = skipped ? race.linePlan.get(1).find(p => p.grid && p.launch > race.start)?.launch : race.start;
  if (skipped) assert.equal(start - race.start, 219975);
  const gp = {session, start, targets: {}, reference};
  const pitAt = projector({...survey, path: survey.pit});
  const withdrawn = [], restart = [];
  for (const row of results) {
    const n = row.driver_number;
    const samples = race.points.get(n);
    const laps = race.driverLaps.get(n);
    if (row.dns || (skipped && row.number_of_laps === 0)) {
      withdrawn.push(n);
      continue;
    }
    if (skipped) {
      const pos = race.positions.get(n).findLast(p => Date.parse(p.date) <= start).position;
      assert.ok(pos > 0 && !restart[pos - 1]);
      restart[pos - 1] = n;
    }
    const pitStart = pitLaunch(name, n, samples, start, pitAt);
    let count = row.number_of_laps;
    if (count === null) {
      assert.ok(name === 'Interlagos' && n === 27 && row.dsq);
      count = Math.max(...laps.filter(r => r.lap_duration > 0).map(r => r.lap_number));
    }
    const crossing = lap => {
      if (lap > count) return null;
      const l = laps.find(r => r.lap_number === lap);
      if (lap === skipped + 1 && (skipped || !l?.lap_duration)) {
        assert.ok(skipped || pitStart);
        const next = laps.find(r => r.lap_number === lap + 1);
        const time = Date.parse(next?.date_start) - start;
        assert.ok(time > 0 && time < 300000);
        return time;
      }
      assert.ok(l?.lap_duration > 0 && Date.parse(l.date_start) >= start, name + ' #' + n + ' lap ' + lap);
      return Date.parse(l.date_start) - start + ms(l.lap_duration);
    };
    const end = count ? crossing(count) : openingRetirement(samples, start);
    assert.ok(end > 0 && start + end <= race.end, name + ' end #' + n);
    const official = row.duration == null || row.dsq ? null : ms(row.duration);
    const target = {first: crossing(skipped + 1), third: crossing(skipped + 3), laps: count - skipped,
      end, score: skipped ? end : official, place: row.position};
    if (skipped) target.official = official;
    if (row.dsq) {
      assert.equal(row.position, null);
      target.dsq = true;
    }
    if (pitStart) target.pitStart = pitStart;
    gp.targets[n] = target;
  }
  if (skipped) {
    gp.playbackStart = race.start;
    gp.skipped = skipped;
    gp.restart = restart;
    assert.equal(restart.length, results.length - withdrawn.length);
    assert.equal(restart[course.recorded_slot - 1], 16);
  }
  if (withdrawn.length) gp.withdrawn = withdrawn;
  return gp;
}

// Game strategy starts from measured dry stints. Preserve the dry grid's
// compound where possible. Same-set drive-throughs, safety-car transits
// and red flag tyre changes are not service visits. A driver who retired
// early, started in rain or never stopped still needs a legal dry plan.
function strategy(name, source, number, slot, bay, distance) {
  const {race, stops} = source;
  const stints = [...(race.stints.get(number) ?? [])].sort((a,b) => a.stint_number-b.stint_number);
  const visits = stops.filter(s => s.driver_number === number);
  const initial = stints[0]?.compound;
  const compound = slick(initial) ? initial : slot % 4 ? 'MEDIUM' : 'HARD';
  const plan = [];
  if (slick(initial)) {
    for (const visit of visits) {
      const lap = visit.lap_number;
      if (lap >= distance - 1 || (name === 'Suzuka' && lap <= 2)) continue;
      const before = stints.find(s => s.lap_end === lap);
      const after = stints.find(s => s.lap_start === lap + 1);
      if (!before || !after || !slick(after.compound)) continue;
      if (after.compound === before.compound &&
          after.tyre_age_at_start === before.tyre_age_at_start + lap - before.lap_start + 1) continue;
      const {entry, exit, lane} = pitWindow(visit);
      const stop = race.linePlan.get(number)?.find(p => Math.abs(p.offset) === 2.65 &&
        p.full >= entry && p.release <= exit);
      const stationary = stop ? stop.release - stop.full : 0;
      if (stationary <= 0 || stationary > 15000 || stationary >= lane) continue;
      plan.push({lap, compound: after.compound, lane, stationary, bay});
    }
  }
  if (!plan.some(s => s.compound !== compound)) {
    const lap = Math.round(distance * (compound === 'HARD' ? .57 : compound === 'SOFT' ? .3 : .42)) + slot % 4;
    plan.splice(0, plan.length, {lap, compound: compound === 'HARD' ? 'MEDIUM' : 'HARD',
      stationary: 2800, bay, estimated: true});
  }
  return {compound, strategy: plan};
}

// The location feed resolves some cars to the same station or even the
// wrong order. A local standing start needs space for contact physics.
// When a row is ambiguous, fit the stagger to this survey, using the
// median implied pole station so one outlier cannot displace the field.
// Never change the recording, the starting order or the pit queue.
function reviewGrid(name, grid, survey) {
  const station = projector(survey);
  const size = survey.path.length;
  const standing = grid.filter(r => r.box.pitIndex == null);
  const positions = standing.map(({box}) => {
    const i = box.station ?? station([box.x, box.y]);
    assert.notEqual(i, null, name + ' unknown starting box');
    return i > size / 2 ? i - size : i;
  });
  const pitch = 8;
  const unfit = positions.some((p, i) =>
    (i && positions[i-1] <= p) || (i > 1 && positions[i-2] - p < pitch));
  if (!unfit) return;
  const front = positions.map((p, i) => p + i * pitch).sort((a, b) => a - b);
  const pole = Math.round((front[(front.length - 1) >> 1] + front[front.length >> 1]) / 2);
  standing.forEach((entry, i) => {
    assert.equal(entry.slot, i + 1);
    const offset = entry.box.offset;
    assert.equal(offset, standing[0].box.offset * (i % 2 ? -1 : 1));
    assert.ok(Math.abs(positions[i] - (pole - i * pitch)) <= 12, name + ' review stagger');
    entry.box = {station: (pole - i * pitch + size) % size, offset, estimated: true};
  });
}

async function prepare(name) {
  const {slug, session} = studies[name];
  const course = await json(slug + '/course.json');
  const survey = await json(slug + '/' + slug + '.json');
  const {service_bounds: bounds} = await json(slug + '/pit.json');
  const source = await recording(session);
  const {race} = source;
  const {reference, sectors, paceMs} = measure(source, survey, []);
  assert.equal(reference.driverNumber, 16);
  assert.equal(course.pace_ms, paceMs);
  assert.deepEqual(course.sectors, sectors);
  assert.equal(course.full_laps, race.totalLaps);
  if (name === 'Bahrain') {
    // All grid fixes and service visits pass the original standing-start bake.
    const gp = await challenge(session, course.full_laps, reference.lap);
    const opponents = await field(gp, .8 * paceMs, 1.2 * paceMs, null, [], source);
    assignBays(opponents.grid, survey, bounds, []);
    return {gp, opponents};
  }
  const result = await upstream('session_result', {session_key: String(session)});
  const gp = history(name, course, survey, race, result, reference);
  const {qualifying} = season.find(r => r.session === session);
  const starting = await upstream('starting_grid', {session_key: String(qualifying)});
  const order = starting.map(s => s.driver_number);
  // Pérez's pit start was confirmed after publication of the initial
  // Silverstone grid. Gasly retired on the formation lap.
  if (name === 'Silverstone') {
    assert.deepEqual(order.slice(-2), [11,10]);
    order.splice(-2, 2, 10, 11);
  }
  assert.deepEqual(new Set(order), new Set(race.drivers.map(r => r.driver_number)));
  const grid = order.map((number, i) => {
    const slot = i + 1;
    const d = race.drivers.find(r => r.driver_number === number);
    const frame = frames['2024/' + d.team_name];
    assert.ok(frame.numbers.includes(number), name + ' car ' + number);
    const bay = bays[name][teams.indexOf(d.team_name)];
    assert.ok(bay >= bounds[0] && bay <= bounds[1]);
    const queue = queues[name]?.[number];
    let box;
    if (queue) {
      const [index, time, pitIndex = index, releaseMs = time] = queue;
      box = {pitIndex, releaseMs};
      if (pitIndex !== index) box.estimated = true;
    } else if (gp.skipped || gp.withdrawn?.includes(number)) {
      // Restore a vacant box or the original Suzuka grid in the local game.
      const pole = {Suzuka: 265, Interlagos: 39, Silverstone: 85}[name];
      const side = name === 'Interlagos' ? 1 : -1;
      box = {station: (pole - 8*i + survey.path.length) % survey.path.length, offset: (i%2 ? -1 : 1)*side*2.75};
    } else {
      const samples = race.points.get(number);
      const [,x,y] = samples[upperBound(samples, gp.start)-1];
      const offset = race.linePlan.get(number).find(p => p.grid && p.launch === gp.start)?.grid;
      assert.ok(race.geometry.gridBoxes.some(b => b.x === x && b.y === y && b.offset === offset),
        name + ' grid box #' + number);
      box = {x, y, offset};
    }
    const times = (race.driverLaps.get(number) || []).filter(l => l.lap_number > 1 && !l.is_pit_out_lap &&
      l.lap_duration > 0 && Math.abs(l.lap_duration*1000 - paceMs) <= .1*paceMs &&
      !source.stops.some(s => s.driver_number === number &&
        (s.lap_number === l.lap_number || s.lap_number + 1 === l.lap_number)))
      .map(l => ms(l.lap_duration)).sort((a,b) => a-b);
    const median = times.length >= 5 ? times[times.length >> 1] : paceMs;
    return {slot, number, code: d.name_acronym, color: d.team_colour, chassis: frame.chassis,
      box, median, ...strategy(name, source, number, slot, bay, course.full_laps)};
  });
  reviewGrid(name, grid, survey);
  return {gp, opponents: {session, grid}};
}

const input = process.argv.slice(2).filter(s => s !== '--check');
const names = ['Bahrain', ...Object.keys(bays)];
for (const name of input.length ? input : names) {
  assert.ok(names.includes(name), 'Expected a G63 study name');
  const {gp, opponents} = await prepare(name);
  const dir = new URL(studies[name].slug + '/', art);
  await emit(new URL('grand_prix.json', dir), gp);
  await emit(new URL('opponents.json', dir), opponents);
  console.log(name, '•', opponents.grid.length, 'seats •', Object.keys(gp.targets).length,
    'starters • #16 lap', gp.reference.lap);
}
