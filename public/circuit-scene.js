import {atlas, station, sceneryTexture} from './monza.js';
import {Landscape, surroundings} from './landscape.js';
import {alignVenue} from './venue.js';
import {nearestIndex} from './track3d.js';
import {streetLayout} from './street-layout.js';
import {streetGeometry} from './street-scenes.js';
import {streetTexture} from './street-textures.js';
import {landmarks} from './landmarks.js';

const white = 0xfafafa,
  steel = 0x949fa7,
  carbon = 0x202631;
// Principal spectator areas by fraction of the timing lap. Sign picks the
// bank of the road. Their setbacks are checked against the actual circuit.
const stands = {
  2: [-0.13, 0.32, -0.6, 0.89],
  4: [0.11, -0.56, 0.95],
  6: [-0.16, 0.39, -0.89],
  7: [-0.065, -0.15, 0.19, -0.94],
  9: [0.06, -0.32, 0.64, -0.74],
  10: [-0.08, 0.24, -0.69, 0.93],
  12: [0.14, -0.25, 0.81],
  14: [0.08, -0.28, 0.63, -0.94],
  15: [0.15, -0.27, 0.71, -0.93],
  19: [0.09, -0.31, 0.52, -0.86],
  22: [-0.083, 0.65, -0.77, 0.87],
  23: [0.075, -0.59, 0.65, -0.944],
  39: [],
  46: [0.1, -0.21, 0.53, -0.95],
  49: [-0.12, 0.32, -0.75, 0.89],
  55: [0.082, -0.27, 0.62, -0.91],
  61: [0.085, -0.26, 0.67, -0.91],
  63: [0.09, -0.29, 0.61, 0.95],
  65: [0.18, -0.33, 0.855, -0.86],
  70: [0.12, -0.32, 0.55, -0.91],
  144: [0.045, -0.22, 0.88],
  149: [0.066, -0.52, 0.93],
  150: [-0.12, 0.48, -0.92],
  151: [0.09, -0.32, 0.62, -0.87],
  152: [-0.13, 0.36, -0.75, 0.93],
  153: [0.08, -0.25, 0.57, -0.83],
};
function furniture(batch, track, site, v, layout, lamps) {
  const at = (...args) => station(track, ...args);
  const {length: L, center, width} = track;
  const wall = (a, b, z, lo, hi, col, tex) => batch.quad(at(a, z, hi), at(b, z, hi), at(b, z, lo), at(a, z, lo), col, tex);
  const strip = (a, b, z, w, y, col, tex) => batch.quad(at(a, z, y), at(b, z, y), at(b, w, y), at(a, w, y), col, tex);
  const box = (d, z, y, l, w, h, col) => {
    const p = at(d),
      q = at(d + 1);
    batch.box(at(d, z, y), [l, h, w], col, [0, Math.atan2(p[2] - q[2], q[0] - p[0]), 0]);
  };
  const open = (d, z, r) => {
    const [x, , w] = at(d, z);
    return site.nearest(x, w, r > 20 ? 2 : 1).dist >= r;
  };
  const steps = Math.ceil(L / 6),
    span = L / steps;
  const lamp = new batch.T.Color().setRGB(4, 4.35, 5);
  const night = v.light !== 'day';
  const sand = ['sand', 'dunes', 'dry'].includes(v.land);
  const radius = width / 2;
  const pit = track.pit;
  let pitSide = 1;
  if (pit) {
    const distances = [];
    for (let j = 0; j < pit.center.length; j += 4) {
      const [x, , z] = pit.center[j];
      let best = Infinity,
        side;
      for (let i = 0; i < center.length; i += 3) {
        const [a, , b] = center[i],
          d = (x - a) ** 2 + (z - b) ** 2;
        if (d >= best) continue;
        const [tx, tz] = track.ribbon.tangents[i];
        best = d;
        side = (z - b) * tx - (x - a) * tz;
      }
      if (Math.abs(side) > 9) distances.push(side);
    }
    if (distances.length) pitSide = Math.sign(distances.sort((a, b) => a - b)[distances.length >> 1]);
  }
  // Safety fences, three-beam rail, painted aprons and brake boards. Skip
  // offsets that fold over a hairpin, cross a parallel road or block the pits.
  for (let i = 0; i < steps; i++) {
    const d = i * span,
      e = d + span,
      home = d < 315 || d > L - 150;
    const t0 = at(d - 12),
      t1 = at(d),
      t2 = at(d + 12);
    const bend = ((t1[0] - t0[0]) * (t2[2] - t1[2]) - (t1[2] - t0[2]) * (t2[0] - t1[0])) / 144;
    for (const side of [-1, 1]) {
      const edge = side * radius;
      const out = side * (home ? 10 : v.street ? radius + 1.8 : 18 + 5 * Math.sin((d * 4 * Math.PI) / L) ** 2);
      const inner = side * bend > 0.065;
      if (v.id !== 39) {
        if (v.street || home || Math.abs(bend) > 0.04 || sand) {
          const verge = side * (v.street || home ? Math.abs(out) : Math.min(13, Math.abs(out)));
          if (open(d, verge, Math.abs(verge) - 1)) {
            strip(d, e, edge, verge, -0.035, v.street || home ? 0x67666a : sand ? 0xd7bb8e : 0x69696b);
            if (!home && !v.street) {
              strip(d, e, edge, edge + side * 1.7, 0.002, v.accent);
              strip(d, e, edge + side * 1.7, edge + side * 2, 0.008, white);
              if (!inner && sand) strip(d, e, edge + 2 * side, verge, 0.004, v.trim, atlas.ground);
            }
          }
        }
        if (inner && !v.street) {
          for (let part = 0; part < 3; part++)
            strip(
              d + (span * part) / 3,
              d + (span * (part + 1)) / 3,
              edge,
              edge + 1.25 * side,
              0.046,
              (i + part) % 2 ? white : v.id === 7 ? 0xffcd11 : 0xc42429
            );
        }
      }
      if (v.id === 39 && home) continue;
      if (!open(d, out, Math.abs(out) - 1.7) || !open(e, out, Math.abs(out) - 1.7)) continue;
      if (!open(d, (edge + out) / 2, radius - 0.3)) continue;
      if (v.id === 22 && ((d >= layout.portal - 3 && d < layout.exit) || (side === -1 && Math.abs(d - layout.hairpin) < 26)))
        continue;
      if (v.id === 22 && side === 1 && d >= layout.hairpin - 40 && e <= layout.hairpin + 30) continue;
      const board = (i % 23 < 8 || home) && !inner;
      wall(d, e, out, -1.8, 1.13, board ? carbon : steel);
      if (board)
        wall(
          side < 0 ? d : e,
          side < 0 ? e : d,
          out - 0.04 * side,
          0.07,
          1.07,
          white,
          Math.floor(i / 23) % 2 ? atlas.sponsor : atlas.banner
        );
      else for (const h of [0.22, 0.53, 0.84]) wall(d, e, out - 0.04 * side, h, h + 0.083, 0x4c555a);
      if (v.id === 22 && Math.abs(d - layout.hairpin) < 55) continue;
      wall(d, e, out, 1.13, 3.95, white, atlas.fence);
      if (i % 4 === 0 && Math.abs(bend) < 0.12) wall(d, d + 0.095, out, 0, 4.15, steel);
      if (v.id === 61 && Math.abs(d - layout.bridge) < 45) continue;
      if (night && i % (v.id === 61 ? 4 : v.id === 152 ? 5 : 9) === 0) {
        if (layout) lamps.push(...at(d, out - side * 1.72, 12.74));
        box(d, out, 6, 0.17, 0.17, 15, steel);
        box(d, out - side * 0.8, 13.37, 0.17, 1.9, 0.12, steel);
        box(d, out - side * 1.55, 13.24, 2.2, 0.9, 0.24, lamp);
        for (const k of [-0.72, 0, 0.72]) box(d + k, out - side * 1.65, 13.05, 0.59, 1, 0.48, lamp);
      }
    }
  }
  if (v.id === 39) return;
  const grandstand = (start, count, z, roof) => {
    const sign = Math.sign(z),
      back = z + sign * 14;
    for (let i = 0; i < count; i++) {
      const a = start + i * 10,
        b = a + 10;
      if (![a, b].every((d) => open(d, z, 12) && open(d, back, 11) && open(d, z + 7 * sign, 11))) continue;
      wall(a, b, z, -9, 2.25, steel);
      batch.quad(at(a, back, 11), at(b, back, 11), at(b, z, 2.25), at(a, z, 2.25), white, atlas.crowd);
      wall(a, b, back, -10, 11, 0x59616b);
      wall(a, b, z, 1.18, 2.3, white, i % 4 === 0 ? atlas.club : atlas.banner);
      box(a, back, 5, 0.22, 0.26, 23, steel);
      if (roof) {
        strip(a, b, z - 2 * sign, back, 16.25, white);
        wall(a, b, z - 2 * sign, 15.55, 16.3, v.accent);
        box(a, z + 6 * sign, 15.5, 0.22, 16, 0.24, steel);
      }
    }
  };
  grandstand(-100, 33, -pitSide * (v.street ? 14 : 23), true);
  for (const fraction of stands[v.id])
    grandstand(Math.abs(fraction) * L - 45, 9, Math.sign(fraction) * (v.street ? 15 : 31), v.land === 'sand');
  // Use the actual pit trace for apron height and garage setback.
  if (pit) {
    const count = pit.center.length;
    // Pit-wall panels give the lane a continuous edge even with a vertical
    // discrepancy between its trace and the racing surface (notably Spa).
    const edge = (index, rise, delta = 0) => {
      const [x, y, z] = pit.center[index],
        [tx, tz] = pit.ribbon.tangents[index];
      const side = pitSide * (4.35 + delta);
      return [x + tz * side, y + rise, z - tx * side];
    };
    for (let i = 1; i + 3 < count; i += 3) {
      const a = edge(i, 0),
        b = edge(i + 3, 0);
      if ([a, b].some(([x, , z]) => center.some(([u, , w], j) => j % 2 === 0 && (x - u) ** 2 + (z - w) ** 2 < (radius + 1) ** 2)))
        continue;
      const panel = (lo, hi, col, tex, delta = 0) =>
        batch.quad(edge(i, hi, delta), edge(i + 3, hi, delta), edge(i + 3, lo, delta), edge(i, lo, delta), col, tex);
      panel(-1, 1.18, 0xacaeb2);
      panel(0.13, 1.04, white, i % 12 === 1 ? atlas.banner : atlas.sponsor, -0.06);
      panel(1.18, 2.52, white, atlas.fence);
      panel(1.15, 1.26, v.accent, undefined, -0.04);
    }
    const p = (j, z, h) => {
      const [x, y, w] = pit.center[j],
        [tx, tz] = pit.ribbon.tangents[j];
      return [x - pitSide * tz * z, y + h, w + pitSide * tx * z];
    };
    for (let j = Math.max(1, Math.floor(count * 0.17)); j + 4 < count * 0.82; j += 4) {
      const a = p(j, 8, 0),
        b = p(j + 4, 8, 0);
      if ([a, b].some(([x, , z]) => site.nearest(x, z).dist < 7)) continue;
      const closeToStraight = ([x, , z]) => center.some(([u, , w], i) => i % 4 === 0 && (x - u) ** 2 + (z - w) ** 2 < 55 ** 2);
      if (!closeToStraight(a)) continue;
      const face = (z, lo, hi, color, tex) => batch.quad(p(j, z, hi), p(j + 4, z, hi), p(j + 4, z, lo), p(j, z, lo), color, tex);
      batch.quad(p(j, 3, -0.05), p(j + 4, 3, -0.05), p(j + 4, 9, -0.05), p(j, 9, -0.05), 0x77777a);
      face(8, -2, 4, white, atlas.pit);
      face(8, 4, 4.6, v.accent);
      face(8, 4.6, 9, white, atlas.glass);
      face(8, 9, 12, white, atlas.glass);
      face(23, -8, 12, steel);
      batch.quad(p(j, 6, 12), p(j + 4, 6, 12), p(j + 4, 23, 12), p(j, 23, 12), white);
      for (const z of [1.45, 4.9])
        batch.quad(p(j, z, 0.012), p(j + 4, z, 0.012), p(j + 4, z + 0.11, 0.012), p(j, z + 0.11, 0.012), white);
      for (const k of [j, j + 3]) batch.quad(p(k, 1.45, 0.01), p(k, 5, 0.01), p(k + 1, 5, 0.01), p(k + 1, 1.45, 0.01), v.accent);
    }
  }
  let front = -Infinity;
  for (const {x, y, offset: z} of track.gridBoxes) {
    const {index} = nearestIndex(center, x / 10, -y / 10);
    const [a, , b] = center[index],
      [tx, tz] = track.ribbon.tangents[index];
    const d = (index * L) / center.length + (x / 10 - a) * tx + (-y / 10 - b) * tz + 3;
    const gridD = d > L / 2 ? d - L : d;
    front = Math.max(front, gridD);
    strip(d, d + 0.145, z - 1.45, z + 1.45, 0.026, white);
    for (const s of [-1, 1]) strip(d - 1.2, d, z + 1.45 * s, z + 1.45 * s + 0.11, 0.025, white);
    strip(d - 1.36, d - 1.25, z - 1.2, z + 1.2, 0.026, 0xf9c333);
  }
  if (Number.isFinite(front)) strip(front + 2, front + 2.3, -radius, radius, 0.024, white);
  for (const [i, d] of [Number.isFinite(front) ? front + 15 : 55, L * 0.34, L * 0.667, L - 220].entries()) {
    if (!open(d, -10, 8) || !open(d, 10, 8)) continue;
    for (const side of [-1, 1]) box(d, 10 * side, 3, 0.5, 0.6, 10, steel);
    box(d, 0, 7, 0.65, 20.7, 2.22, carbon);
    batch.quad(
      at(d - 0.35, -10.3, 8),
      at(d - 0.35, 10.3, 8),
      at(d - 0.35, 10.3, 6),
      at(d - 0.35, -10.3, 6),
      white,
      i === 0 ? atlas.club : atlas.banner
    );
    if (!i) for (let j = -2; j <= 2; j++) box(d, j * 0.64, 5.62, 0.4, 0.58, 0.74, carbon);
  }
  // Distance markers on corner approaches where there is a clear verge.
  for (const index of track.kerbs.placed) {
    const apex = (index * L) / center.length;
    for (const [j, distance] of [200, 150, 100, 50].entries()) {
      const d = apex - distance,
        z = radius + 1.5;
      if (!open(d, z, z - 0.5)) continue;
      const [x, y, w, h] = atlas.brake;
      batch.quad(at(d, z, 1.4), at(d, z + 1.7, 1.4), at(d, z + 1.7, 0.15), at(d, z, 0.15), white, [x + (j * w) / 4, y, w / 4, h]);
    }
  }
}

export function buildVenue(T, track, data, v) {
  const fit = alignVenue(track, data.route);
  if (!fit) return null;
  let seed = v.id;
  const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  const land = new Landscape(T),
    detail = new Landscape(T);
  const site = surroundings(land, track, data, fit, v, random);
  const layout = streetLayout(track, site, v.id);
  const lamps = [];
  furniture(detail, track, site, v, layout, lamps);
  landmarks(detail, track, site, v);
  return {
    layout,
    lamps,
    street: layout && streetGeometry(T, track, site, v, layout),
    land: land.geometry(),
    detail: detail.geometry(),
    error: fit.error,
    buildings: site.buildings,
    trees: site.trees,
  };
}
export function venueMeshes(T, track, data, v, plane) {
  const result = buildVenue(T, track, data, v);
  if (!result) return null;
  const canvas = document.createElement('canvas');
  canvas.width = 2048;
  canvas.height = 1024;
  sceneryTexture(canvas.getContext('2d'), v.id === 39 ? null : v);
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  const mat = new T.MeshLambertMaterial({map, vertexColors: true, side: T.DoubleSide, alphaTest: 0.46});
  const land = new T.Mesh(result.land, mat);
  const detail = new T.Mesh(result.detail, mat.clone());
  detail.material.clippingPlanes = [plane];
  if (result.street) {
    const art = document.createElement('canvas');
    art.width = 2048;
    art.height = 1024;
    streetTexture(art.getContext('2d'), v.id);
    const tex = new T.CanvasTexture(art);
    tex.colorSpace = T.SRGBColorSpace;
    tex.anisotropy = 4;
    // Baked facade lighting remains visible regardless of the sun direction.
    const material = new T.MeshBasicMaterial({
      map: tex,
      side: T.DoubleSide,
      vertexColors: true,
      clippingPlanes: [plane],
      alphaTest: 0.35,
    });
    detail.add(new T.Mesh(result.street, material));
  }
  if (result.lamps.length) {
    // Shared light halos, depth tested against bridges and foreground cars.
    const points = new T.BufferGeometry();
    points.setAttribute('position', new T.Float32BufferAttribute(result.lamps, 3));
    const sprite = document.createElement('canvas');
    sprite.width = sprite.height = 96;
    const c = sprite.getContext('2d'),
      glow = c.createRadialGradient(48, 48, 0, 48, 48, 48);
    glow.addColorStop(0, 'rgba(255,255,255,1)');
    glow.addColorStop(0.2, 'rgba(221,237,255,.52)');
    glow.addColorStop(0.45, 'rgba(188,220,255,.19)');
    glow.addColorStop(1, 'rgba(173,212,255,0)');
    c.fillStyle = glow;
    c.fillRect(0, 0, 96, 96);
    detail.add(
      new T.Points(
        points,
        new T.PointsMaterial({
          map: new T.CanvasTexture(sprite),
          size: 12,
          depthWrite: false,
          transparent: true,
          blending: T.AdditiveBlending,
          clippingPlanes: [plane],
        })
      )
    );
  }
  return {land, detail, layout: result.layout, error: result.error};
}
