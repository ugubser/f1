// Offline conversion of our seasonal race models. No Node or canvas dependency at runtime.
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
import * as T from 'three';
import {carGeometry} from '../../public/car-model.js';
import {paintLivery} from '../../public/livery.js';
import {detailedBody, raceTrim} from './bodywork.mjs';
import {scheme, teamKey} from '../../public/teams.js';

const args = process.argv.slice(2);
const geometryOnly = args.includes('--geometry-only');
const [destination, team] = args.filter((arg) => arg !== '--geometry-only');
const canvasKit = geometryOnly ? null : createRequire(import.meta.url)('@napi-rs/canvas');
if (canvasKit) globalThis.Path2D = canvasKit.Path2D;
const baseEntries = {
  Ferrari: [16, 55],
  McLaren: [4, 81],
  Mercedes: [44, 63],
  'Red Bull Racing': [1, 11],
  Williams: [2, 23],
  RB: [3, 22],
  Alpine: [10, 31],
  'Haas F1 Team': [20, 27],
  'Aston Martin': [14, 18],
  'Kick Sauber': [24, 77],
};
// The rig supplies separate wheels and front deflectors. Match the Blender
// split in study/vehicle.py, preserving links with one end on the upright.
function detachWheels(geometry) {
  const p = geometry.attributes.position;
  const tags = Array.from({length: p.count}, (_, i) => {
    const x = p.getX(i),
      y = p.getY(i),
      z = p.getZ(i);
    const r = Math.hypot(x - (x > 0 ? 1.74 : -1.83), y - 0.36);
    const tyre = Math.abs(z) > (x > 0 ? 0.667 : 0.585) && r < 0.362;
    const guard = x > 1.36 && x < 2.12 && Math.abs(z) > 0.61 && y > 0.47 && r < 0.404;
    const shift = (x > 0 ? 0 : 4) + (z > 0 ? 0 : 2);
    return ((tyre ? 1 : 0) | (guard ? 2 : 0)) << shift;
  });
  const ids = geometry.index.array,
    keep = [];
  for (let i = 0; i < ids.length; i += 3) {
    const a = ids[i],
      b = ids[i + 1],
      c = ids[i + 2];
    if (!(tags[a] & tags[b] & tags[c])) keep.push(a, b, c);
  }
  geometry.setIndex(keep);
}

const output = new URL('../art/cars/', import.meta.url);
const seasons = team === '--seasons' ? (await import('./entries.json', {with: {type: 'json'}})).default : null;
const catalog = {};
for (const [season, entries] of Object.entries(seasons ?? {2024: baseEntries})) {
  for (const [teamName, numbers] of Object.entries(entries)) {
    if (!seasons && team && teamName !== team) continue;
    const ferrari = teamName === 'Ferrari' && season === '2024';
    const key = ferrari ? 'ferrari' : teamKey({teamName}, Number(season));
    if (!key) throw Error('Unknown entry ' + season + ' ' + teamName);
    const chassis = season === '2024' ? baseEntries[teamName].join('-') : key;
    catalog[season + '/' + teamName] = {chassis, numbers};
    const base = carGeometry(T, key);
    const geometry = detailedBody(base, scheme(key));
    if (!ferrari) detachWheels(geometry);
    const {position, normal, color, uv} = geometry.attributes;
    const rgba = new Float32Array(color.count * 4);
    for (let i = 0; i < color.count; i++) {
      rgba.set([color.getX(i), color.getY(i), color.getZ(i), 1], 4 * i);
      uv.setY(i, 1 - uv.getY(i));
    }
    const indices = Int32Array.from(geometry.index.array).reverse();
    const data = [position.array, normal.array, rgba, uv.array, indices].flatMap((array) => {
      const size = Buffer.alloc(4);
      size.writeUInt32LE(array.byteLength);
      return [size, Buffer.from(array.buffer)];
    });
    if (!seasons || season !== '2024') await writeFile(destination + '/' + chassis + '.bin', Buffer.concat(data));
    if (geometryOnly) continue;
    const substitutes = {Williams: [43], RB: [30], 'Haas F1 Team': [50]};
    for (const number of seasons ? numbers : numbers.concat(substitutes[teamName] ?? [])) {
      const width = 4096;
      const canvas = canvasKit.createCanvas(width, width / 2);
      const context = canvas.getContext('2d');
      context.scale(width / 2048, width / 2048);
      paintLivery(context, key, number, null);
      if (ferrari) raceTrim(context);
      await writeFile(
        new URL((season === '2024' ? '' : key + '-') + number + '.png', output),
        canvas.toBuffer('image/png'),
      );
    }
  }
}
if (seasons) await writeFile(new URL('catalog.json', output), JSON.stringify(catalog, null, 2) + '\n');
