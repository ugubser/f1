// Historical replay only. Lateral offsets are presentation hints, in metres
// to the driver's right. The underlying samples and race order never change.
import {setImmediate as yieldToIO} from 'node:timers/promises';
import {distanceToPath, pitWindow, upperBound} from './replay.mjs';

const STEP = 100,
  RAMP = 1650,
  HOLD = 400;
// The same 7 m corridor identifies a grid car and a potential pass.
const TRACK_RADIUS = 70; // Source coordinates are decimetres.
const GRID = 2.75,
  PASS = 3.05;
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => x * x * (3 - 2 * x);

export function offsetAt(plan, t) {
  if (!plan?.length) return 0;
  const i = upperBound(plan, t, (segment) => segment.begin) - 1;
  if (i < 0) return 0;
  const {begin, full, release, end, offset, grid, launch} = plan[i];
  if (grid && t < launch + 3200) {
    return grid + (offset - grid) * ease(clamp((t - launch - 900) / 2300));
  }
  if (t >= end) return 0;
  const weight = t < full ? (t - begin) / (full - begin) : t > release ? (end - t) / (end - release) : 1;
  return offset * ease(clamp(weight));
}

// Select the side away from the start straight using the recorded pit
// position and the direction of the nearest part of this session's lap.
function pitSide(road, [, x, y]) {
  if (!road?.length) return 1;
  let nearest = 0,
    distance = Infinity;
  for (const [i, [, a, b]] of road.entries()) {
    const d = (a - x) ** 2 + (b - y) ** 2;
    if (d < distance) {
      nearest = i;
      distance = d;
    }
  }
  if (distance < 80 ** 2) return 0;
  const [, a, b] = road[nearest],
    [, c, d] = road[(nearest + 1) % road.length];
  return Math.sign((x - a) * (d - b) - (y - b) * (c - a));
}

// A pit record alone cannot distinguish a drive-through from a service stop.
// Look for stationary samples inside the lane window before pulling towards the garages.
function boxVisit(points, entry, exit, road) {
  let first = upperBound(points, entry),
    best = 0,
    full,
    release;
  for (let i = first + 1; i < points.length && points[i][0] <= exit; i++) {
    const [t, x, y] = points[i],
      [start, x0, y0] = points[first];
    if (t - points[i - 1][0] > 1000 || Math.hypot(x - x0, y - y0) > 5) first = i;
    else if (t - start > best) {
      best = t - start;
      full = start;
      release = t;
    }
  }
  if (best < 700) return null;
  return {
    begin: Math.max(entry, full - 2300),
    full,
    release,
    end: Math.min(exit, release + 2100),
    offset: 2.65 * pitSide(road, points[upperBound(points, full) - 1]),
  };
}

// A car keeps one lane for connected encounters so it cannot switch sides
// in the middle of a pass. Adjacent encounters must use different lanes.
function encounter(car, t, following) {
  let slot = car.slots.at(-1);
  if (!slot || t - slot.last > 2 * (RAMP + HOLD) || slot.run !== car.run) {
    slot = {first: t, last: t, following, run: car.run, peers: new Map()};
    car.slots.push(slot);
  }
  slot.last = Math.max(slot.last, t);
  return slot;
}

function assign(slots) {
  // A dense launch can require more than three lanes. Prefer each car's
  // grid side, with the outermost centre still 1.4 m inside the nominal edge.
  const pack = [0, 2.3, -2.3, 4.6, -4.6];
  slots.sort((a, b) => b.peers.size - a.peers.size || Number(a.following) - Number(b.following) || a.first - b.first);
  // Revisit the first choices with all neighbours known. Keep a pair's
  // left/right order when they are close enough to touch during launch.
  for (let pass = 0; pass < 3; pass++) {
    for (const slot of slots) {
      const options =
        slot.grid || slot.peers.size >= 3
          ? pack.slice().sort((a, b) => Math.abs(a - (slot.grid || 0)) - Math.abs(b - (slot.grid || 0)))
          : [0, PASS, -PASS];
      let best = Infinity;
      for (const x of options) {
        let conflicts = 0;
        for (const [other, proximity] of slot.peers) {
          if (other.offset === undefined) continue;
          if (Math.abs(x - other.offset) < 2.25) conflicts += proximity.weight;
          if (proximity.launch && (slot.grid - other.grid) * (x - other.offset) < 0) conflicts += 1000;
        }
        if (conflicts < best) {
          slot.offset = x;
          best = conflicts;
        }
      }
    }
  }
}

// A retired car may remain on the pit centreline without a completed pit
// record. Only move it if we have a sustained stationary trace in the lane.
function parked(rows, path, start, road) {
  if (!path.length) return null;
  let first = upperBound(rows, start);
  for (let i = first + 1; i < rows.length; i++) {
    const [t, x, y] = rows[i],
      [since, x0, y0] = rows[first];
    if (t - rows[i - 1][0] > 5000 || Math.hypot(x - x0, y - y0) > 10) first = i;
    else if (t - since >= 30000 && distanceToPath(path, x, y, false) < 10) {
      let j = i;
      while (
        j + 1 < rows.length &&
        rows[j + 1][0] - rows[j][0] <= 5000 &&
        Math.hypot(rows[j + 1][1] - x0, rows[j + 1][2] - y0) <= 10
      )
        j++;
      return {
        begin: since - 3000,
        full: since,
        release: rows[j][0],
        end: rows[j][0] + 2500,
        offset: 4.8 * pitSide(road, rows[first]),
      };
    }
  }
  return null;
}

export async function estimatedLines(dataset, pits) {
  const {points, positions, start, end} = dataset;
  const pitPath = dataset.geometry?.pitLane?.points.map((p) => [0, ...p]) || [];
  // Assume the outside of the first bend for the pole side. Pole side
  // and driving lines are always illustrative. A pit starter stays in lane.
  const poleRight = [9, 14, 22, 61, 65, 70, 144, 149, 152].includes(dataset.session?.circuit_key);
  const cars = [...points]
    .sort(([a], [b]) => a - b)
    .map(([n, rows]) => {
      const stops = pits
        .filter((p) => p.driver_number === n)
        .map(pitWindow)
        .filter((p) => Number.isFinite(p.entry) && Number.isFinite(p.exit))
        .sort((a, b) => a.entry - b.entry);
      const plan = stops.map((p) => boxVisit(rows, p.entry, p.exit, dataset.geometry?.points)).filter(Boolean);
      const parking = parked(rows, pitPath, start, dataset.geometry?.points);
      if (parking) {
        plan.push(parking);
        stops.push({entry: parking.begin, exit: parking.end});
        stops.sort((a, b) => a.entry - b.entry);
      }
      const grid = positions.get(n)?.findLast((p) => Date.parse(p.date) <= start)?.position;
      const slots = [];
      const startSample = rows[upperBound(rows, start) - 1];
      const onGrid =
        startSample &&
        start - startSample[0] <= 1000 &&
        (!dataset.geometry?.points?.length || distanceToPath(dataset.geometry.points, startSample[1], startSample[2]) < TRACK_RADIUS);
      if (onGrid && Number.isInteger(grid) && grid >= 1 && grid <= 22) {
        slots.push({
          first: start - 1000,
          last: start + 3600,
          run: 0,
          peers: new Map(),
          grid: Boolean(grid % 2) === poleRight ? GRID : -GRID,
        });
      }
      // A red-flag restart can begin in the pit lane. Don't treat the
      // queue as a passing pack until it rejoins the circuit.
      if (!onGrid && startSample && dataset.geometry?.points?.length) {
        let exit = start;
        for (let i = upperBound(rows, start); i < rows.length && rows[i][0] < start + 180000; i++) {
          const [t, x, y] = rows[i];
          exit = t;
          if (distanceToPath(dataset.geometry.points, x, y) < 60) break;
        }
        if (exit > start) stops.unshift({entry: start, exit});
      }
      return {n, rows, stops, plan, slots, index: upperBound(rows, start) - 1, stop: 0, run: 0, valid: false};
    });
  // Some races (Melbourne 2023) lack a pit trace or a timed stop during
  // a red flag. A queue far from the recorded lap cannot be a passing pack.
  // Only project close pairs, once per car per scan even in a crowded restart.
  const road = dataset.geometry?.points;
  const onCircuit = (c) => !road?.length || (c.onCircuit ??= distanceToPath(road, c.x, c.y) < TRACK_RADIUS);
  // Scan the whole recorded lap sequence once per shared dataset, independent
  // of rendering speed, seeks, target driver and camera count.
  for (let t = start; t <= end; t += STEP) {
    if ((t - start) % 60000 === 0) {
      await yieldToIO();
      if (dataset.cancelled) return null;
    }
    for (const c of cars) {
      while (c.stops[c.stop]?.exit < t) c.stop++;
      const rows = c.rows;
      while (c.index + 1 < rows.length && rows[c.index + 1][0] <= t) c.index++;
      const a = rows[c.index],
        b = rows[c.index + 1];
      const valid = a && b && b[0] > a[0] && b[0] - a[0] <= 1000 && !(c.stops[c.stop]?.entry <= t);
      if (!valid) {
        if (c.valid) c.run++;
        c.valid = false;
        continue;
      }
      c.valid = true;
      c.onCircuit = undefined;
      const f = (t - a[0]) / (b[0] - a[0]);
      c.dx = b[1] - a[1];
      c.dy = b[2] - a[2];
      c.x = a[1] + f * c.dx;
      c.y = a[2] + f * c.dy;
    }
    for (let i = 0; i < cars.length; i++) {
      const a = cars[i];
      if (!a.valid) continue;
      for (let j = i + 1; j < cars.length; j++) {
        const b = cars[j];
        if (!b.valid) continue;
        const dx = b.x - a.x,
          dy = b.y - a.y;
        // 5.6 m body plus margin for samples between scan instants.
        if (dx * dx + dy * dy > 74 * 74) continue;
        if (!onCircuit(a) || !onCircuit(b)) continue;
        const behind = dx * (a.dx + b.dx) + dy * (a.dy + b.dy) > 0;
        const A = encounter(a, t, behind),
          B = encounter(b, t, !behind);
        let proximity = A.peers.get(B);
        if (!proximity) {
          proximity = {weight: 0, launch: t - start < 3200 && Boolean(A.grid && B.grid)};
          A.peers.set(B, proximity);
          B.peers.set(A, proximity);
        }
        proximity.weight += dx * dx + dy * dy < 56 * 56 ? 4 : 1;
      }
    }
  }
  assign(cars.flatMap((c) => c.slots));
  for (const c of cars) {
    for (const {first, last, offset, grid} of c.slots) {
      if (!offset && !grid) continue;
      const full = first - HOLD,
        release = last + HOLD;
      c.plan.push({begin: full - RAMP, full, release, end: release + RAMP, offset, grid, launch: start});
    }
    c.plan.sort((a, b) => a.begin - b.begin);
  }
  return new Map(cars.map((c) => [c.n, c.plan]));
}
