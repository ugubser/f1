// Original local artwork. One additional atlas and draw call per street
// circuit, shared by all four cameras. See docs/STREET-CIRCUITS.md.
import {station} from './monza.js';
import {Landscape} from './landscape.js';
import {screen, windows, wall, boards, balloon} from './street-textures.js';

const white = 0xffffff,
  tau = Math.PI * 2;
export function streetGeometry(T, track, site, v, layout) {
  const m = new Landscape(T);
  // A reserved white texel for untextured pieces of this atlas.
  m.white = [1980, 1000];
  const at = (d, r, h) => station(track, d, r, h);
  const map = (x, z, y) => {
    const [a, b] = site.project(x, z);
    return [a, y, b];
  };

  const panel = (a, b, lo, hi, color, tex) => m.quad(a(hi), b(hi), b(lo), a(lo), color, tex);
  const along = (d, r) => (h) => at(d, r, h);
  const fixed = (x, z) => (h) => map(x, z, h);
  // Fixed facades face the viewer when endpoints run left to right.
  const face = (x, z, u, w, lo, hi, color, tex) => panel(fixed(x, z), fixed(u, w), lo, hi, color, tex);
  const rod = (a, b, r, color) => m.rod(a, b, r, color, 4);
  const block = (x, z, y, w, d, h, color, angle = 0) => m.box(map(x, z, y), [w, h, d], color, [0, angle, 0]);
  function tower(x, z, w, d, bottom, height, color, slices, angle = 0) {
    const pt = (a, b) => fixed(x + a * Math.cos(angle) + b * Math.sin(angle), z - a * Math.sin(angle) + b * Math.cos(angle));
    const corners = [pt(-w / 2, -d / 2), pt(w / 2, -d / 2), pt(w / 2, d / 2), pt(-w / 2, d / 2)];
    for (let j = 0; j < slices; j++) {
      const a = bottom + (height * j) / slices,
        b = a + height / slices;
      for (let i = 0; i < 4; i++) panel(corners[i], corners[(i + 1) % 4], a, b, color, windows);
    }
    m.quad(...corners.map((p) => p(bottom + height)), color);
  }
  const ctx = {T, m, at, map, along, panel, face, rod, block, tower, site, layout};
  if (v.id === 22) monaco(ctx);
  if (v.id === 152) vegas(ctx);
  if (v.id === 61) singapore(ctx);
  return m.geometry();
}

function monaco({T, m, at, map, along, panel, face, rod, block, tower, layout, site}) {
  const {portal, exit, hairpin, casino} = layout;
  // The gallery has a dark inner wall and repeating warm-lit bays. Build
  // both sides against the road instead of putting a flat roof over fences.
  const sections = Math.ceil((exit - portal) / 6.1);
  for (let i = 0; i < sections; i++) {
    const d = portal + ((exit - portal) * i) / sections,
      e = portal + ((exit - portal) * (i + 1)) / sections;
    const cover = (a, b, r, s, y, col) => m.quad(at(a, r, y), at(b, r, y), at(b, s, y), at(a, s, y), col);
    cover(d, e, -8, 8, 5.9, 0x211e21);
    for (const side of [-1, 1]) {
      const r = side * 6.9;
      const bay = side < 0 && i > 7 && i < sections - 9;
      const wallColor = bay ? 0xffffff : 0x939dad;
      panel(along(d, r), along(e, r), -1, 6, wallColor, wall);
      panel(along(d, r - side * 0.1), along(e, r - side * 0.1), -1, 1.06, 0x7c7470);
      panel(along(side < 0 ? d : e, r - side * 0.12), along(side < 0 ? e : d, r - side * 0.12), 0.08, 1, white, boards[0]);
      cover(d, e, r, side * 5, -0.04, 0x484245);
      const l = side * 5.4;
      cover(d, e, l - 0.45, l + 0.45, 5.82, 0x494143);
      for (const f of [0, 0.5]) {
        const start = d + (e - d) * f + 0.35;
        cover(start, start + 1.68, l - 0.29, l + 0.29, 5.77, i % 4 === 0 ? 0xffe2ac : 0xfff9e4);
      }
      if (i % 3 === 0) panel(along(d, r - side * 0.14), along(d + 0.23, r - side * 0.14), 1, 5.9, 0x393739);
    }
  }
  for (const d of [portal, exit]) {
    panel(along(d, -8), along(d, 8), 5.88, 8.9, white, boards[4]);
  }
  const h = at(hairpin, 0, 0)[1];
  // Jardin island. Pick the widest part of the gap between the two
  // approaches so the planting and lamp standard stay off both lanes.
  let gap = 0,
    root;
  for (let d = hairpin - 30; d < hairpin; d++) {
    const p = at(d, -9, 0),
      r = site.nearest(p[0], p[2]).dist;
    if (r > gap) {
      root = p;
      gap = r;
    }
  }
  if (gap > 7) {
    const p = (x, y, z) => [root[0] + x, root[1] + y, root[2] + z];
    rod(p(0, -3, 0), p(0, 10, 0), 0.12, 0x42423e);
    rod(p(0, 10, 0), p(1, 10, 0), 0.12, 0x3b3933);
    m.box(p(1, 9.8, 0), [0.79, 0.29, 0.52], 0x575751);
    for (let j = 0; j < 5; j++) {
      const x = Math.cos(j * 2.6) * 1.2,
        z = Math.sin(j * 2.6) * 1.2;
      m.append(new T.IcosahedronGeometry(1.18, 1).scale(1, 1.52, 1).translate(...p(x, 1.5, z)), j % 2 ? 0x284525 : 0x567833);
      for (let k = 0; k < 17; k++) {
        const a = k * 2.4,
          r = 1.8;
        m.quad(
          p(x, 2, z),
          p(x + 0.73 * Math.cos(a) - 0.12, 3 + 0.09 * (k % 5), z + 0.73 * Math.sin(a)),
          p(x + r * Math.cos(a), 2.1, z + r * Math.sin(a)),
          p(x + 0.73 * Math.cos(a) + 0.18, 3.13, z + 0.73 * Math.sin(a)),
          k % 2 ? 0x759341 : 0x456333
        );
      }
    }
  }
  // Four stacked terraces wrap around the outside of the Fairmont turn.
  const edge = [
    [143, -80],
    [175, -78],
    [203, -79],
    [222, -90],
    [226, -121],
    [226, -150],
  ];
  for (let i = 1; i < edge.length; i++) {
    const [x, z] = edge[i - 1],
      [u, w] = edge[i];
    const dx = (w - z) * 0.061,
      dz = (x - u) * 0.061;
    face(x, z, u, w, h - 17, h + 0.82, 0x9e917e);
    face(x, z, u, w, h + 0.8, h + 16.8, white, screen);
    face(u + dx, w + dz, x + dx, z + dz, h + 16.8, h + 18.4, white, boards[1]);
    for (let k = 0; k < 6; k++) {
      const f = k / 6;
      block(x + f * (u - x) + dx, z + f * (w - z) + dz, h + 8.8, 0.36, 0.36, 16.2, 0xece4d7);
    }
    for (let j = 0; j <= 4; j++) {
      const y = h + 0.8 + j * 4;
      m.quad(map(x, z, y), map(u, w, y), map(u + dx, w + dz, y), map(x + dx, z + dz, y), 0xd7cdbc);
      face(x + dx, z + dz, u + dx, w + dz, y - 0.22, y + 0.06, 0xfdf3de);
    }
    m.quad(
      map(x, z, h + 18.5),
      map(u, w, h + 18.5),
      map(u - dx * 8, w - dz * 8, h + 18.5),
      map(x - dx * 8, z - dz * 8, h + 18.5),
      0xc4b8a3
    );
  }
  for (const [x, z, w, d, floors] of [
    [229, -151, 15, 20, 2],
    [126, -128, 25, 26, 3],
    [96, -71, 31, 29, 3],
    [160, -236, 20, 34, 4],
    [274, -51, 24, 28, 3],
  ]) {
    tower(x, z, w, d, h - 14, 17 * floors, 0xffdfca, floors);
  }
  // Clip the inside kerb by curvature. A constant-radius offset would
  // fold over itself at the apex of this hairpin.
  for (let j = -24; j < 21; j++) {
    const a = hairpin + j * 1.28,
      b = a + 1.28;
    m.quad(at(a, -4.7, 0.06), at(b, -4.7, 0.06), at(b, -5.7, 0.075), at(a, -5.7, 0.075), j % 2 ? white : 0xc92329);
    const p = at(a, -6.4, 0);
    if (site.nearest(p[0], p[2]).dist < 5.2) continue;
    panel(along(a, -6.1), along(b, -6.1), -0.65, 0.75, 0xe5dac2);
    m.quad(at(a, -6, 0.74), at(b, -6, 0.74), at(b, -7.8, 0.74), at(a, -7.8, 0.74), 0x42512a);
    const shrub = new T.IcosahedronGeometry(0.84, 1);
    m.append(shrub.scale(1, 0.64, 0.9).translate(...at(a, -7, 1)), j % 3 ? 0x485425 : 0x596d29);
    for (let k = 0; k < 5; k++) {
      const p = at(a + k * 0.22, -6.5 - 0.16 * (k % 3), 1.03 + (k % 3) * 0.1);
      m.append(new T.IcosahedronGeometry(0.16, 0).translate(...p), [0xaf353b, 0xe9bd84, 0x354520, 0x667636, 0x5c7339][k]);
    }
  }
  for (let j = -8; j < 6; j++) {
    const d = hairpin + j * 5;
    const [x, y, w, h] = boards[j % 3 ? 3 : 0];
    // Subdivide the outside arc so the panels do not cut through the rail.
    for (let k = 0; k < 5; k++) {
      const a = along(d + k + 1, 6.69),
        b = along(d + k, 6.69);
      panel(a, b, -0.8, 1.15, 0x48515d);
      panel(along(d + k + 1, 6.67), along(d + k, 6.67), 0.09, 1.08, white, [x + ((4 - k) * w) / 5, y, w / 5, h]);
    }
  }
  // Hôtel de Paris, mansard dormers and domes above Casino Square.
  const base = at(casino, 0, 0)[1];
  tower(-44, -4, 48, 76, base - 27, 50, 0xf7e0cd, 3, -0.09);
  tower(67, -62, 43, 46, base - 22, 44, 0xf9e7cf, 3, -0.62);
  const facade = (x, z, u, w) => {
    for (let j = 0; j < 3; j++) {
      const f = j / 3,
        g = (j + 1) / 3;
      face(x + (u - x) * f, z + (w - z) * f, x + (u - x) * g, z + (w - z) * g, base - 3, base + 18, white, windows);
    }
    face(x, z, u, w, base + 18, base + 18.8, 0xe4d1af);
    face(x, z, u, w, base + 18.8, base + 24, 0x383b49);
    for (let j = 0; j < 13; j++) {
      const p = j / 12,
        a = x + (u - x) * p,
        b = z + (w - z) * p,
        big = j % 4 === 0;
      block(a, b, base + 20, 2.7, 2.5, 4.8, 0xf5e5d3);
      block(a, b, base + 10, 0.65, 0.62, 20, 0xffe6ca);
      for (const y of [4, 8, 12, 16]) block(a, b, base + y, 2.8, 2.8, 0.4, 0xe6d9c0);
      block(a + 0.23, b + 0.21, base + 20, 2.1, 2.45, 3, 0x384055);
      m.append(
        new T.SphereGeometry(big ? 3.3 : 1.55, 10, 6).scale(1, big ? 1.45 : 1, 1).translate(...map(a, b, base + (big ? 23 : 21))),
        big ? 0x2c3445 : 0xecdcca
      );
      if (big) rod(map(a, b, base + 24), map(a, b, base + 29), 0.11, 0xc7ab6c);
    }
  };
  facade(-14, -47, -21, 27);
  facade(58, -28, 31, -49);
  face(-15, -40, -18, -10, base + 1, base + 4, white, boards[5]);
  face(58, -28, 31, -49, base, base + 3, white, boards[2]);
  for (let j = 0; j < 10; j++) {
    const d = casino - 34 + j * 6;
    panel(along(d, -6.85), along(d + 6, -6.85), 0.06, 1.08, white, boards[2]);
  }
}

// Wrap artwork by longitude. The band repeats around the shell so oblique
// views show curved type and no front-facing sign plane is needed.
function orb(m, center, rx, ry, tex, count, phase) {
  for (let i = 0; i < count; i++) {
    const geom = new m.T.SphereGeometry(1, 40, 36, phase + (tau * i) / count, tau / count);
    const uv = geom.attributes.uv;
    for (let j = 0; j < uv.count; j++) uv.setXY(j, Math.min(1, Math.max(0, uv.getX(j))), 1 - uv.getY(j));
    m.append(geom.scale(rx, ry, rx).translate(...center), white, tex);
  }
}

function vegas({m, map, at, site, panel, along, face, rod, block, tower, layout}) {
  const {sphere, strip} = layout;
  // Floodlight gantries around the Sphere and across Las Vegas Boulevard.
  for (const d of [sphere - 212, sphere + 94, sphere + 312, strip - 810, strip - 294, strip + 201]) {
    for (const r of [-9, 9]) {
      const [x, , z] = at(d, r, 0);
      if (site.nearest(x, z).dist >= 7) rod(at(d, r, -1.2), at(d, r, 11.4), 0.17, 0x889599);
    }
    for (let j = 0; j < 16; j++) {
      const r = -9 + j * 1.125;
      for (const h of [10.4, 11.4]) rod(at(d, r, h), at(d, r + 1.125, h), 0.062, 0xbfcbd2);
      rod(at(d, r, j % 2 ? 10.4 : 11.4), at(d, r + 1.125, j % 2 ? 11.4 : 10.4), 0.08, 0xe1e2d9);
      if (j % 4 === 1) m.box(at(d, r, 10.25), [0.7, 0.22, 0.75], 0xfcfdff);
    }
  }
  // Exosphere shell and the low concourse beneath its equator.
  orb(m, map(-77, -1262, 26), 87, 86, screen, 3, 2.61);
  for (let i = 0; i < 56; i++) {
    const ring = (j, y, r) => map(-77 + r * Math.cos((j * tau) / 56), -1262 + r * Math.sin((j * tau) / 56), y);
    for (const y of [3, 6, 9]) rod(ring(i, y, 87), ring(i + 1, y, 87), 0.36, 0xda429c);
  }
  // Omit inside panels that fold back onto the course at the chicane.
  for (let i = -54; i < 58; i++) {
    for (const side of [-1, 1]) {
      const r = side * 7.35;
      for (let part = 0; part < 3; part++) {
        const a = sphere + i * 6 + 2 * part,
          b = a + 2;
        const clear = (d) => {
          const [x, , z] = at(d, r);
          return site.nearest(x, z).dist > 5.85;
        };
        if (!clear(a) || !clear(b)) continue;
        const [x, y, w, h] = boards[Math.abs(i >> 1) % 2];
        panel(along(side < 0 ? a : b, r), along(side < 0 ? b : a, r), 0.03, 1.11, white, [
          x + ((side < 0 ? part : 2 - part) * w) / 3,
          y,
          w / 3,
          h,
        ]);
        if (side < 0)
          m.quad(
            at(a, -5.72, 0.013),
            at(b, -5.72, 0.013),
            at(b, -7.41, 0.02),
            at(a, -7.41, 0.02),
            i % 6 === 0 ? 0x89ecd2 : 0x088571
          );
      }
    }
  }
  // Paris Las Vegas. Tapered iron lattice with four splayed legs and
  // crossed bracing instead of the generic extruded map footprint.
  const x = -986,
    z = -282;
  const leg = (i, y) => {
    const w = 1.25 + 24 * Math.pow(Math.max(0, 1 - y / 150), 3.75) + 7 * (1 - y / 150);
    return map(x + w * (i === 0 || i === 3 ? -1 : 1), z + w * (i < 2 ? -1 : 1), y);
  };
  for (let j = 0; j < 30; j++) {
    const y = j * 5,
      c = j < 9 ? 0xffab58 : j < 17 ? 0xff5331 : 0xff372d;
    for (let i = 0; i < 4; i++) {
      const n = (i + 1) % 4;
      rod(leg(i, y), leg(i, y + 5), j < 12 ? 1.05 : 0.59, c);
      rod(leg(i, y), leg(n, y), 0.25, c);
      if (j >= 5) {
        rod(leg(i, y), leg(n, y + 5), 0.22, 0xffb453);
        rod(leg(n, y), leg(i, y + 5), 0.22, c);
      } else {
        const a = leg(i, y + 5),
          b = leg(i, y);
        for (const q of [1, -1]) rod([b[0] + q * 4, b[1], b[2]], [a[0] - q * 4, a[1], a[2]], 0.4, c);
      }
    }
  }
  for (const [y, w] of [
    [28, 42],
    [59, 23],
    [137, 9],
  ]) {
    block(x, z, y, w, w, 3.4, 0x9f321d);
    block(x, z, y + 1.7, w + 1, w + 1, 0.7, 0xffdb82);
  }
  rod(map(x, z, 145), map(x, z, 165), 0.75, 0xffe3be);
  // Balloon marquee, LED billboards and the hotel's floodlit wings.
  const bx = -1025,
    bz = -378;
  orb(m, map(bx, bz, 45), 16, 19, balloon, 3, 3.97);
  block(bx, bz, 18, 10, 10, 34, 0x542e22);
  for (const y of [25, 27, 29]) block(bx, bz, y, 13, 13, 0.6, 0xffce6a);
  tower(-824, -263, 105, 111, 0, 112, 0xffac6a, 4);
  for (const side of [-1, 1]) {
    tower(-850, -258 + side * 96, 60, 137, 0, 98, 0xff8755, 4, 0.57 * side);
    for (let j = -5; j <= 5; j++) {
      const px = -850 + side * j * 5.34 - 26,
        pz = -258 + side * 96 + j * 8.4 + side * 16;
      rod(map(px, pz, 6), map(px, pz, 100), 0.73, j % 2 ? 0xff7b39 : 0xf94629);
    }
  }
  for (let j = 0; j < 5; j++) {
    const q = -516 + j * 91;
    block(-1007, q, 9, 29, 64, 19, 0x39212f);
    face(-1022, q - 28, -1022, q + 28, 5, 18, white, boards[[2, 5, 4, 2, 5][j]]);
    for (const y of [18, 20]) rod(map(-1022, q - 30, y), map(-1022, q + 30, y), 0.38, 0xfe824d);
  }
  // Pedestrian level storefronts and illuminated marquees along the Strip.
  for (let j = 0; j < 27; j++) {
    const d = strip - 1110 + 46 * j;
    if (Math.abs(strip - d) < 145) continue;
    const height = 17 + Math.sin(j * 3) * 2;
    for (const side of [-1, 1]) {
      const r = side * (24 + (j % 4) * 2);
      const a = along(d, r),
        b = along(d + 45, r);
      panel(a, b, -13, height, 0x836249, windows);
      panel(side < 0 ? a : b, side < 0 ? b : a, height - 9, height - 2, white, boards[2 + ((j + (side + 1)) % 4)]);
      for (const y of [height - 9.5, height - 1, 3.5]) rod(a(y), b(y), 0.21, j % 2 ? 0xffbf60 : 0xf34086);
    }
  }
  // Bellagio lake, warm architectural lighting and narrow jets in the water.
  for (let j = 0; j < 52; j++) {
    const u = j / 51,
      a = -1170 + 22 * Math.cos(u * tau),
      b = -417 + 205 * u,
      peak = 9 + 26 * Math.pow(Math.sin(5 * Math.PI * u), 4);
    rod(map(a, b, 0), map(a + 4, b, peak), 0.62, 0x9acbdd);
    rod(map(a + 2, b, 0), map(a + 5, b, peak * 0.69), 0.4, 0xffecc1);
  }
  for (let j = -4; j <= 4; j++) {
    const p = -1327 + 3 * j * j,
      q = -331 + 32 * j;
    tower(p, q, 42, 32, 0, 99 - 4 * Math.abs(j), 0xffd179, 4);
    block(p, q, 100 - 4 * Math.abs(j), 44, 34, 2, 0xffd281);
  }
  face(-1293, -278, -1293, -372, 81, 95, white, boards[3]);
  for (let i = -130; i < 43; i++) {
    const d = strip + i * 9;
    for (const r of [-3.1, 3.1]) {
      m.quad(at(d, r, 0.023), at(d + 3, r, 0.023), at(d + 3, r + 0.11, 0.023), at(d, r + 0.11, 0.023), 0xd8d7ca);
    }
  }
  wheel(m, map(-626, -856, 83), 79, 0.3, 0xff50ab);
}

// Narrow rim planes and spoke cables, centred on the mapped hub.
function wheel(m, [x, y, z], r, angle, color) {
  const pt = (u, v, w) => [x + Math.cos(angle) * u + Math.sin(angle) * w, y + v, z - Math.sin(angle) * u + Math.cos(angle) * w];
  const rim = (j, w, f = 1) => pt(r * f * Math.cos((tau * j) / 84), r * f * Math.sin((tau * j) / 84), w);
  const line = (a, b, s, c) => m.rod(a, b, s, c, 4);
  for (const side of [-1, 1]) {
    for (const k of [-1, 1]) line(pt(k * r * 0.43, -y, side * 19), pt(0, 0, side * 4), 1.25, 0xe3edf8);
    for (let j = 0; j < 84; j++) {
      line(rim(j, side * 1.7), rim(j + 1, side * 1.7), 0.49, j % 7 ? color : white);
      line(rim(j, side * 1.7), rim(j + 1, -side * 1.7), 0.16, 0xe3cdff);
      if (j % 3 === 0) {
        line(pt(0, 0, side * 3), rim(j, 0), 0.105, 0x91ade4);
        if (side > 0) continue;
        const p = rim(j, 0, 1.035);
        m.box(p, [4, 3.3, 7], 0x244070, [0, angle, 0]);
        m.box([p[0], p[1] + 1.57, p[2]], [4.2, 0.4, 7.1], j % 2 ? 0xb9fbff : color, [0, angle, 0]);
      }
    }
  }
  line(pt(0, 0, -6), pt(0, 0, 6), 2.6, white);
}

function singapore({m, map, at, site, face, panel, along, rod, block, tower, layout}) {
  const {bridge} = layout;
  // Anderson Bridge carries a row of white lattice portals. At the end
  // of the span the two lamp pylons frame the Fullerton facade.
  for (let j = 0; j <= 8; j++) {
    const d = bridge - 35 + j * 8.75;
    const arch = (i, offset = 0) => {
      const a = (Math.PI * i) / 16;
      return at(d, Math.cos(a) * (8.4 + offset), 3.5 + Math.sin(a) * (6.9 + offset));
    };
    for (let i = 0; i < 16; i++) {
      const a = arch(i),
        b = arch(i + 1),
        u = arch(i, 0.67),
        w = arch(i + 1, 0.67);
      rod(a, b, 0.132, 0xcad1db);
      rod(u, w, 0.108, white);
      rod(i % 2 ? a : u, i % 2 ? w : b, 0.079, 0xe3e5f2);
      if (i % 2 === 0) rod(a, u, 0.064, 0xf9efff);
    }
    for (const side of [-1, 1]) {
      const s = side * 8.4;
      rod(at(d, s, -1), at(d, s, 3.65), 0.32, white);
      if (j === 8) continue;
      const next = d + 8.75;
      rod(at(d, s, 3.5), at(next, s, 3.5), 0.32, 0xbebfcc);
      rod(at(d, s, 6), at(next, s, 6), 0.36, white);
      rod(at(d, s, 3.5), at(next, s, 6), 0.18, 0xe9e7f0);
      rod(at(d, s, 6), at(next, s, 3.5), 0.18, 0x9aa9ad);
      rod(at(d, s * 0.82, 7), at(next, s * 0.82, 7), 0.11, white);
      panel(along(side < 0 ? d : next, side * 7.39), along(side < 0 ? next : d, side * 7.39), 0.04, 1.1, white, boards[0]);
    }
    if (j === 1 || j === 7) panel(along(d, -5.8), along(d, 5.8), 6.05, 7.78, white, boards[0]);
  }
  for (const d of [bridge - 36, bridge + 36])
    for (const r of [-10, 10]) {
      for (const [y, w, h, c] of [
        [5, 2.7, 13, 0xe2dcd7],
        [10, 3.3, 0.5, white],
        [12, 4, 1.4, 0xc0b5af],
        [13, 4.5, 0.44, white],
      ]) {
        m.box(at(d, r, y), [w, h, w], c, [0, -0.67, 0]);
      }
      rod(at(d, r, 13), at(d, r, 15), 0.14, 0x565762);
      m.append(new m.T.SphereGeometry(0.64, 10, 8).translate(...at(d, r, 15)), 0xffecc6);
    }
  // The Fullerton, illuminated cornice, columned river frontage and windows.
  tower(-1238, 614, 104, 63, -2, 31, 0xffcdb1, 1, -0.52);
  for (let j = 0; j < 24; j++) {
    const x = -1266 + j * 3.68,
      z = 560 + j * 2.1;
    rod(map(x, z, 4), map(x, z, 28), 0.83, 0xffd9c8);
  }
  for (const y of [5, 26, 29]) rod(map(-1269, 559, y), map(-1179, 610, y), 0.97, 0xffffea);
  face(-1232, 577, -1262, 560, 22, 25, white, boards[3]);

  // Benjamin Sheares Bridge and adjoining elevated carriageway. Use the
  // mapped pier line, leaving an open span anywhere it crosses the circuit.
  for (const [x, z, u, w, height, width] of [
    [-292, 467, -279, 122, 23, 24],
    [-279, 122, -268, -4, 23, 24],
    [-268, -4, -222, -109, 23, 24],
    [-222, -109, -83, -218, 23, 24],
    [-83, -218, 151, -264, 23, 24],
    [-299, 422, -318, -40, 14, 13],
  ]) {
    const len = Math.hypot(u - x, w - z);
    const pt = (t, l, y) => map(x + t * (u - x) - ((w - z) * l) / len, z + t * (w - z) + ((u - x) * l) / len, y);
    for (const side of [-1, 1]) {
      const r = (side * width) / 2;
      m.quad(pt(0, 0, height), pt(1, 0, height), pt(1, r, height), pt(0, r, height), 0x504a47);
      m.quad(pt(0, r, height + 1), pt(1, r, height + 1), pt(1, r, height - 2), pt(0, r, height - 2), 0x968375);
      m.quad(pt(0, 0, height - 2), pt(1, 0, height - 2), pt(1, r, height - 2), pt(0, r, height - 2), 0x262439);
      rod(pt(0, r, height + 0.96), pt(1, r, height + 0.96), 0.13, 0xffc789);
      for (let j = 0; j < len - 9; j += 48) {
        const a = j / len;
        rod(pt(a, r, height + 1), pt(a, r, height + 6), 0.12, 0x928a7f);
        rod(pt(a, r, height + 6), pt(a, r * 0.66, height + 6), 0.24, 0xffe2a3);
        const [px, , pz] = pt(a, r * 0.6, 0);
        if (site.nearest(px, pz).dist < 17) continue;
        rod(pt(a, 0, -3), pt(a, r * 0.78, height - 2), 1.55, 0x8b8581);
        rod(pt(a, 0, -4), pt(a, 0, height - 2), 1.92, 0x636574);
      }
    }
  }
  // The financial district extends past the 425 m map crop.
  for (const [x, z, w, h] of [
    [-1330, 754, 62, 245],
    [-1421, 766, 66, 214],
    [-1350, 840, 59, 185],
    [-1210, 940, 54, 255],
    [-1282, 856, 45, 224],
    [-1150, 1140, 54, 209],
    [-972, 1242, 93, 230],
    [-880, 1186, 70, 187],
    [-1104, 1171, 72, 254],
  ]) {
    tower(x, z, w, 56, -6, h, 0xbddcfe, 6);
    block(x, z, h - 6, w + 1, 57, 1.8, 0x71c6ef);
  }
  // Marina Bay Sands is across the water, not aligned with the pit road.
  const u = (x, z, y) => map(-400 + 0.427 * x + 0.904 * z, 926 - 0.904 * x + 0.427 * z, y);
  for (const shift of [-106, 0, 106]) {
    const left = shift - 36,
      right = shift + 36;
    for (let j = 0; j < 12; j++) {
      const layer = (x, k, s) => u(x, s * 16 - 26 * Math.pow(1 - k / 12, 2), (193 * k) / 12);
      for (const s of [-1, 1]) {
        m.quad(layer(left, j + 1, s), layer(right, j + 1, s), layer(right, j, s), layer(left, j, s), 0xa6c7e4, windows);
        for (const a of [left, right]) rod(layer(a, j, s), layer(a, j + 1, s), 0.86, 0xffc494);
        m.quad(
          layer(shift + 36 * s, j + 1, -1),
          layer(shift + 36 * s, j + 1, 1),
          layer(shift + 36 * s, j, 1),
          layer(shift + 36 * s, j, -1),
          0xffad79,
          windows
        );
      }
    }
  }
  const deck = (j, h, s = 1) => {
    const angle = (j * tau) / 56;
    return u(15 + s * 177 * Math.cos(angle), s * 26 * Math.sin(angle), h + 9 * Math.pow(Math.cos(angle), 6));
  };
  for (let j = 0; j < 56; j++) {
    m.quad(deck(j, 205), deck(j + 1, 205), deck(j + 1, 193, 0.88), deck(j, 193, 0.88), 0x85746b);
    m.quad(deck(j, 205), deck(j + 1, 205), u(10, 0, 206), u(10, 0, 206), 0x465946);
    rod(deck(j, 205), deck(j + 1, 205), 1.31, 0xffdeab);
    rod(deck(j, 201), deck(j + 1, 201), 0.5, white);
  }
  // ArtScience Museum's flared, split roof and illuminated podium.
  for (let j = 0; j < 10; j++) {
    const petal = (i, s) => {
      const a = ((j + i) * tau) / 10;
      const r = 8 + 39 * s;
      return map(-546 + r * Math.cos(a), 622 + r * Math.sin(a), 7 + s * s * (28 + 13 * Math.sin(j * 2)));
    };
    for (let k = 0; k < 7; k++) {
      const a = k / 7,
        b = (k + 1) / 7;
      m.quad(petal(-0.44, a), petal(0.44, a), petal(0.44, b), petal(-0.44, b), k === 6 ? 0xf0d4fa : 0xbf9edf);
    }
  }
  wheel(m, map(-105, 258, 90), 75, -0.61, 0x97a5ff);
  face(-52, 307, -150, 302, 12, 21, white, boards[5]);
  // Suspended floodlight trusses and yellow edge paint on the home straight.
  for (let i = -23; i < 41; i++) {
    const d = i * 9,
      r = 6.2;
    m.quad(at(d, r - 1.25, 0.022), at(d + 9, r - 1.25, 0.022), at(d + 9, r, 0.022), at(d, r, 0.022), 0xffce30);
    if (i % 4 === 0) continue;
    for (const side of [-1, 1]) {
      const a = side * 7.18;
      rod(at(d, a, 10), at(d + 9, a, 10), 0.105, 0xb7bdc6);
      m.quad(at(d, a, 9.83), at(d + 3.4, a, 9.83), at(d + 3.4, a - side, 9.83), at(d, a - side, 9.83), white);
    }
  }
  for (const d of [-116, 138]) {
    panel(along(d, -10), along(d, 10), 6.11, 8.35, white, boards[1]);
    for (const r of [-10, 10]) rod(at(d, r, -2), at(d, r, 8.3), 0.18, 0xb5c6e4);
  }
}
