// Shared 2024 bodywork in car-local metres. Share one opaque draw for both entries.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {MeshBatch} from '../../public/mesh-batch.js';
import {panels} from '../../public/livery.js';

const graphite = 0x24242b,
  carbon = 0x13141a,
  titanium = 0x898989;
const tau = Math.PI * 2;

export function detailedBody(base, spec) {
  const accent = spec.base;
  const b = new MeshBatch(T, 2048, 1024, [1950, 252]);
  const tube = (points, r, color) => {
    const curve = new T.CatmullRomCurve3(points.map(p => new T.Vector3(...p)));
    b.append(new T.TubeGeometry(curve, 18, r, 6), color);
  };
  for (const s of [-1, 1]) {
    for (const x of [-1.83, 1.74]) {
      // Flush wheel cover, fluted centre lock, valve and double rim bead.
      for (const [r, width, colour] of [
        [0.238, 0.005, graphite],
        [0.224, 0.003, titanium],
        [0.212, 0.005, accent],
        [0.143, 0.004, carbon],
        [0.075, 0.004, graphite],
      ]) {
        b.append(new T.TorusGeometry(r, width, 6, 56).translate(x, 0.36, s * 0.998), colour);
      }
      for (const [z, radius, color, resolution] of [
        [1, 0.062, graphite, 28],
        [1.007, 0.05, titanium, 12],
        [1.012, 0.042, carbon, 20],
        [1.016, 0.027, 0x434144, 12],
        [1.02, 0.018, 0x08090b, 12],
      ]) {
        b.rod([x, 0.36, s * (z - 0.009)], [x, 0.36, s * z], radius, color, resolution);
      }
      for (let i = 0; i < 16; i++) {
        const a = (i * tau) / 16;
        b.box([x + 0.109 * Math.cos(a), 0.36 + 0.109 * Math.sin(a), s * 0.999], [0.054, 0.009, 0.005], graphite, [
          0,
          0,
          a + 0.19,
        ]);
      }
      const inner = x > 0 ? 0.66 : 0.58;
      b.rod([x, 0.36, s * (inner - 0.045)], [x, 0.36, s * (inner + 0.045)], 0.194, carbon, 32);
      b.box([x + 0.095, 0.423, s * (inner - 0.075)], [0.128, 0.125, 0.094], graphite, [0, 0, 0.23]);
      b.box([x + 0.16, 0.439, s * (inner - 0.075)], [0.008, 0.097, 0.068], 0x06070a, [0, 0, 0.23]);
      for (const y of [0.225, 0.43]) {
        b.rod([x - 0.066, y, s * (inner - 0.072)], [x + 0.062, y, s * (inner - 0.072)], 0.028, titanium);
      }
    }
    // A high front wing stack, adjustment pins and swept endplate foot.
    for (let i = 0; i < 4; i++) {
      b.surface(
        32,
        2,
        (u, v) => [
          2.765 - 0.137 * i - 0.087 * u * u - 0.017 * v,
          0.084 + 0.042 * i + 0.049 * Math.sin(tau * u) ** 2 - 0.011 * Math.sin(v * Math.PI),
          s * 0.978 * u,
        ],
        i === 1 ? accent : graphite
      );
    }
    for (const t of [0.36, 0.65, 0.87]) {
      const p = [2.49, 0.167 + 0.049 * Math.sin(tau * t) ** 2, s * t];
      b.rod(p, [2.34, p[1] + 0.052, s * t], 0.009, titanium);
      b.rod([2.345, p[1] + 0.05, s * t], [2.345, p[1] + 0.086, s * t], 0.013, carbon);
    }
    b.surface(
      12,
      3,
      (u, v) => [2.215 + u * 0.586, 0.068 + 0.04 * (1 - u) ** 3 + 0.011 * v, s * (0.932 + 0.078 * v)],
      graphite
    );
    for (const dx of [2.284, 2.39, 2.5, 2.614, 2.73])
      b.rod([dx, 0.082, s * 0.985], [dx, 0.082, s * 0.995], 0.008, titanium);
    // Vanes above the front wheels, floor edge and the sloped radiator outlet.
    tube(
      [
        [1.61, 0.48, s * 0.634],
        [1.62, 0.669, s * 0.643],
        [1.72, 0.742, s * 0.705],
        [1.93, 0.688, s * 0.708],
      ],
      0.014,
      carbon
    );
    tube(
      [
        [0.83, 0.119, s * 0.86],
        [0.51, 0.142, s * 0.891],
        [-0.74, 0.117, s * 0.886],
        [-1.24, 0.167, s * 0.802],
      ],
      0.018,
      graphite
    );
    for (let k = 0; k < 8; k++) {
      const x = -0.88 + 0.094 * k;
      const h = 0.533 + 0.016 * k;
      b.surface(
        5,
        2,
        (u, v) => [x + 0.028 * v - 0.068 * u, h + 0.015 * v - 0.011 * u, s * (0.35 + 0.234 * u)],
        k % 2 ? carbon : graphite
      );
    }
    tube(
      [
        [0.422, 0.606, s * 0.824],
        [0.46, 0.59, s * 0.708],
        [0.47, 0.594, s * 0.498],
        [0.45, 0.579, s * 0.347],
      ],
      0.015,
      accent
    );
    tube(
      [
        [0.459, 0.496, s * 0.799],
        [0.471, 0.462, s * 0.619],
        [0.456, 0.467, s * 0.398],
      ],
      0.012,
      carbon
    );
    b.rod([0.413, 0.613, s * 0.769], [0.39, 0.723, s * 0.712], 0.009, accent);
    b.rod([0.395, 0.789, s * 0.53], [0.395, 0.789, s * 0.759], 0.009, carbon);
    // Brow, visor pivots and the driver camera.
    b.rod([-0.07, 0.767, s * 0.157], [-0.07, 0.767, s * 0.17], 0.022, titanium, 12);
    b.rod([-0.52, 1.18, s * 0.14], [-0.52, 1.18, s * 0.153], 0.026, graphite, 12);
    b.rod([-0.36, 0.88, s * 0.25], [-0.279, 0.687, s * 0.3], 0.038, accent);
    tube(
      [
        [-0.19, 0.85, s * 0.137],
        [-0.068, 0.844, s * 0.154],
        [0.03, 0.843, s * 0.108],
        [0.071, 0.84, 0],
      ],
      0.012,
      accent
    );
    // Wing supports, endplate edge lights and beam wing.
    b.rod([-2.743, 0.952, s * 0.504], [-2.663, 0.631, s * 0.473], 0.013, graphite);
    for (let i = 0; i < 7; i++)
      b.box([-2.754 + i * 0.005, 0.93 - i * 0.021, s * 0.505], [0.011, 0.015, 0.017], 0xba1419);
    b.surface(20, 4, (u, v) => [-2.26 - 0.33 * v, 0.39 + 0.12 * v + 0.057 * u ** 4, s * (0.135 + 0.325 * u)], graphite);
  }
  b.rod([-2.44, 0.796, 0], [-2.575, 1.028, 0], 0.021, graphite);
  b.box([-2.59, 1.02, 0], [0.264, 0.052, 0.051], carbon, [0, 0, -0.088]);
  b.rod([-2.69, 1.018, 0], [-2.719, 0.973, 0], 0.012, titanium);
  b.rod([0.924, 0.603, 0], [0.912, 0.779, 0], 0.005, carbon);
  b.rod([1.154, 0.583, 0], [1.142, 0.678, 0], 0.006, carbon);
  for (let i = 0; i < 3; i++)
    b.append(
      new T.TorusGeometry(0.086, 0.006, 7, 32).rotateY(Math.PI / 2).translate(-2.39 + i * 0.032, 0.502, 0),
      i === 0 ? titanium : graphite
    );
  // Ferrari receives this trim from the original Cycles study.
  if (spec.id !== 'ferrari') {
    const dome = (a, h, r) => [
      -0.105 + 0.168 * r * Math.cos(a) * Math.cos(h),
      0.746 + 0.181 * r * Math.sin(h),
      0.162 * r * Math.sin(a) * Math.cos(h),
    ];
    b.surface(72, 26, (u, v) => dome(tau * u, 0.08 + 1.49 * v, 1.023), accent);
    for (const [h, w, color] of [
      [0.45, 0.042, carbon],
      [0.496, 0.069, 0xffffff],
      [0.572, 0.172, spec.stripe],
      [0.759, 0.044, 0xffffff],
      [0.827, 0.024, carbon],
    ]) {
      b.surface(72, 4, (u, v) => dome(tau * u, h + w * v + 0.087 * Math.cos(tau * u), 1.037), color);
    }
    for (const a of [0, Math.PI])
      b.surface(8, 24, (u, v) => dome(a + (u - 0.5) * 0.58, 0.82 + 0.75 * v, 1.048), 0xffffff);
    b.surface(
      56,
      16,
      (u, v) => [
        -0.049 + 0.146 * Math.cos((u - 0.5) * 3.45) * Math.cos(v * 1.42 - 0.61),
        0.771 + 0.09 * Math.sin(v * 1.42 - 0.61),
        0.165 * Math.sin((u - 0.5) * 3.45) * Math.cos(v * 1.42 - 0.61),
      ],
      0x111322
    );
    b.surface(
      48,
      12,
      (u, v) => {
        const contour = x => Math.sign(x) * Math.abs(x) ** 0.66 * Math.cos((v * Math.PI) / 2) ** 0.47;
        return [
          2.751 + 0.024 * Math.sin((v * Math.PI) / 2),
          0.129 + 0.066 * contour(Math.cos(tau * u)),
          0.067 * contour(Math.sin(tau * u)),
        ];
      },
      accent
    );
    for (const side of [-1, 1]) {
      tube(
        [
          [0.86, 0.622, 0.15 * side],
          [0.805, 0.665, 0.155 * side],
          [0.75, 0.665, 0.151 * side],
        ],
        0.005,
        carbon
      );
      tube(
        [
          [0.604, 0.573, 0.319 * side],
          [0.94, 0.556, 0.287 * side],
          [1.34, 0.5, 0.224 * side],
          [1.83, 0.406, 0.172 * side],
          [2.37, 0.293, 0.122 * side],
        ],
        0.003,
        carbon
      );
      tube(
        [
          [-0.43, 1.098, side * 0.012],
          [-0.686, 1.1, side * 0.012],
          [-0.98, 1.018, side * 0.012],
          [-1.35, 0.918, side * 0.012],
          [-1.78, 0.813, side * 0.012],
          [-2.12, 0.732, side * 0.012],
        ],
        0.007,
        side > 0 ? spec.stripe : spec.second
      );
      for (let j = 0; j < 4; j++)
        tube(
          Array.from({length: 25}, (_, i) => [
            2.765 - 0.137 * j - 0.087 * (i / 24) ** 2,
            0.084 + 0.042 * j + 0.049 * Math.sin((tau * i) / 24) ** 2,
            (side * 0.978 * i) / 24,
          ]),
          0.0045,
          carbon
        );
      for (let j = 0; j < 7; j++)
        b.rod([0.077 - j * 0.193, 0.13, 0.874 * side], [0.077 - j * 0.193, 0.136, 0.874 * side], 0.008, titanium);
    }
  }
  b.surface(
    32,
    3,
    (u, v) => [-2.764 + 0.211 * v, 0.993 - 0.144 * v + 0.021 * (2 * u - 1) ** 6, (u - 0.5) * 1.018],
    0xffffff,
    panels.rear
  );
  return mergeGeometries([base, b.geometry()]);
}

// Race trim over the project's hand-drawn, high-resolution Ferrari artwork.
export function raceTrim(ctx) {
  for (const name of ['front', 'rear']) {
    const [x, y, w, h] = panels[name];
    ctx.fillStyle = '#111217';
    ctx.fillRect(x - 3, y - 3, w + 6, h + 6);
    for (const u of name === 'front' ? [0.26, 0.74] : [0.346, 0.654]) {
      ctx.save();
      ctx.translate(x + w * u, y + h * 0.5);
      ctx.fillStyle = '#fff';
      ctx.beginPath();
      ctx.arc(0, 0, h * 0.45, 0, tau);
      ctx.fill();
      ctx.fillStyle = '#187ab9';
      ctx.font = 'italic bold ' + h * 0.73 + 'px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('hp', 0, -h * 0.041, h * 0.71);
      ctx.restore();
    }
  }
  const [x, y] = panels.wheel;
  ctx.fillStyle = '#cf0b18';
  ctx.beginPath();
  ctx.arc(x + 248, y + 248, 149, 0, tau);
  ctx.arc(x + 248, y + 248, 117, 0, tau, true);
  ctx.fill();
}
