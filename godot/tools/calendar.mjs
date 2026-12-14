// Bake the web viewer's street plans, landmarks, terrain and texture atlases
// once per layout. Only the local Godot renderer is needed on a race weekend.
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
import {gzipSync} from 'node:zlib';
import * as T from 'three';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap, pitLaneFromStops} from '../../domain/replay.mjs';
import {circuits} from '../../public/venue.js';
import {buildTrack} from '../../public/track3d.js';
import {buildVenue} from '../../public/circuit-scene.js';
import {monzaGeometry, sceneryTexture} from '../../public/monza.js';
import {streetTexture} from '../../public/street-textures.js';

const kit = createRequire(import.meta.url)('@napi-rs/canvas');
globalThis.Path2D = kit.Path2D;
const save = (file, data) => writeFile(new URL('../art/calendar/' + file, import.meta.url), data);
const history = new HistoryService();
const events = [];
for (const year of [2024, 2025, 2023, 2026]) events.push(...(await history.races({year})).races);
const special = new Set([2, 4, 7, 10, 15, 19, 22, 23, 46, 49, 55, 61, 144, 151, 152]);
const list = {};
for (const venue of circuits) {
  const race = events.find((e) => e.circuit_key === venue.id);
  if (!race) throw Error(venue.name);
  const id = race.session_key;
  list[venue.name] = {id, light: venue.light, width: venue.width, accent: venue.accent, trim: venue.trim};
  // Shanghai 2026 differs appreciably from the earlier lap survey.
  if (venue.id === 49) list[venue.name].variants = [11245];
  if (special.has(venue.id) || (process.argv[2] && Number(process.argv[2]) !== venue.id)) continue;
  await bake(venue, id);
  for (const variant of list[venue.name].variants ?? []) await bake(venue, variant);
}
async function bake(venue, id) {
  try {
    const session_key = String(id);
    const laps = await history.load('laps', {session_key});
    const timed = laps
      .filter((l) => l.lap_duration > 30 && !l.is_pit_out_lap)
      .sort((a, b) => a.lap_duration - b.lap_duration);
    const locations = new Map();
    let lap;
    for (const n of new Set(timed.map((l) => l.driver_number))) {
      const rows = await history.load('location', {session_key, driver_number: String(n)});
      locations.set(n, rows);
      lap = referenceLap(
        rows,
        laps.filter((l) => l.driver_number === n),
      );
      if (lap) break;
    }
    const stops = await history.load('pit', {session_key});
    lap.pitLane = pitLaneFromStops(lap.points, stops, locations);
    // A clean reference lap and a usable pit trace can come from different drivers.
    for (const driver of new Set(stops.map((s) => s.driver_number))) {
      if (lap.pitLane) break;
      if (locations.has(driver)) continue;
      locations.set(driver, await history.load('location', {session_key, driver_number: String(driver)}));
      lap.pitLane = pitLaneFromStops(lap.points, stops, locations);
    }
    const {default: data} = await import('../../public/circuits/' + venue.id + '.js');
    const track = buildTrack(lap, {width: venue.width});
    const result = buildVenue(T, track, data, venue);
    if (!result) throw Error('Unregistered layout');
    const chunks = [];
    function put(array) {
      const bytes = Buffer.from(array.buffer, array.byteOffset, array.byteLength);
      const length = Buffer.alloc(4);
      length.writeUInt32LE(bytes.length);
      chunks.push(length, bytes);
    }
    // Godot uses clockwise winding and top-left texture coordinates.
    function batch(g) {
      const {position, normal, color, uv} = g.attributes;
      put(position.array);
      put(normal.array);
      const tint = new Float32Array(position.count * 4);
      for (let i = 0; i < position.count; i++) {
        tint.set([color.getX(i), color.getY(i), color.getZ(i), 1], 4 * i);
        uv.setY(i, 1 - uv.getY(i));
      }
      put(tint);
      put(uv.array);
      const index = new Uint32Array(g.index.array);
      index.reverse();
      put(index);
    }
    const batches = [result.land, result.detail];
    if (venue.id === 39) batches.push(monzaGeometry(T, track));
    if (result.street) batches.push(result.street);
    for (const g of batches) batch(g);
    const mesh = gzipSync(Buffer.concat(chunks), {level: 6});
    await save(id + '.mesh.gz', mesh);
    for (const street of result.street ? [false, true] : [false]) {
      const canvas = kit.createCanvas(2048, 1024);
      if (street) streetTexture(canvas.getContext('2d'), venue.id);
      else sceneryTexture(canvas.getContext('2d'), venue.id === 39 ? null : venue);
      await save(id + (street ? '-street' : '') + '.png', canvas.toBuffer('image/png'));
    }
    const survey = {
      path: track.center,
      pit: track.pit?.center ?? [],
      count: batches.length,
      street: !!result.street,
      lamps: result.lamps,
    };
    await save(
      id + '.json',
      JSON.stringify(survey, (_, v) => (typeof v === 'number' ? Math.round(v * 1000) / 1000 : v)) + '\n',
    );
    console.log(venue.name, id, track.center.length, survey.pit.length, mesh.length);
  } catch (e) {
    console.error(venue.name, e);
    process.exitCode = 1;
  }
}
await save('index.json', JSON.stringify(list, null, 2) + '\n');
