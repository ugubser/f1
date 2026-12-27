import {test} from 'node:test';
import assert from 'node:assert/strict';
import {estimatedLines, offsetAt} from '../domain/estimated-lines.mjs';
import {MotionBuffer} from '../public/motion-buffer.js';
import {placeBesideLine, carsOverlap} from '../public/track3d.js';
import {HistoryService} from '../services/history.mjs';
import {ViewService} from '../services/views.mjs';
import {fixtureLoad, fixtureCircuit, fakeLive, ready, start, session} from './fixtures.mjs';

const samples = (fn, seconds = 20) => Array.from({length: seconds * 4 + 1}, (_, i) => [start + i * 250, fn(i / 4), 0, 50]);
const race = (...rows) => ({
  start,
  end: rows[0].at(-1)[0],
  points: new Map(rows.map((r, i) => [i + 1, r])),
  positions: new Map(),
});

test('grid uses pre-start order only and eases back to the line without a pass', async () => {
  const d = race(
    samples((t) => t * 100),
    samples((t) => t * 100 - 100)
  );
  for (const n of [1, 2])
    d.positions.set(n, [
      {date: new Date(start).toISOString(), position: n},
      {date: new Date(start + 500).toISOString(), position: 3 - n},
    ]);
  const plan = await estimatedLines(d, []);
  assert.equal(offsetAt(plan.get(1), start), -2.75);
  assert.equal(offsetAt(plan.get(2), start), 2.75);
  assert.equal(offsetAt(plan.get(1), start + 8000), 0);
  assert.equal(await estimatedLines({...d, cancelled: true}, []), null);
});

test('Spa and Mexico City use opposite pole sides through both rows', async () => {
  const d = race(...[0, 80, 160, 240].map((x) => samples((t) => t * 100 - x)));
  const order = [3, 1, 2, 4];
  for (const n of d.points.keys()) {
    d.positions.set(n, [{date: new Date(start).toISOString(), position: order[n - 1]}]);
  }
  for (const [circuit_key, pole] of [[7, 2.75], [65, -2.75]]) {
    const plan = await estimatedLines({...d, session: {circuit_key}}, []);
    const lanes = [...d.points.keys()].map((n) => offsetAt(plan.get(n), start));
    assert.deepEqual(lanes, [pole, pole, -pole, -pole], `circuit ${circuit_key}`);
  }
});

test('three cars take distinct lanes at a crossing, stable through rewinds and independent of load order', async () => {
  const d = race(
    samples((t) => 100 * t),
    samples((t) => 120 * t - 200),
    samples((t) => 80 * t + 200)
  );
  const before = structuredClone(d.points);
  const plan = await estimatedLines(d, []);
  assert.deepEqual(d.points, before);
  const offsets = (t) => [...plan.values()].map((line) => offsetAt(line, start + t));
  const side = offsets(10000);
  assert.equal(new Set(side).size, 3);
  assert.deepEqual(offsets(11000), side);
  assert.deepEqual(offsets(9000), side);
  assert.deepEqual(offsets(20000), [0, 0, 0]);
  assert.deepEqual(await estimatedLines({...d, points: new Map([...d.points].reverse())}, []), plan);
  const line = plan.get(2)[0];
  const halfway = offsetAt(plan.get(2), (line.begin + line.full) / 2);
  assert.equal(halfway, line.offset / 2);
});

test('no pass is inferred from opposite sides of a sample gap', async () => {
  const d = race(
    samples((t) => 100 * t),
    samples((t) => 120 * t - 200).filter(([t]) => Math.abs(t - start - 10000) > 5000)
  );
  assert.deepEqual([...(await estimatedLines(d, [])).values()], [[], []]);
});

test('only a stationary pit visit pulls into a box, a drive-through stays on the lane', async () => {
  const d = race(
    samples((t) => (t >= 8 && t <= 11 ? 800 : 100 * t)),
    samples((t) => 100 * t)
  );
  const plan = await estimatedLines(
    d,
    [1, 2].map((driver_number) => ({driver_number, date: new Date(start + 20000).toISOString(), lane_duration: 20}))
  );
  assert.equal(offsetAt(plan.get(1), start + 9000), 2.65);
  assert.equal(offsetAt(plan.get(1), start + 15000), 0);
  assert.deepEqual(plan.get(2), []);
});

test('sustained parking requires a real pit path, excluding the imaginary line closing it', async () => {
  const d = race(samples(() => 0, 40));
  d.geometry = {
    pitLane: {
      points: [
        [-50, 0],
        [0, 100],
        [50, 0],
      ],
    },
  };
  assert.deepEqual((await estimatedLines(d, [])).get(1), []);
  d.geometry.pitLane.points.splice(1, 1, [0, 0]);
  assert.equal(offsetAt((await estimatedLines(d, [])).get(1), start + 35000), 4.8);
});

test('positive offsets follow the road to the right, contact uses both headings and elevation', () => {
  const road = {
    center: [
      [0, 0, 0],
      [2, 0, 0],
    ],
    ribbon: {
      tangents: [
        [1, 0],
        [1, 0],
      ],
    },
  };
  const a = {world: {x: 0, y: 0, z: 0}, heading: 0},
    b = {world: {...a.world}, heading: 0};
  placeBesideLine(b.world, road, 0, 3);
  assert.equal(b.world.z, 3);
  assert.equal(carsOverlap(a, b), false);
  b.heading = Math.PI / 2;
  assert.equal(carsOverlap(a, b), true);
  assert.equal(carsOverlap(b, a), true);
  b.world.y = 3;
  assert.equal(carsOverlap(a, b), false);
});

test('estimated lines start on and can be disabled per view without changing positions or the clock', async (t) => {
  const base = fixtureLoad();
  const load = (name, params) => (name === 'sessions' ? [{...session, circuit_short_name: 'Monza'}] : base(name, params));
  const history = new HistoryService({load, loadCircuit: fixtureCircuit}),
    views = new ViewService({history, live: fakeLive().live});
  t.after(() => views.close());
  const {id} = views.create({source: 'history', raceId: 9590});
  const other = views.create({source: 'history', raceId: 9590});
  const on = await ready(views, id);
  assert.equal(on.settings.overlays.estimatedLines, true);
  const packet = views.coordinates(id, on);
  const motion = new MotionBuffer();
  motion.state(on);
  motion.coordinates(packet);
  assert.equal(motion.pose(1).lateral, -2.75);
  assert.deepEqual(motion.location(1), {...on.cars[0].location, z: 0});

  const enable = {overlays: {estimatedLines: true}};
  assert.throws(() => views.patch(id, {overlays: {estimatedLines: 1}}), /booleans/);
  assert.throws(() => views.patch(id, {...enable, raceId: 9591}), /historical race/);
  views.patch(id, enable);
  assert.equal((await views.snapshot(id)).motionEpoch, on.motionEpoch);
  views.patch(id, {overlays: {estimatedLines: false}});
  const off = await views.snapshot(id);
  assert.equal(off.settings.overlays.estimatedLines, false);
  assert.notEqual(off.motionEpoch, on.motionEpoch);
  assert.deepEqual(off.cars, on.cars);
  assert.deepEqual(off.playback, on.playback);
  assert.equal((await views.snapshot(other.id)).settings.overlays.estimatedLines, true);
  const raw = views.coordinates(id, off);
  assert.deepEqual(packet.cars.map(({lateralMm, ...car}) => car), raw.cars);
  motion.state(off);
  assert.equal(motion.coordinates(packet), false);
  motion.coordinates(raw);
  assert.equal(motion.pose(1).lateral, undefined);
  views.patch(id, {overlays: {names: true}});
  assert.equal((await views.snapshot(id)).settings.overlays.estimatedLines, false);
  views.patch(id, enable);
  const again = await views.snapshot(id);
  assert.notEqual(again.motionEpoch, off.motionEpoch);
  assert.deepEqual(views.coordinates(id, again).cars, packet.cars);
});

test('estimated lines reset on race and source switches and stay absent when unavailable', async (t) => {
  const base = fixtureLoad();
  const load = (name, params) => name === 'sessions'
    ? [{...session, session_key: Number(params.session_key), year: params.session_key === '9592' ? 2022 : 2024}]
    : base(name, params);
  const history = new HistoryService({load, loadCircuit: fixtureCircuit});
  const views = new ViewService({history, live: fakeLive().live});
  t.after(() => views.close());
  const {id} = views.create({source: 'history'});
  const disable = {overlays: {estimatedLines: false}};
  const enable = {overlays: {estimatedLines: true}};
  assert.equal((await views.snapshot(id)).settings.overlays.estimatedLines, undefined);
  views.patch(id, {raceId: 9590});
  assert.equal((await ready(views, id)).settings.overlays.estimatedLines, true);
  views.patch(id, disable);
  views.patch(id, {source: 'live'});
  assert.throws(() => views.patch(id, enable), /historical race/);
  assert.equal((await views.snapshot(id)).settings.overlays.estimatedLines, undefined);
  views.patch(id, {source: 'history'});
  assert.equal((await views.snapshot(id)).settings.overlays.estimatedLines, true);
  views.patch(id, disable);
  views.patch(id, {raceId: 9591});
  assert.equal((await ready(views, id)).settings.overlays.estimatedLines, true);
  views.patch(id, {raceId: 9592});
  const unsupported = await ready(views, id);
  assert.equal(unsupported.status, 'ready');
  assert.equal(unsupported.settings.overlays.estimatedLines, undefined);
  assert.ok(views.coordinates(id, unsupported).cars.every(car => !('lateralMm' in car)));
  assert.throws(() => views.patch(id, enable), /historical race/);
});

test('aligned hints interpolate only in pose and cannot leak across a long gap or a replacement', () => {
  const motion = new MotionBuffer({now: () => 0, wall: () => 0});
  motion.state({
    motionEpoch: 'one',
    serverTime: 0,
    source: 'history',
    playback: {time: 0, start: 0, end: 10000, speed: 1, playing: true},
  });
  const points = [
    [0, 0, 0, 0],
    [1000, 10, 0, 0],
    [9000, 50, 0, 0],
  ];
  const send = (lateralMm) =>
    motion.coordinates({epoch: 'one', replace: true, until: 10000, latest: 10000, cars: [{driverNumber: 4, points, lateralMm}]});
  for (const bad of [[0], [0, 5001, 0], [0, 0.5, 0]]) assert.throws(() => send(bad), /offsets/);
  send([0, 3000, -3000]);
  assert.equal(motion.pose(4, 500).lateral, 1.5);
  assert.equal(motion.location(4, 500).x, 5);
  assert.equal(motion.pose(4, 2000).lateral, 3);
  assert.equal(motion.pose(4, 7000), null);
  send(undefined);
  assert.equal(motion.pose(4, 500).lateral, undefined);
});

test('a 22-car grid can use the opposite pole side and left-side garages', async () => {
  const d = race(samples(() => 100));
  d.points.set(22, d.points.get(1));
  d.session = {circuit_key: 9};
  d.positions.set(22, [{position: 22, date: new Date(start).toISOString()}]);
  const plan = await estimatedLines(d, []);
  assert.equal(offsetAt(plan.get(22), start), -2.75);
  const left = race(samples((t) => (t >= 8 && t <= 11 ? 800 : 100 * t)));
  left.geometry = {
    points: [
      [0, 500, -180],
      [1, 950, -180],
      [2, 1400, -180],
    ],
  };
  const pits = [{driver_number: 1, date: new Date(start + 20000).toISOString(), lane_duration: 20}];
  assert.equal(offsetAt((await estimatedLines(left, pits)).get(1), start + 9000), -2.65);
});

test('a pit-lane restart does not turn a stationary queue into an overtake', async () => {
  const d = race(
    samples(() => 0),
    samples(() => 0)
  );
  d.geometry = {
    points: [
      [0, 0, 150],
      [1, 200, 150],
      [2, 400, 150],
    ],
  };
  d.positions.set(1, [{date: new Date(start).toISOString(), position: 1}]);
  const plan = await estimatedLines(d, []);
  assert.deepEqual([...plan.values()], [[], []]);
});

test('a queue away from the lap is not a passing pack when the session lacks a pit trace', async () => {
  // Melbourne 2023. Cars can sit together 14 m from the straight through
  // a stoppage, with no timed stop and no usable pit polyline.
  const rows = () => samples((t) => (t < 6 ? t * 100 : t > 13 ? 600 + (t - 13) * 100 : 600))
    .map(([t, x, y, z]) => [t, x, t >= start + 5500 && t <= start + 13500 ? 140 : y, z]);
  const d = race(rows(), rows(), rows(), rows(), rows());
  d.geometry = {points: [[0, 0, 0], [1, 1400, 0], [2, 1400, -400], [3, 0, -400]]};
  const source = structuredClone(d.points);
  const plans = await estimatedLines(d, []);
  const shifts = (ms) => [...plans.values()].map((plan) => offsetAt(plan, start + ms));
  assert.deepEqual(shifts(10000), [0, 0, 0, 0, 0]);
  assert.equal(new Set(shifts(2000)).size, 5);
  assert.equal(new Set(shifts(17000)).size, 5);
  assert.deepEqual(d.points, source);
});

test('a post-red-flag standing grid needs the recorded order, instruction and a sustained group stop', async () => {
  const d = race(...Array.from({length: 12}, (_, i) => samples((t) => 1100 - 80 * i + Math.max(0, t - 12) * 100)));
  d.geometry = {points: [[0, 0, 0], [1, 2100, 0]]};
  d.events = [
    {kind: 'control', time: start - 1000, message: 'ORDER FOR RESTART: 2, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11'},
    {kind: 'control', time: start + 2000, message: 'STANDING START PROCEDURE'},
  ];
  const plan = await estimatedLines(d, []);
  assert.equal(offsetAt(plan.get(2), start), 0);
  assert.equal(offsetAt(plan.get(2), start + 7200), -2.75);
  assert.equal(offsetAt(plan.get(2), start + 11800), -2.75);
  assert.equal(offsetAt(plan.get(1), start + 11800), 2.75);
  assert.equal(offsetAt(plan.get(12), start + 11800), 0);
  assert.equal(offsetAt(plan.get(2), start + 19000), 0);
  const staged = new Map(d.points);
  // The first row has a short loss of signal after coming to rest.
  staged.set(2, d.points.get(2).filter(([t]) => Math.abs(t - start - 6000) >= 750));
  // Another car closes right after launch. Its approach ramp must not
  // pull either car out of the stationary grid before the restart.
  staged.set(1, samples((t) => 1100 + Math.max(0, t - 12) * 72));
  const resumed = await estimatedLines({...d, points: staged}, []);
  for (const elapsed of [4750, 6750, 11300, 11800]) assert.equal(offsetAt(resumed.get(2), start + elapsed), -2.75);
  const without = await estimatedLines({...d, events: d.events.slice(0, 1)}, []);
  assert.equal(offsetAt(without.get(2), start + 11800), 0);
  for (const n of [3, 4]) d.points.set(n, d.points.get(n).filter(([t]) => Math.abs(t - start - 11000) > 800));
  const gap = await estimatedLines(d, []);
  assert.equal(offsetAt(gap.get(2), start + 11800), 0);
});

test('a standing start after a red flag keeps the numbered restart order and vacant slots', async () => {
  const d = race(...Array.from({length: 11}, (_, i) =>
    samples(t => 1100 - 80 * i + Math.max(0, t - 12) * 100)));
  d.geometry = {points: [[0, 0, 0], [1, 2100, 0]]};
  const order = {kind: 'control', time: start - 1300000, message: 'ORDER FOR RESTART: 2, 1, 31, 3, 4, 5, 6, 7, 8, 9, 10, 11'};
  const signal = {kind: 'control', time: start + 2000, message: 'STANDING START'};
  const shifts = async events => {
    const plan = await estimatedLines({...d, events}, []);
    return [2, 1, 3, 4].map(n => offsetAt(plan.get(n), start + 11800));
  };
  assert.deepEqual(await shifts([order, signal]), [-2.75, 2.75, 2.75, -2.75]);
  assert.deepEqual(await shifts([order, {...order, time: start, message: 'START ORDER: UNKNOWN'}, signal]), [0, 0, 0, 0]);
  assert.deepEqual(await shifts([signal, {...order, time: start + 3000}]), [0, 0, 0, 0]);
});

test('opposing Suzuka decks do not trigger a pass when the plan coordinates coincide', async () => {
  const d = race(samples((t) => 100 * t), samples((t) => 2000 - 100 * t));
  d.session = {circuit_key: 46};
  assert.deepEqual([...(await estimatedLines(d, [])).values()], [[], []]);
});

test('a delayed standing start honours the original grid with empty boxes for pit starters', async () => {
  // Sepang. A pit release, a safety-car lap and the actual launch are
  // separated by minutes. The running order can change before lights out.
  const d = race(...Array.from({length: 12}, (_, i) =>
    samples(t => 1100 - 80 * i + Math.max(0, t - 240) * 100, 248)
      .map(([t, x, y, z]) => [t, x, i === 1 || t < start + 210000 ? 144 : y, z])));
  d.session = {circuit_key: 12};
  d.geometry = {points: [[0, 0, 0], [1, 2100, 0]]};
  d.events = [
    {kind: 'control', time: start - 1500000, message: 'START ORDER: ORIGINAL GRID'},
    {kind: 'control', time: start + 217000, message: 'STANDING START'},
  ];
  for (const n of d.points.keys()) {
    d.positions.set(n, [
      {date: new Date(start).toISOString(), position: n},
      {date: new Date(start + 208000).toISOString(), position: 13 - n},
    ]);
  }
  // The final car has no usable position until it is already moving.
  d.points.set(12, d.points.get(12).map(([t, x, y, z]) =>
    t <= start + 240000 ? [t, -7201, -8347, z] : [t, x, y, z]));
  const original = structuredClone(d.points);
  const plan = await estimatedLines(d, []);
  const shifts = (s) => [...plan.values()].map(p => offsetAt(p, start + s * 1000));
  assert.deepEqual(shifts(1), Array(12).fill(0));
  assert.deepEqual(shifts(237), [2.75, 0, 2.75, -2.75, 2.75, -2.75, 2.75, -2.75, 2.75, -2.75, 2.75, 0]);
  assert.equal(offsetAt(plan.get(3), start + 247000), 0);
  assert.deepEqual(d.points, original);
  const unidentified = await estimatedLines({...d, events: d.events.slice(1)}, []);
  assert.equal(offsetAt(unidentified.get(1), start + 237000), 0);
  d.positions.get(4)[0].position = 5;
  const duplicate = await estimatedLines(d, []);
  assert.equal(offsetAt(duplicate.get(1), start + 237000), 0);
});
