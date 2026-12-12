// Monza close-up model. +X is forward and +Z is the driver's right.
// Surfaces are built once per team, shared between drivers and camera tiles.
import {scheme} from './teams.js';
import {MeshBatch} from './mesh-batch.js';
import {paintLivery, panels} from './livery.js';

const carbon = 0x191b23,
  rubber = 0x202027,
  black = 0x090b11,
  steel = 0x72767c,
  white = 0xffffff;
const pi = Math.PI,
  sides = [-1, 1],
  mix = (a, b, u) => a + (b - a) * u;
const profile = (keys, u) => {
  const t = u * (keys.length - 1),
    i = Math.min(keys.length - 2, Math.floor(t));
  return keys[i].map((x, j) => mix(x, keys[i + 1][j], t - i));
};
export function carGeometry(T, team) {
  const spec = scheme(team),
    ferrari = team === 'ferrari',
    paint = spec.base;
  const shell = spec.id === 'mclaren' ? carbon : paint;
  const b = new MeshBatch(T, 2048, 1024, [1950, 252]);
  const skin = (name, n, m, fn, flip) => b.surface(n, m, fn, white, panels[name], flip);
  // Rounded rectangular sections [station, centre height, half height, half width, lateral centre].
  const loft = (keys, col, side = 1, round = 0.67) => {
    const power = (x) => Math.sign(x) * Math.pow(Math.abs(x), round);
    b.surface(
      keys.length - 1,
      24,
      (u, v) => {
        const [x, y, h, w, z = 0] = profile(keys, u);
        return [x, y + h * power(Math.cos(v * 2 * pi)), side * (z + w * power(Math.sin(v * 2 * pi)))];
      },
      col
    );
    for (const [x, y, h, w, z = 0] of [keys[0], keys.at(-1)]) {
      const cap = new T.CircleGeometry(1, 24),
        points = cap.attributes.position;
      for (let i = 0; i < points.count; i++) {
        points.setXYZ(i, x, y + h * power(points.getX(i)), side * (z + w * power(points.getY(i))));
      }
      cap.computeVertexNormals();
      b.append(cap, col);
    }
  };
  const sphere = (pos, size, col) => b.append(new T.SphereGeometry(1, 20, 12).scale(...size).translate(...pos), col);
  const nose = [
    [0.54, 0.636, 0.34],
    [0.91, 0.617, 0.3],
    [1.31, 0.566, 0.24],
    [1.85, 0.456, 0.178],
    [2.35, 0.333, 0.125],
    [2.68, 0.24, 0.099],
    [2.757, 0.197, 0.067],
  ];
  loft(
    nose.map(([x, y, w]) => [x, y * 0.66, y * 0.33, w]),
    shell
  );
  skin('nose', 10, nose.length - 1, (u, v) => {
    const [x, y, w] = profile(nose, v),
      a = u * 2 - 1;
    return [x, y + 0.005 - 0.032 * a * a * y, -w * a];
  });
  loft(
    [
      [-2.33, 0.36, 0.08, 0.1],
      [-1.62, 0.38, 0.22, 0.28],
      [-0.51, 0.38, 0.3, 0.365],
      [0.19, 0.37, 0.271, 0.39],
      [0.65, 0.36, 0.27, 0.34],
      [1.3, 0.38, 0.17, 0.235],
    ],
    shell
  );
  // Exposed cockpit, steering wheel, visor and halo.
  sphere([0.012, 0.627, 0], [0.477, 0.073, 0.285], black);
  sphere([-0.105, 0.746, 0], [0.168, 0.181, 0.162], spec.id === 'mclaren' ? 0xceff27 : spec.stripe);
  sphere([-0.049, 0.772, 0], [0.14, 0.084, 0.163], 0x223451);
  b.box([0.29, 0.676, 0], [0.054, 0.151, 0.293], carbon, [0, 0, -0.24]);
  b.box([0.258, 0.7, 0], [0.008, 0.063, 0.114], 0x28404a);
  for (let i = -4; i < 5; i++) b.box([0.249, 0.751, i * 0.014], [0.008, 0.012, 0.01], 0x414650);
  const halo = (p) => [0.56 * Math.cos(p) - 0.021, 0.904 - (0.073 * Math.abs(p)) / pi, 0.346 * Math.sin(p)];
  for (let i = -16; i < 16; i++) b.rod(halo(i * 0.126), halo((i + 1) * 0.126), 0.031, shell, 10);
  b.rod([0.603, 0.594, 0], halo(0), 0.027, paint);
  // Air intake and shark fin, including the thin tail running into the exhaust.
  loft(
    [
      [-2.24, 0.49, 0.089, 0.153],
      [-1.85, 0.55, 0.094, 0.178],
      [-1.34, 0.56, 0.121, 0.21],
      [-0.82, 0.62, 0.132, 0.201],
      [-0.52, 0.679, 0.13, 0.173],
      [-0.37, 0.944, 0.135, 0.149],
    ],
    shell
  );
  sphere([-0.366, 0.956, 0], [0.041, 0.111, 0.127], black);
  b.rod([-0.52, 1.054, 0], [-0.52, 1.184, 0], 0.023, carbon);
  b.box([-0.52, 1.183, 0], [0.078, 0.039, 0.286], carbon);
  b.box([-0.57, 0.31, 0], [2.22, 0.44, 0.48], carbon);
  b.box([-0.44, 0.083, 0], [3.13, 0.055, 1.73], carbon);
  for (const s of sides) {
    const cover = [
      [-2.13, 0.726, 0.43, 0.199],
      [-1.78, 0.807, 0.398, 0.265],
      [-1.35, 0.912, 0.416, 0.332],
      [-0.98, 1.013, 0.477, 0.316],
      [-0.69, 1.094, 0.516, 0.297],
      [-0.418, 1.093, 0.554, 0.23],
    ];
    skin(
      s < 0 ? 'coverLeft' : 'cover',
      5,
      8,
      (u, v) => {
        const [x, top, base, z] = profile(cover, u);
        return [x, mix(top, base, v), s * (0.005 + (z - 0.005) * Math.sin(1.72 * Math.pow(v, 0.58)))];
      },
      s < 0
    );
    b.surface(
      5,
      2,
      (u, v) => {
        const [x, top] = profile(cover, u);
        return [x, top + 0.004, s * v * 0.009];
      },
      paint
    );
    b.surface(
      5,
      2,
      (u, v) => {
        const [x, , base, z] = profile(cover, u);
        return [x, mix(base, 0.34, v), s * mix(z * 0.99, 0.134, v)];
      },
      paint
    );
    for (const [x, top, base, z] of [cover[0], cover.at(-1)]) {
      b.surface(
        8,
        3,
        (u, v) => [x, mix(top, base, u), s * v * (0.005 + (z - 0.005) * Math.sin(1.72 * Math.pow(u, 0.58)))],
        x < -2 ? black : paint
      );
    }
    skin(
      'fin',
      4,
      3,
      (u, v) => [-2.117 + 0.447 * u, 0.737 + 0.1 * u - v * 0.131, s * (0.086 + 0.151 * Math.sqrt(v) + u * 0.079)],
      s < 0
    );

    skin(
      s < 0 ? 'flankLeft' : 'flank',
      5,
      3,
      (u, v) => [0.347 + 0.899 * u, 0.636 - 0.061 * u - 0.145 * v, s * (0.369 - 0.114 * u + 0.015 * Math.sin(v * pi))],
      s < 0
    );
    // Inlet lip, undercut, sloping sidepod shoulder. Keep the decals on the curved skin.
    const pod = [
      [-1.6, 0.36, 0.204, 0.435],
      [-1.26, 0.42, 0.171, 0.574],
      [-0.89, 0.494, 0.155, 0.705],
      [-0.48, 0.56, 0.139, 0.812],
      [-0.13, 0.608, 0.209, 0.877],
      [0.205, 0.633, 0.322, 0.903],
      [0.42, 0.614, 0.443, 0.856],
    ];
    for (const row of pod) {
      const curve = Math.sin((row[0] + 1.6) * 1.56);
      row[1] += curve * (spec.shoulder - 1) * 0.35;
      row[3] += curve * (spec.shoulder - 1) * 0.24;
    }
    skin(
      s < 0 ? 'podLeft' : 'pod',
      6,
      10,
      (u, v) => {
        const [x, top, base, z] = profile(pod, u);
        return [x, mix(top, base, v), s * (z - 0.066 + 0.083 * Math.sin(v * pi) - v * v * 0.076)];
      },
      s < 0
    );
    b.surface(
      6,
      6,
      (u, v) => {
        const [x, top, , z] = profile(pod, u);
        return [x, top + 0.045 * Math.sin(v * pi), s * mix(0.178, z - 0.066, v)];
      },
      paint
    );
    b.surface(
      6,
      3,
      (u, v) => {
        const [x, , base, z] = profile(pod, u);
        return [x, mix(base, 0.1, v), s * mix(z - 0.142, 0.222, v)];
      },
      carbon
    );
    sphere([0.402, 0.512, s * 0.561], [0.056, 0.092, 0.248], black);
    b.rod([0.421, 0.616, s * 0.315], [0.421, 0.616, s * 0.816], 0.017, paint);
    b.rod([0.242, 0.526, s * 0.345], [0.363, 0.729, s * 0.642], 0.014, carbon);
    b.box([0.395, 0.741, s * 0.642], [0.103, 0.069, 0.235], shell);
    b.box([0.342, 0.742, s * 0.642], [0.004, 0.047, 0.197], steel);
    skin('mirror', 1, 1, (u, v) => [0.448, 0.774 - 0.066 * v, s * (0.528 + 0.225 * u)], s > 0);
    skin(
      'halo',
      8,
      1,
      (u, v) => {
        const [x, y, z] = halo(1.31 + u * 0.64);
        return [x, y + 0.024 - v * 0.05, s * (z + 0.032)];
      },
      s > 0
    );
    // Floor fences and aero strakes.
    b.rod([-1.52, 0.118, s * 0.813], [0.887, 0.118, s * 0.859], 0.022, carbon);
    skin('floor', 2, 1, (u, v) => [0.14 + 0.65 * u, 0.169 + 0.07 * u - 0.107 * v, s * (0.872 + 0.022 * u)], s < 0);
    for (let i = 0; i < 4; i++) b.box([0.68, 0.143, s * (0.48 + i * 0.107)], [0.54, 0.131, 0.014], carbon, [0, -s * 0.22, 0.12]);
    for (const x of [-1.83, 1.74]) {
      const rear = x < 0,
        width = rear ? 0.406 : 0.324,
        z = s * (0.994 - width / 2),
        rad = 0.36;
      // Rounded shoulders, recessed sidewall, non-glossy slick tread.
      const cross = [
        [0, -0.5],
        [0.308, -0.5],
        [0.345, -0.46],
        [0.357, -0.38],
        [0.36, -0.26],
        [0.36, 0.26],
        [0.357, 0.38],
        [0.345, 0.46],
        [0.319, 0.5],
        [0, 0.5],
      ];
      b.surface(
        56,
        cross.length - 1,
        (u, v, i, j) => {
          const [r, a] = cross[j];
          return [x + r * Math.cos(2 * pi * u), rad + r * Math.sin(2 * pi * u), z + s * a * width];
        },
        rubber
      );
      const face = new T.CircleGeometry(0.338, 56);
      const uv = face.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
      b.append(face.translate(x, rad, s * 0.996), white, panels.wheel, s < 0);
      for (const y of [0.218, 0.428])
        for (const dx of [-0.384, 0.346])
          b.rod(
            [x + dx, rear ? y + 0.048 : Math.min(y + 0.015, dx > 0 ? 0.328 : 0.462), s * (rear ? 0.183 : 0.114)],
            [x, y, s * 0.772],
            0.018,
            carbon
          );
      b.rod([x - 0.255, rear ? 0.55 : 0.465, s * (rear ? 0.315 : 0.149)], [x, 0.243, s * 0.705], 0.02, carbon);
      b.rod([x + 0.074, 0.33, s * (rear ? 0.201 : 0.131)], [x + 0.091, 0.34, s * 0.71], 0.016, steel);
      if (!rear)
        b.surface(
          20,
          2,
          (u, v) => [x + 0.378 * Math.sin((u - 0.45) * 1.84), rad + 0.378 * Math.cos((u - 0.45) * 1.84), s * (0.666 + 0.065 * v)],
          carbon
        );
    }
    // Front wing endplates and drooping rear wing endplates.
    b.box([2.51, 0.18, s * 0.979], [0.551, 0.228, 0.018], carbon);
    skin('tip', 2, 2, (u, v) => [2.27 + 0.468 * u, 0.298 - 0.074 * u - 0.125 * v, s * 0.99], s < 0);
    const end = (u, v) => [
      -2.754 + 0.445 * u + 0.084 * v,
      0.951 - 0.05 * u - 0.415 * v,
      s * (0.505 - 0.063 * v + 0.021 * Math.sin(pi * v)),
    ];
    skin('end', 5, 4, end, s < 0);
    b.surface(
      5,
      4,
      (u, v) => {
        const p = end(u, v);
        p[2] -= s * 0.009;
        return p;
      },
      carbon
    );
    b.rod([-2.52, 0.54, s * 0.449], [-2.31, 0.404, s * 0.264], 0.026, carbon);
    b.rod([-2.46, 0.465, s * 0.096], [-2.537, 0.83, s * 0.096], 0.021, carbon);
  }
  // Four swept aerofoils with raised inner shoulders.
  for (let i = 0; i < 4; i++) {
    const p = (u, v) => {
      const a = u * 2 - 1;
      return [
        2.765 - 0.137 * i - 0.125 * v - 0.087 * a * a,
        0.084 + 0.042 * i + 0.036 * v + 0.049 * Math.sin(a * 2 * pi) ** 2,
        0.978 * a,
      ];
    };
    b.surface(40, 3, p, i === 1 ? paint : carbon);
    if (i === 3)
      skin('front', 40, 3, (u, v) => {
        const a = p(1 - u, 1 - v);
        a[1] += 0.003;
        return a;
      });
  }
  b.surface(32, 5, (u, v) => [-2.355 - 0.326 * v, 0.777 + 0.094 * v + 0.076 * (2 * u - 1) ** 6, (u - 0.5) * 1.014], carbon);
  const flap = (u, v) => [-2.759 + 0.211 * v, 0.993 - 0.144 * v + 0.021 * (2 * u - 1) ** 6, (u - 0.5) * 1.018];
  if (ferrari) b.surface(32, 3, flap, carbon);
  else skin('rear', 32, 3, flap);
  skin('front', 32, 3, (u, v) => {
    const p = flap(1 - u, v);
    p[1] += 0.008;
    return p;
  });
  b.box([-2.419, 0.214, 0], [0.492, 0.059, 1.002], carbon, [0, 0, -0.278]);
  for (let i = -4; i <= 4; i++) b.box([-2.4, 0.148, i * 0.117], [0.512, 0.157, 0.014], carbon, [0, 0, -0.143]);
  b.rod([-2.382, 0.502, 0], [-2.159, 0.492, 0], 0.092, steel, 24);
  b.rod([-2.389, 0.502, 0], [-2.38, 0.502, 0], 0.079, black, 24);
  b.box([-2.59, 0.363, 0], [0.162, 0.164, 0.114], black);
  for (let i = -1; i <= 1; i++)
    for (let j = -2; j <= 2; j++) b.box([-2.675, 0.361 + j * 0.026, i * 0.029], [0.014, 0.019, 0.021], 0xc93325);
  const result = b.geometry();
  if (spec.year === 2026) result.scale(0.965, 1, 0.95);
  return result;
}

export function carMaterial(T, team, number, compound, resolution = 2048) {
  const canvas = document.createElement('canvas');
  canvas.width = resolution;
  canvas.height = resolution / 2;
  const ctx = canvas.getContext('2d');
  ctx.scale(resolution / 2048, resolution / 2048);
  paintLivery(ctx, team, number, compound);
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 8;
  return new T.MeshPhongMaterial({vertexColors: true, map, side: T.DoubleSide, specular: 0x35333b, shininess: 32});
}
