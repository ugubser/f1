// Run separately from the offline suite. This uses the same OpenF1 cache as
// the replay service, fetching missing sessions and reference laps on demand.
import assert from 'node:assert/strict';
import * as T from 'three';
import {HistoryService} from '../services/history.mjs';
import {referenceLap} from '../domain/replay.mjs';
import {venueFor, circuits} from '../public/venue.js';
import {buildTrack} from '../public/track3d.js';
import {buildVenue} from '../public/circuit-scene.js';

const history = new HistoryService();
async function getLap(race) {
  const session_key = String(race.session_key);
  const laps = await history.load('laps', {session_key});
  const timed = laps.filter((l) => l.lap_duration > 30 && !l.is_pit_out_lap).sort((a, b) => a.lap_duration - b.lap_duration);
  for (const n of new Set(timed.map((l) => l.driver_number))) {
    const rows = await history.load('location', {session_key, driver_number: String(n)});
    const lap = referenceLap(
      rows,
      laps.filter((l) => l.driver_number === n)
    );
    if (lap) return lap;
  }
  throw Error('No usable reference lap');
}

// Spatial hash of road samples. Leave space for surface paint and overhead
// structures and test a 6.4 m wide corridor around the recorded line.
function checkClearance(track, meshes) {
  const grid = new Map(),
    key = (x, z) => x * 65536 + z;
  for (const p of track.center) {
    const k = key(Math.floor(p[0] / 16), Math.floor(p[2] / 16));
    if (!grid.has(k)) grid.set(k, []);
    grid.get(k).push(p);
  }
  const tri = new T.Triangle(),
    box = new T.Box3();
  for (const name of ['land', 'detail', 'street']) {
    const g = meshes[name];
    if (!g) continue;
    for (let j = 0; j < g.index.count; j += 3) {
      tri.setFromAttributeAndIndices(g.attributes.position, ...g.index.array.subarray(j, j + 3));
      const {a, b, c} = tri;
      const minX = Math.floor((Math.min(a.x, b.x, c.x) - 4) / 16),
        maxX = Math.floor((Math.max(a.x, b.x, c.x) + 4) / 16);
      const minZ = Math.floor((Math.min(a.z, b.z, c.z) - 4) / 16),
        maxZ = Math.floor((Math.max(a.z, b.z, c.z) + 4) / 16);
      for (let i = minX; i <= maxX; i++)
        for (let k = minZ; k <= maxZ; k++) {
          const spots = grid.get(key(i, k));
          if (!spots) continue;
          for (const [x, y, z] of spots) {
            box.min.set(x - 3.2, y + 0.28, z - 3.2);
            box.max.set(x + 3.2, y + 3, z + 3.2);
            if (box.intersectsTriangle(tri))
              throw Error(name + ' triangle ' + j / 3 + ' obstructs road at ' + [x, y, z].map((n) => n.toFixed(1)).join(', '));
          }
        }
    }
  }
}
const checked = new Set();
let total = 0;
for (let year = 2023; year <= 2026; year++) {
  const {races} = await history.races({year});
  for (const race of races) {
    const venue = venueFor({source: 'history', session: {circuit: race.circuit_short_name, start: race.date_start}});
    try {
      assert.equal(venue?.id, race.circuit_key, 'Venue missing or inconsistent');
      const {default: data} = await import('../public/circuits/' + venue.id + '.js');
      const track = buildTrack(await getLap(race), {width: venue.width});
      const meshes = buildVenue(T, track, data, venue);
      assert.ok(meshes, 'Scenery registration failed');
      checkClearance(track, meshes);
      checked.add(venue.id);
      total++;
    } catch (error) {
      console.error(year, race.session_key, race.circuit_short_name, error.message);
      process.exitCode = 1;
    }
  }
}
console.log(total, 'races passed across', checked.size, 'circuits');
assert.equal(checked.size, circuits.length);
