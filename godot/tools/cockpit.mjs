// Shared close-up parts. Positions follow car-model.js (+X forward, +Z right).
// All panels are drawn here. No image, sponsor font or vector is taken from the film.
import {createRequire} from 'node:module';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {scheme, teamKey} from '../../public/teams.js';
import {drawTeam} from './cockpit-art.mjs';
import {MeshBatch} from '../../public/mesh-batch.js';

const {createCanvas} = createRequire(import.meta.url)('@napi-rs/canvas');
const folder = process.argv[2];
if (!folder) throw Error('Supply a temporary mesh directory');
const white = 0xffffff,
  graphite = 0x181c25,
  alloy = 0x989ca3,
  carbon = 0x0b0d12;
const pi = Math.PI,
  tau = pi * 2,
  mix = (a, b, t) => a + (b - a) * t;
const atlas = {
  crown: [12, 12, 2024, 140],
  front: [12, 164, 2024, 130],
  bridge: [12, 310, 980, 470],
  mirror: [12, 800, 640, 190],
  shoulder: [1010, 310, 402, 680],
  bib: [1426, 310, 610, 337],
  wheel: [1426, 661, 610, 329],
  helmet: [12, 1014, 1016, 1016],
  rail: [1045, 1014, 974, 190],
  dial: [1045, 1220, 470, 470],
  nose: [1532, 1220, 487, 762],
};
const batch = () => new MeshBatch(T, 2048, 2048, [2002, 2024]);
const panel = (b, key, nu, nv, position, flip) => b.surface(nu, nv, position, white, atlas[key], flip);
const round = (b, p, size, r, color) => b.append(new RoundedBoxGeometry(...size, 3, r).translate(...p), color);
const line = (b, points, r, c) =>
  b.append(
    new T.TubeGeometry(new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p))), points.length * 6, r, 10),
    c
  );

async function save(key, b) {
  const mesh = b.geometry();
  const {position, normal, color, uv} = mesh.attributes;
  const rgba = new Float32Array(position.count * 4);
  for (let i = 0; i < position.count; i++) {
    rgba.set([color.getX(i), color.getY(i), color.getZ(i), 1], 4 * i);
    uv.setY(i, 1 - uv.getY(i));
  }
  const indices = Int32Array.from(mesh.index.array).reverse();
  const bytes = [position.array, normal.array, rgba, uv.array, indices].flatMap((data) => {
    if (!data.every(Number.isFinite)) throw Error(key + ' has invalid geometry');
    const size = Buffer.alloc(4);
    size.writeUInt32LE(data.byteLength);
    return [size, Buffer.from(data.buffer)];
  });
  await writeFile(folder + '/' + key + '.bin', Buffer.concat(bytes));
}

// The upper carbon fairing and the inner face follow separate sections.
// Wider at the centre post, thinning towards the driver's shoulders.
function cockpit() {
  const b = batch();
  const rail = (p, t) => {
    const u = p * 2.02,
      cosine = Math.cos(u),
      sine = Math.sin(u);
    const centre = Math.exp(-8 * p * p);
    const n = Math.atan2(0.56 * sine, 0.346 * cosine);
    const top = 0.899 - 0.05 * p * p;
    const sweep = (0.036 + 0.074 * centre) * Math.cos(t);
    return [
      0.56 * cosine - 0.021 + Math.cos(n) * sweep,
      top + (0.032 + 0.012 * centre) * Math.sin(t),
      0.346 * sine + Math.sin(n) * sweep,
    ];
  };
  panel(b, 'crown', 148, 13, (u, v) => rail(2 * u - 1, mix(0.29, 2.48, v)));
  panel(b, 'front', 148, 12, (u, v) => rail(2 * u - 1, mix(2.48, 4.03, v)));
  b.surface(148, 15, (u, v) => rail(2 * u - 1, mix(4.03, tau + 0.29, v)), carbon);
  line(
    b,
    Array.from({length: 41}, (_, i) => rail((i - 20) / 20, 0.37)),
    0.003,
    graphite
  );
  // Tapered central post and the telemetry aerials ahead of the cockpit.
  b.surface(
    28,
    10,
    (u, v) => [
      0.583 - 0.046 * v + (0.041 + 0.029 * v ** 5) * Math.cos(tau * u),
      0.661 + 0.225 * v,
      (0.015 + 0.009 * v ** 8) * Math.sin(tau * u),
    ],
    graphite
  );
  for (const [x, z, h] of [
    [1.405, -0.011, 0.367],
    [1.163, 0.009, 0.196],
  ]) {
    b.rod([x, 0.52, z], [x - 0.018, 0.52 + h, z], 0.0023, carbon, 10);
    b.rod([x, 0.54, z], [x - 0.008, 0.69, z], 0.005, graphite, 10);
    b.rod([x, 0.58, z], [x, 0.62, z], 0.016, alloy, 12);
  }
  // The coaming rises from the nose and folds down into the recess over the wheel.
  const lip = (u, v) => {
    const k = 2 * u - 1;
    return [
      mix(0.996, 0.423 - 0.108 * k * k, v),
      0.62 + 0.128 * v - 0.028 * k * k + 0.009 * Math.cos(k * 5.7) * v,
      (0.277 + 0.01 * v) * k,
    ];
  };
  panel(b, 'bridge', 36, 17, lip);
  b.surface(
    36,
    6,
    (u, v) => {
      const [x, y, z] = lip(u, 1);
      return [x + 0.018 * v, y - 0.128 * v, z];
    },
    carbon
  );
  panel(b, 'nose', 26, 10, (u, v) => {
    const k = 2 * u - 1;
    return [mix(1.93, 0.994, v), 0.47 + 0.154 * v + 0.022 * Math.sin(v * pi) - 0.018 * k * k, k * mix(0.17, 0.273, v)];
  });
  line(
    b,
    Array.from({length: 19}, (_, i) => lip(i / 18, 1)),
    0.006,
    carbon
  );
  line(
    b,
    [
      [0.468, 0.737, -0.137],
      [0.461, 0.762, 0],
      [0.468, 0.737, 0.137],
    ],
    0.008,
    graphite
  );
  b.rod([0.437, 0.671, 0], [0.276, 0.71, 0], 0.021, alloy, 16);
  for (const side of [-1, 1]) {
    const flank = (u, v) => {
      const w = side > 0 ? u : 1 - u;
      return [
        mix(0.824, -0.331, v),
        0.702 - 0.052 * w * w + 0.019 * Math.sin(pi * v) - 0.045 * v ** 3,
        side * (mix(0.211, 0.627, w) - 0.05 * Math.cos(0.5 * pi * v)),
      ];
    };
    panel(b, 'shoulder', 15, 34, flank, side < 0);
    b.surface(
      26,
      4,
      (u, v) => {
        const [x, y, z] = flank(side > 0 ? 1 : 0, u);
        return [x, y - 0.114 * v, z + side * 0.023 * v];
      },
      graphite
    );
    const sill = (u, v) => {
      const w = side > 0 ? u : 1 - u;
      return [
        mix(0.687, 0.194, v),
        0.744 - 0.031 * w * w - 0.012 * v + 0.028 * Math.sin(pi * v),
        side * (0.198 + 0.175 * w - 0.024 * v),
      ];
    };
    panel(b, 'bib', 18, 22, sill);
    // Trim around the instrument opening, seat pads and flush quarter-turn fasteners.
    line(
      b,
      [
        [0.472, 0.722, side * 0.188],
        [0.316, 0.71, side * 0.192],
        [0.15, 0.688, side * 0.204],
        [-0.132, 0.674, side * 0.208],
        [-0.26, 0.707, side * 0.159],
      ],
      0.027,
      carbon
    );
    for (const x of [0.29, 0.51]) {
      b.rod([x, 0.674, 0.378 * side], [x, 0.708, 0.378 * side], 0.007, alloy, 16);
      b.rod([x, 0.708, 0.378 * side], [x, 0.709, 0.378 * side], 0.004, carbon, 8);
    }
    // Rounded aerodynamic mirror, black lip and silvered inset. The retaining
    // stay reaches the housing on both sides of the steering axis.
    const z = side * 0.606;
    round(b, [0.427, 0.742, z], [0.132, 0.074, 0.236], 0.026, graphite);
    round(b, [0.36, 0.74, z], [0.011, 0.052, 0.208], 0.005, alloy);
    b.rod([0.408, 0.601, side * 0.528], [0.424, 0.748, z], 0.011, carbon);
    b.rod([0.212, 0.589, side * 0.327], [0.403, 0.741, z], 0.012, carbon);
    panel(b, 'mirror', 18, 10, (u, v) => [
      0.488 - 0.112 * v,
      0.781 - 0.008 * (2 * u - 1) ** 6 - 0.007 * (2 * v - 1) ** 4,
      z + 0.215 * (u - 0.5),
    ]);
    panel(
      b,
      'rail',
      28,
      6,
      (u, v) => [mix(0.13, -0.291, u), 0.696 - 0.033 * v, 0.258 * side + 0.02 * side * v],
      side > 0
    );
  }
  return b;
}

// A separate yoke rotates about its own spindle. No speed or gear readout
// is inferred from the film. The small graphic is just the entrant's number.
function steering() {
  const b = batch();
  round(b, [0, 0, 0], [0.052, 0.152, 0.294], 0.022, carbon);
  for (const s of [-1, 1]) {
    line(
      b,
      [
        [0.002, 0.061, 0.113 * s],
        [-0.009, 0.045, 0.145 * s],
        [-0.022, -0.016, 0.152 * s],
        [-0.012, -0.068, 0.126 * s],
        [0.012, -0.053, 0.091 * s],
      ],
      0.018,
      graphite
    );
    // Gloves grip the rim in wheel space. Thumbs hook inside the grips,
    // with the knuckles and stitched padding just visible from above.
    const point = (x, y, z) => [x, y, s * z];
    line(b, [point(-0.064, -0.051, 0.163), point(-0.048, 0.006, 0.155), point(-0.03, 0.043, 0.149)], 0.033, 0x151820);
    for (let i = 0; i < 4; i++) {
      const y = 0.042 - i * 0.02;
      line(
        b,
        [point(-0.044, y, 0.167), point(-0.017, y, 0.177), point(0.009, y, 0.16), point(0.013, y, 0.144)],
        0.0103,
        0x292c34
      );
    }
    line(b, [point(-0.053, 0.011, 0.151), point(-0.051, 0.022, 0.13), point(-0.033, 0.029, 0.122)], 0.0135, 0x26292c);
    line(b, [point(-0.084, -0.023, 0.157), point(-0.076, 0.012, 0.155), point(-0.054, 0.054, 0.154)], 0.0021, 0xeaeaea);
    line(b, [point(-0.078, -0.018, 0.146), point(-0.072, 0.007, 0.142), point(-0.065, 0.027, 0.14)], 0.0028, 0xff831b);
    for (const [i, c] of [0x35f795, 0xf62c40, 0xffcc39, 0x79c9fc].entries()) {
      const y = 0.048 - i * 0.028,
        z = 0.108 * s;
      b.rod([-0.018, y, z], [-0.032, y, z], 0.009, 0x333539, 12);
      b.rod([-0.032, y, z], [-0.035, y, z], 0.0065, c, 12);
    }
    b.rod([-0.02, 0.047, 0.129 * s], [-0.031, 0.047, 0.129 * s], 0.005, alloy, 10);
  }
  panel(b, 'wheel', 2, 2, (u, v) => [-0.0267, 0.049 - 0.077 * v, (u - 0.5) * 0.151]);
  for (let i = 0; i < 3; i++) {
    const z = (i - 1) * 0.051;
    b.rod([-0.026, -0.053, z], [-0.037, -0.053, z], 0.017, alloy, 24);
    panel(b, 'dial', 1, 1, (u, v) => [-0.038, -0.053 + 0.035 * (0.5 - v), z + 0.035 * (u - 0.5)]);
  }
  for (let i = -7; i <= 7; i++) b.box([-0.024, 0.062, i * 0.0106], [0.012, 0.0055, 0.0075], white);
  return b;
}

function helmet() {
  const b = batch();
  const g = new T.SphereGeometry(1, 80, 42, 0, tau, 0, pi * 0.54);
  const {uv, position: p} = g.attributes;
  for (let i = 0; i < p.count; i++) uv.setXY(i, 0.5 + 0.49 * p.getZ(i), 0.5 - 0.49 * p.getX(i));
  b.append(g.scale(0.171, 0.186, 0.166), white, atlas.helmet);
  b.append(new T.SphereGeometry(1, 56, 16, 0, tau, pi * 0.46, pi * 0.54).scale(0.166, 0.181, 0.163), carbon);
  b.append(
    new T.SphereGeometry(1, 50, 12, pi * 0.57, pi * 0.86, 0.97, 0.67).scale(0.173, 0.187, 0.168).translate(0.002, 0, 0),
    0x151728
  );
  return b;
}

await Promise.all([save('coaming', cockpit()), save('yoke', steering()), save('lid', helmet())]);

function painter() {
  const chalk = '#f8f9f6';
  const canvas = createCanvas(2048, 2048),
    g = canvas.getContext('2d');
  function fill(x, y, w, h, c) {
    g.fillStyle = c;
    g.fillRect(x, y, w, h);
  }
  function text(t, x, y, size, w, c = chalk, style = 'bold', face = 'DejaVu Sans') {
    g.font = style + ' ' + size + 'px "' + face + '"';
    g.fillStyle = c;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(t, x, y, w);
  }
  function disc(x, y, r, c) {
    g.beginPath();
    g.arc(x, y, r, 0, tau);
    g.fillStyle = c;
    g.fill();
  }
  function area(name, c, paintArea, slot) {
    const [x, y, w, h] = atlas[name];
    g.save();
    g.translate(x, y);
    // Four seats can share one texture. Leave four pixels on each side
    // for the colour to bleed into at coarse mip levels (see trim.gdshader).
    if (slot !== undefined) {
      g.translate(((slot % 2) * w) / 2 + 4, (Math.floor(slot / 2) * h) / 2 + 4);
      g.scale(0.5 - 8 / w, 0.5 - 8 / h);
    }
    const pad = slot === undefined ? 4 : 9;
    fill(-pad, -pad, w + pad * 2, h + pad * 2, c);
    g.beginPath();
    g.rect(0, 0, w, h);
    g.clip();
    paintArea(w, h);
    g.restore();
  }
  fill(0, 0, 2048, 2048, chalk);
  return {canvas, g, fill, text, disc, area};
}

function finish(number, night) {
  const red = number === 16,
    black = '#11151c',
    chalk = '#f8f9f6';
  const paint = red ? '#bc1728' : night ? '#16171d' : '#222a36';
  const {canvas, g, fill, text, disc, area} = painter();
  area('crown', black, () => {
    if (red) {
      fill(858, 0, 308, 140, chalk);
      text('hp', 1012, 96, 77, 244, '#1475bf', 'italic bold');
      text('aws', 368, 100, 53, 170);
      text('SHELL', 686, 106, 37, 174, '#ffce34', 'italic bold');
      text('SCUDERIA', 1330, 98, 36, 220);
      text('RICHARD MILLE', 1660, 100, 36, 324);
    } else {
      fill(488, 0, 1048, 140, '#ff961d');
      text('HALO ITSM', 736, 101, 37, 248, black);
      text('chrome', 1299, 101, 37, 197, black);
      text('DP WORLD', 400, 100, 34, 158);
      text('McLaren', 1705, 100, 34, 214);
    }
  });
  area('front', black, () => {
    text(red ? 'SCUDERIA FERRARI' : night ? 'THE SHILLA   duty free' : 'VELO.COM', 1046, 58, 57, 402);
    text(red ? 'Santander' : 'RICHARD MILLE', 557, 54, 38, 265);
    text(red ? 'Bitdefender' : 'alteryx', 1506, 54, 42, 205);
  });
  area('bridge', paint, () => {
    fill(0, 391, 980, 84, black);
    if (red) {
      text('PERONI', 490, 248, 123, 638, chalk, 'bold', 'DejaVu Serif');
      text('N A S T R O    A Z Z U R R O', 490, 328, 33, 542);
    } else {
      for (const x of [275, 705]) {
        text('Estrella', x, 181, 57, 255);
        text('Galicia', x, 234, 55, 226);
        text('0,0', x, 285, 40, 121);
        text('Dropbox', x, 342, 36, 177);
      }
    }
    for (const x of [105, 330, 650, 875]) {
      disc(x, 403, 10, '#858487');
      disc(x, 403, 5, black);
    }
  });
  area('mirror', paint, () => text(red ? 'VGW PLAY' : 'OKX', 320, 108, 122, 468));
  area('bib', paint, () => {
    text(red ? 'Ray-Ban' : 'FxPro', 305, 190, 60, 404, chalk, red ? 'italic bold' : 'bold', 'DejaVu Serif');
    fill(0, 307, 612, 4, '#0009');
  });
  area('shoulder', paint, () => {
    fill(84, 0, 3, 680, black);
    fill(88, 0, 2, 680, '#fff3');
    g.translate(184, 257);
    g.rotate(-pi * 0.5);
    text(red ? 'CEVA' : 'SMART', 0, -30, 34, 264);
    text('LOGISTICS', 0, 14, 29, 313);
  });
  area('rail', black, () => text(red ? 'SCUDERIA' : 'McLaren', 490, 93, 108, 737));
  area('wheel', '#081519', () => {
    text(String(number), 305, 166, 175, 208, '#c2ebe2');
    for (let i = 0; i < 7; i++) {
      fill(32, 53 + i * 37, 96 + (i % 3) * 20, 9, '#2c6661');
      fill(447, 53 + i * 37, 91 - i * 8, 9, '#584737');
    }
  });
  area('dial', black, () => {
    disc(235, 235, 205, '#93630e');
    disc(235, 235, 165, '#0e1d2b');
    fill(206, 24, 58, 144, chalk);
  });
  area('nose', paint, () => text(String(number), 244, 343, 322, 396, red ? chalk : '#ff8f20', 'italic bold'));
  area('helmet', red ? '#ab1123' : night ? '#272092' : '#a9f806', () => {
    if (red) {
      g.translate(510, 510);
      g.rotate(-0.22);
      for (const side of [-1, 1]) {
        fill(128 * side - 12, -540, 24, 1080, chalk);
        fill(287 * side - 10, -540, 20, 1080, chalk);
      }
      fill(-514, -124, 1028, 32, chalk);
      fill(-122, -512, 244, 628, chalk);
      text('16', 0, -72, 203, 221, '#a30712', 'italic bold');
      text('MONACO', 0, 202, 48, 250);
    } else {
      // Hand-drawn cell outlines and an independent violet night colourway.
      for (let row = -1; row < 7; row++)
        for (let col = -1; col < 7; col++) {
          const x = col * 182 + (row % 2) * 90;
          const y = row * 167;
          g.beginPath();
          for (let j = 0; j <= 48; j++) {
            const a = (tau * j) / 48,
              r = 75 + 11 * Math.sin(3 * a + x) + 9 * Math.cos(2 * a + y);
            g.lineTo(x + r * Math.cos(a), y + r * Math.sin(a));
          }
          g.lineWidth = night ? 14 : 16;
          g.strokeStyle = night ? '#ff3c57' : '#162c32';
          g.stroke();
        }
      disc(506, 455, 155, night ? '#191644' : '#101822');
      text('4', 502, 464, 258, 240, night ? '#ff4d57' : '#cde1ff', 'italic bold');
    }
  });
  const name = red ? 'scarlet' : night ? 'violet' : 'papaya';
  return writeFile(new URL('../benchmark/art/' + name + '.png', import.meta.url), canvas.toBuffer('image/png'));
}

await Promise.all([finish(4, false), finish(4, true), finish(16, false)]);

const book = async (file) => JSON.parse(await readFile(new URL('../art/cars/' + file, import.meta.url), 'utf8'));
const output = new URL('../art/cockpit/', import.meta.url);
await mkdir(output, {recursive: true});
const helmets = await book('helmets.json');
for (const [entry, {chassis, numbers}] of Object.entries(await book('catalog.json'))) {
  const [year, teamName] = entry.split('/');
  const key = teamKey({teamName}, Number(year));
  const palette = numbers.map((n) => helmets[chassis + '/' + n] ?? helmets[n]);
  if (!key || !numbers.length || numbers.length > 4 || palette.some((c) => !c))
    throw Error('Missing cockpit plate: ' + entry);
  const p = painter();
  drawTeam(p, scheme(key), numbers, palette);
  await writeFile(new URL(chassis + '.png', output), p.canvas.toBuffer('image/png'));
}
