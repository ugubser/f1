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
    const [x, z] = site.project(a, b),
      p = [x, -0.1, z];
    if (site.nearest(x, z).dist < l * 0.7) return;
    const pos = (d, y) => offset(p, d * Math.cos(angle), y, -d * Math.sin(angle));
    block(pos(0, 1), [l, l * 0.09, l * 0.25], white, angle);
    block(pos(0, l * 0.075), [l * 0.88, 0.6, l * 0.257], dark, angle);
    for (let j = 0; j < 3; j++) {
      block(pos(-l * 0.08, l * (0.11 + j * 0.065)), [l * (0.73 - j * 0.17), l * 0.053, l * 0.202], white, angle);
      block(pos(-l * 0.08, l * (0.127 + j * 0.065)), [l * (0.74 - j * 0.17), l * 0.02, l * 0.21], 0x28526a, angle);
    }
    m.rod(pos(-3, 2), pos(-3, l * 0.51), 0.14, white);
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
      // Port Hercule, the tunnel's gallery and its line of ceiling lights.
      for (let i = 0; i < 12; i++) yacht(-353 + i * 21, 371 - i * 4, 34 - (i % 4) * 3, 1.32);
      for (let i = 0; i < 12; i++) yacht(-332, 424 + i * 22, 32 + (i % 3) * 4, 0.11);
      for (let d = 1430; d < 1900; d += 9) {
        const p = (u, z, h) => at(d + u, z, h);
        m.quad(p(0, -8, 6.7), p(9, -8, 6.7), p(9, 8, 6.7), p(0, 8, 6.7), 0x45464a);
        m.quad(p(0, 7, 6.7), p(9, 7, 6.7), p(9, 7, -1), p(0, 7, -1), 0x868380);
        m.quad(p(0, -7, 6.7), p(1, -7, 6.7), p(1, -7, -1), p(0, -7, -1), grey);
        for (const z of [-4, 4]) m.quad(p(0, z, 6.55), p(7, z, 6.55), p(7, z + 0.34, 6.55), p(0, z + 0.34, 6.55), 0xfff7df);
      }
      break;
    }
    case 152: {
      const p = local(-78, -1263, 48);
      dome(p, [78, 70, 78], 0xee7f23);
      for (const dx of [-24, 24]) {
        dome(offset(p, dx, 10, 69), [11, 16, 9], white);
        dome(offset(p, dx, 10, 75), [6, 10, 6], dark);
      }
      const q = local(-986, -283);
      for (const a of [-1, 1]) for (const b of [-1, 1]) m.rod(offset(q, a * 27, 0, b * 27), offset(q, 0, 141, 0), 3.5, 0xb88749);
      for (const h of [24, 61, 119]) block(offset(q, 0, h, 0), [65 - h * 0.44, 5, 65 - h * 0.44], 0xebbb64);
      break;
    }
    case 46:
      wheel(local(-210, -350), 39, 0.18);
      break;
    case 61:
      wheel(local(-140, 191), 69, 1.05);
      for (let i = 0; i < 3; i++) block(local(-930 + 120 * i, 1130, 86), [76, 195, 42], 0x5379a2, 0.1);
      dome(local(-810, 1130, 190), [212, 13, 51], 0xc3c6d2);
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
