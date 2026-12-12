// Offline conversion of our existing 2024 race models. No Node or canvas dependency at runtime.
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
import * as T from 'three';
import {carGeometry} from '../../public/car-model.js';
import {paintLivery} from '../../public/livery.js';
import {teamKey} from '../../public/teams.js';

const {createCanvas, Path2D} = createRequire(import.meta.url)('@napi-rs/canvas');
globalThis.Path2D = Path2D;
const entry = {
  Ferrari: [16, 55], McLaren: [4, 81], Mercedes: [44, 63], 'Red Bull Racing': [1, 11],
  Williams: [2, 23], RB: [3, 22], Alpine: [10, 31], 'Haas F1 Team': [20, 27],
  'Aston Martin': [14, 18], 'Kick Sauber': [24, 77],
};
const output = new URL('../art/cars/', import.meta.url);
for (const [teamName, numbers] of Object.entries(entry)) {
  const key = teamKey({teamName}, 2024);
  const geometry = carGeometry(T, key);
  const {position, normal, color, uv} = geometry.attributes;
  const rgba = new Float32Array(color.count * 4);
  for (let i = 0; i < color.count; i++) {
    rgba.set([color.getX(i),color.getY(i),color.getZ(i),1],4*i);
    uv.setY(i,1-uv.getY(i));
  }
  const indices = Int32Array.from(geometry.index.array).reverse();
  const data = [position.array,normal.array,rgba,uv.array,indices].flatMap(array => {
    const size = Buffer.alloc(4);
    size.writeUInt32LE(array.byteLength);
    return [size,Buffer.from(array.buffer)];
  });
  await writeFile(process.argv[2]+'/'+numbers.join('-')+'.bin', Buffer.concat(data));
  for (const number of numbers) {
    const canvas = createCanvas(1024,512);
    const context = canvas.getContext('2d');
    context.scale(0.5,0.5);
    paintLivery(context,key,number,null);
    await writeFile(new URL(number+'.png',output),canvas.toBuffer('image/png'));
  }
}
