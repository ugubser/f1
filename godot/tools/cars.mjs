// Offline conversion of our existing 2024 race models. No Node or canvas dependency at runtime.
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
import * as T from 'three';
import {carGeometry} from '../../public/car-model.js';
import {paintLivery} from '../../public/livery.js';
import {sf24, raceTrim} from './ferrari.mjs';
import {teamKey} from '../../public/teams.js';

const args = process.argv.slice(2);
const geometryOnly = args.includes('--geometry-only');
const [destination, team] = args.filter(arg => arg !== '--geometry-only');
const canvasKit = geometryOnly ? null : createRequire(import.meta.url)('@napi-rs/canvas');
if (canvasKit) globalThis.Path2D = canvasKit.Path2D;
const entry = {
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
const output = new URL('../art/cars/', import.meta.url);
for (const [teamName, numbers] of Object.entries(entry)) {
  if (team && teamName !== team) continue;
  const ferrari = teamName === 'Ferrari';
  const key = ferrari ? 'ferrari' : teamKey({teamName}, 2024);
  const base = carGeometry(T, key);
  const geometry = ferrari ? sf24(base) : base;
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
  await writeFile(destination + '/' + numbers.join('-') + '.bin', Buffer.concat(data));
  if (geometryOnly) continue;
  for (const number of numbers) {
    const width = ferrari ? 4096 : 1024;
    const canvas = canvasKit.createCanvas(width, width / 2);
    const context = canvas.getContext('2d');
    context.scale(width / 2048, width / 2048);
    paintLivery(context, key, number, null);
    if (ferrari) raceTrim(context);
    await writeFile(new URL(number + '.png', output), canvas.toBuffer('image/png'));
  }
}
