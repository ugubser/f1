// Count intersecting pairs every 100 ms using the actual historical windows,
// presentation interpolation and 3D footprints. This is not a count of passes.
import assert from 'node:assert/strict';
import {HistoryService} from '../services/history.mjs';
import {ViewService} from '../services/views.mjs';
import {MotionBuffer} from '../public/motion-buffer.js';
import {buildTrack, nearestIndexAround, placeBesideLine, carsOverlap} from '../public/track3d.js';

const views = new ViewService({history: new HistoryService(), clock: () => 0, now: () => 0});
const {id, history: d} = views.create({source: 'history', raceId: 9590});
try {
  await d.task;
  assert.equal(d.status, 'ready', d.message);
  assert.equal(d.points.size, 20);
  const track = buildTrack(d.geometry);
  const motion = new MotionBuffer({now: () => 0, wall: () => 0});
  views.patch(id, {overlays: {estimatedLines: true}});
  views.playback(id, {action: 'speed', speed: 60});
  const cars = [...d.points.keys()].map((n) => ({n}));
  let recorded = 0,
    estimated = 0,
    frames = 0;
  for (let start = d.start; start < d.end; start += 140000) {
    views.playback(id, {action: 'seek', time: start});
    views.playback(id, {action: 'play'});
    const state = await views.snapshot(id);
    motion.state(state);
    motion.coordinates(views.coordinates(id, state));
    for (let t = start; t < Math.min(d.end, start + 140000); t += 100) {
      const visible = [];
      for (const car of cars) {
        const p = motion.pose(car.n, (t - start) / 60);
        if (!p) continue;
        const world = {x: p.x * 0.1, y: (p.z - track.zMin) * 0.1, z: -p.y * 0.1};
        car.index = nearestIndexAround(track.center, world.x, world.z, car.index).index;
        const trackY = track.center[car.index][1];
        if (!Number.isFinite(p.z) || Math.abs(world.y - trackY) > 15) world.y = trackY;
        const [tx, tz] = track.ribbon.tangents[car.index];
        const tangent = Math.atan2(-tz, tx);
        car.raw = {world, heading: p.heading ?? car.raw?.heading ?? tangent};
        car.shift = {world: {...world}, heading: p.heading ?? (p.lateral ? tangent : car.shift?.heading ?? tangent)};
        placeBesideLine(car.shift.world, track, car.index, p.lateral);
        for (const other of visible) {
          if (carsOverlap(car.raw, other.raw)) recorded++;
          if (carsOverlap(car.shift, other.shift)) {
            estimated++;
            if (process.env.VERBOSE) console.log((t - d.start) / 1000, car.n, other.n, p.lateral);
            assert.notEqual(t, d.start, 'Overlapping grid cars');
          }
        }
        visible.push(car);
      }
      if (t === d.start) assert.equal(visible.length, 20);
      frames++;
    }
  }
  console.log({frames, recorded, estimated});
  assert.ok(recorded > 0 && estimated < recorded * 0.1, 'Expected at least 90% fewer overlapping pair samples');
} finally {
  views.close();
}
