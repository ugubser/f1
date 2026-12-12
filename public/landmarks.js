// Original landmark silhouettes. Fixed landmarks use local map metres.
// Track structures use the timing lap and follow its recorded elevation.
import {station, atlas} from './monza.js';
const white = 0xfaf8f3,
  grey = 0xa3a9b1,
  dark = 0x223144,
  red = 0xd92134;
export function landmarks(m, track, site, v) {
  const T = m.T;
  const local = (x, z, h = 0) => {
    const [a, b] = site.project(x, z);
    return [a, site.ground(x, z) + h, b];
  };
  const at = (d, r, h = 0) => station(track, d, r, h);
  const offset = ([x, y, z], dx, dy, dz) => [x + dx, y + dy, z + dz];
  const block = (p, size, color, angle = 0) => m.box(p, size, color, [0, angle, 0]);
  const tube = (p, r, h, color, top = r) => m.append(new T.CylinderGeometry(top, r, h, 32).translate(...p), color);
  const dome = (p, r, color) => m.append(new T.SphereGeometry(1, 36, 22).scale(...r).translate(...p), color);
  function wheel(base, r, angle) {
    const pt = (x, y, z = 0) =>
      offset(base, x * Math.cos(angle) + z * Math.sin(angle), y, -x * Math.sin(angle) + z * Math.cos(angle));
    const h = r * 1.21,
      hub = pt(0, h);
    for (const side of [-1, 1]) for (const s of [-1, 1]) m.rod(pt(side * r * 0.53, -2, s * 4), hub, r * 0.032, white, 8);
    const rim = (i, radius = r) => pt(radius * Math.cos((i * Math.PI) / 20), h + radius * Math.sin((i * Math.PI) / 20));
    for (let j = 0; j < 40; j++) {
      m.rod(rim(j), rim(j + 1), 0.55, white);
      m.rod(rim(j, r * 0.92), rim(j + 1, r * 0.92), 0.25, v.accent);
      m.rod(hub, rim(j), 0.13, white, 5);
      if (j % 2 === 0) {
        block(rim(j), [r * 0.11, r * 0.115, r * 0.09], j % 4 ? red : white, angle);
        block(offset(rim(j), 0, 0.15, 0), [r * 0.115, r * 0.053, r * 0.093], dark, angle);
      }
    }
    dome(hub, [2.9, 2.9, 2.9], v.accent);
  }
  function circularTower(p, r, h, levels) {
    const pos = (y) => offset(p, 0, y, 0);
    tube(pos(h * 0.45 - 2), r * 0.52, h * 0.9 + 4, grey);
    for (let i = 0; i < levels; i++) {
      const y = h - i * 4.9;
      tube(pos(y), r, 4.7, 0x405f79);
      tube(pos(y + 2.3), r * 1.11, 0.71, white);
      tube(pos(y - 2), r * 1.05, 0.51, v.accent);
    }
    tube(pos(h + 6), r * 1.18, 7, white, 0.7);
    m.rod(pos(h + 4), pos(h + 22), 0.19, grey);
  }
  function bowl(p, rx, rz, h, angle) {
    const pt = (i, s, y) => offset(p, Math.sin((i * Math.PI) / 24) * rx * s, y, Math.cos((i * Math.PI) / 24) * rz * s);
    for (let i = 0; i < 48; i++) {
      const a = i + angle;
      m.quad(pt(a, 1, h), pt(a + 1, 1, h), pt(a + 1, 1, -7), pt(a, 1, -7), grey, atlas.glass);
      m.quad(pt(a, 1, h), pt(a + 1, 1, h), pt(a + 1, 0.69, 2), pt(a, 0.69, 2), white, atlas.crowd);
      m.quad(pt(a, 1.04, h + 1), pt(a + 1, 1.04, h + 1), pt(a + 1, 0.83, h + 1), pt(a, 0.83, h + 1), white);
    }
  }
  function yacht(a, b, l, angle) {
    const [x, z] = site.project(a, b);
    if (site.nearest(x, z).dist < l * 0.68) return;
    const dx = Math.cos(angle) * l,
      dz = -Math.sin(angle) * l;
    const p = (u, h, t = 0) => [x + u * dx - t * dz, l * h - 0.24, z + u * dz + t * dx];
    const hull = [
      [-0.5, 0.111],
      [-0.18, 0.124],
      [0.26, 0.109],
      [0.42, 0.065],
      [0.52, 0],
    ];
    for (const side of [-1, 1])
      for (let i = 1; i < hull.length; i++) {
        const [s, w] = hull[i - 1],
          [t, r] = hull[i];
        const a = p(s, 0.085, w * side),
          b = p(t, 0.085, r * side);
        m.quad(a, b, p(t, -0.02, r * side * 0.76), p(s, -0.02, w * side * 0.76), white);
        m.quad(a, b, p(t, 0.085), p(s, 0.085), 0xcaa27e);
        m.quad(
          p(s, 0.041, w * side * 0.96),
          p(t, 0.041, r * side * 0.96),
          p(t, 0.026, r * side * 0.94),
          p(s, 0.026, w * side * 0.94),
          dark
        );
      }
    block(p(-0.48, 0.045), [l * 0.03, l * 0.09, l * 0.22], white, angle);
    for (let j = 0; j < 3; j++) {
      const h = 0.088 + j * 0.055,
        w = 0.102 - j * 0.012,
        s = -0.39 + j * 0.08,
        t = 0.33 - j * 0.086;
      for (const side of [-1, 1]) {
        const r = side * w;
        m.quad(p(s, h, r), p(t, h, r), p(t - 0.039, h + 0.047, r), p(s + 0.038, h + 0.047, r), 0x214457);
        for (let k = 0; k < 4; k++) {
          const u = s + ((t - s) * k) / 4;
          m.quad(
            p(u, h, r * 1.01),
            p(u + 0.013, h, r * 1.01),
            p(u + 0.05, h + 0.05, r * 1.01),
            p(u + 0.038, h + 0.05, r * 1.01),
            white
          );
        }
      }
      block(p((s + t) / 2, h + 0.05), [l * (t - s + 0.04), 0.014 * l, 2.18 * w * l], white, angle);
      block(p(s + 0.025, h + 0.022), [0.03 * l, 0.045 * l, 2 * w * l], dark, angle);
    }
    m.rod(p(-0.06, 0.22), p(-0.105, 0.39), 0.19, white, 5);
    m.rod(p(-0.08, 0.32, -0.065), p(-0.08, 0.32, 0.065), 0.13, grey, 4);
    for (const side of [-1, 1])
      m.append(new T.IcosahedronGeometry(l * 0.024, 0).translate(...p(-0.08, 0.28, side * 0.037)), white);
    // Stern flag and bathing platform.
    block(p(-0.505, 0.024), [l * 0.06, 0.18, l * 0.19], 0xb48d65, angle);
    m.rod(p(-0.48, 0.07), p(-0.48, 0.17), 0.053, grey, 4);
    m.quad(p(-0.48, 0.17), p(-0.55, 0.164), p(-0.55, 0.126), p(-0.48, 0.13), red);
  }
  function palms(start, end, side) {
    for (let d = start; d < end; d += 23) {
      const p = at(d, side, 10 + Math.sin(d) * 2);
      if (site.nearest(p[0], p[2]).dist < 10) continue;
      m.rod(at(d, side, -6), p, 0.28, 0x78563b);
      for (let j = 0; j < 9; j++) {
        const t = j * 2.4,
          tip = offset(p, 4.8 * Math.sin(t), (j % 3) - 2, 4.8 * Math.cos(t));
        const mid = (x) => offset(p, 2.6 * Math.sin(t) + x * Math.cos(t), 1.3, 2.6 * Math.cos(t) - x * Math.sin(t));
        m.quad(p, mid(0.66), tip, mid(-0.66), j % 2 ? 0x348147 : 0x5a9238);
      }
    }
  }
  switch (v.id) {
    case 22: {
      // Stern-to berths at the north quay, Tabac and the two piers.
      for (let j = 0; j < 19; j++) yacht(-350 + j * 13, 324 - j * 1.65, 42 - (j % 4) * 3, -1.52);
      for (let j = 0; j < 8; j++) yacht(-388 + j * 0.6, 337 + j * 12, 35 + (j % 3) * 3, 0.08);
      for (let j = 0; j < 15; j++) yacht(-301 + j * 1.3, 454 + j * 13, 42 - (j % 5) * 3, 0.1);
      for (let j = 0; j < 11; j++) yacht(-190, 493 + j * 15, 49 - (j % 4) * 4, Math.PI);
      break;
    }
    case 152:
      palms(3930, 4920, -18);
      palms(4140, 4930, 17);
      break;
    case 46:
      wheel(local(-210, -350), 39, 0.18);
      break;
    case 9: {
      const p = local(305, -380);
      for (let i = 0; i < 12; i++) {
        const point = (x, y) => offset(p, x, y, i * 0.65);
        m.rod(point(40, -3), point(0, 56), 0.33, red);
        m.rod(point(0, 56), point(0, 74), 0.33, red);
        m.rod(point(0, 74), point(-14, 76), 0.33, red);
      }
      block(offset(p, -4, 32, 4), [5, 72, 7], white);
      block(offset(p, -6, 69, 4), [18, 4, 14], dark);
      break;
    }
    case 63:
      circularTower(at(100, 72), 14, 42, 8);
      palms(420, 820, 30);
      break;
    case 6:
      circularTower(local(-228, -63), 7, 23, 3);
      break;
    case 70: {
      const p = local(62, 285);
      for (let i = -8; i <= 8; i++) {
        const arc = (j) =>
          offset(p, i * 5, 20 + 23 * Math.sin((j * Math.PI) / 18) - 0.088 * i * i, 32 * Math.cos((j * Math.PI) / 18));
        for (let j = 0; j < 18; j++) {
          m.rod(arc(j), arc(j + 1), 0.37, (i + j) % 2 ? 0xcc59fc : 0x537ae4, 5);
          if (i < 8) m.rod(arc(j), offset(arc(j + 1), 5, 0, 0), 0.21, white, 4);
        }
      }
      palms(500, 920, 29);
      break;
    }
    case 151:
      bowl(local(-148, 132), 137, 101, 51, 0);
      palms(1700, 2200, -26);
      break;
    case 10:
      bowl(local(-298, -1076), 80, 49, 12, 0);
      break;
    case 23: {
      const p = local(-639, -1367, 26);
      const geo = new T.IcosahedronGeometry(37, 3),
        edges = new T.WireframeGeometry(geo);
      const arr = edges.attributes.position;
      for (let i = 0; i < arr.count; i += 2) {
        const pt = (j) => offset(p, arr.getX(j), arr.getY(j), arr.getZ(j));
        m.rod(pt(i), pt(i + 1), 0.24, grey, 4);
      }
      edges.dispose();
      geo.dispose();
      break;
    }
    case 144: {
      const p = local(-1358, 727, 12);
      tube(p, 10, 32, 0xb79367);
      for (let i = 0; i < 16; i++) block(offset(p, 9 * Math.sin(i * 0.393), 16, 9 * Math.cos(i * 0.393)), [2, 2, 2], 0xcfb48c);
      break;
    }
    case 19: {
      const p = local(-118, -389, 14);
      const r = new T.TorusGeometry(13, 0.77, 8, 48);
      m.append(r.translate(...p), grey);
      dome(p, [6, 3, 2], 0x635044);
      dome(offset(p, 5, 3, 0), [2.7, 2.4, 2.5], 0x635044);
      for (const s of [-1, 1]) {
        m.rod(offset(p, 6, 4, s), offset(p, 8, 7, 4 * s), 0.45, 0x68564a);
        m.rod(offset(p, -3, 0, s), offset(p, -8, -6, s * 2), 0.73, 0x654d3b);
        m.rod(offset(p, 4, 0, s), offset(p, 10, -2, s * 2), 0.65, 0x654d3b);
      }
      break;
    }
    case 49:
    case 12:
    case 2:
    case 4:
    case 15:
    case 153: {
      // Scalloped canopies at Shanghai and Sepang. Angular pit roofs elsewhere.
      for (let i = -4; i <= 8; i++) {
        const d = i * 23,
          side = v.id === 12 ? -1 : 1;
        if (v.id === 49 || v.id === 12) {
          const p = at(d, side * 42, 21);
          tube(p, 2, 5, white, 15);
          tube(offset(p, 0, -11, 0), 0.75, 21, grey);
        } else {
          const top = (x, z) => at(d + x, side * z, 17 + (x === 0 ? 0 : 4) + Math.sin(i * 1.4) * 3);
          m.quad(top(0, 26), top(23, 26), top(23, 47), top(0, 47), i % 2 ? grey : white);
          m.rod(at(d, side * 43, -3), top(0, 43), 0.5, grey);
        }
      }
      break;
    }
    case 149:
      palms(10, 420, -21);
      palms(2410, 2830, 18);
      break;
    case 150:
      palms(0, 400, -35);
      break;
    case 55:
      for (let d = 800; d < 1800; d += 120) {
        const p = at(d, 95, -4);
        if (site.nearest(p[0], p[2], 4).dist > 70) dome(p, [60, 15, 56], 0xcdb781);
      }
      break;
    case 39:
    case 7:
    case 65:
    case 14:
      // These venues use the local stadium stands, forest and terrain.
      break;
  }
}
