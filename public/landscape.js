// Site meshes share one atlas and draw call. Points in a venue pack are
// metres east and south. The fitted transform never changes the track.
import {replacedBuilding} from './street-layout.js';
import {MeshBatch} from './mesh-batch.js';
import {atlas} from './monza.js';
export class Landscape extends MeshBatch {
  constructor(T) {
    super(T, 2048, 1024, [1812, 882]);
  }
  // Four corners, starting at the upper left of a texture. Avoid constructing
  // a separate Three geometry for every wall, fence panel and tree.
  quad(a, b, c, d, color, region = this.white) {
    const [x, y, w = 0, h = 0] = region,
      i = this.positions.length / 3;
    const t = this.color.set(color);
    this.positions.push(...a, ...b, ...c, ...d);
    const u = x / 2048,
      v = 1 - y / 1024,
      r = (x + w) / 2048,
      s = 1 - (y + h) / 1024;
    this.uv.push(u, v, r, v, r, s, u, s);
    for (let j = 0; j < 4; j++) this.colors.push(t.r, t.g, t.b);
    this.indices.push(i, i + 3, i + 1, i + 1, i + 3, i + 2);
  }
  geometry() {
    const g = super.geometry();
    g.deleteAttribute('normal');
    g.computeVertexNormals();
    return g;
  }
}
const mix = (a, b, t) => a + (b - a) * t;
export function surroundings(batch, track, data, fit, v, random) {
  const {T} = batch,
    project = fit.project,
    spots = new Map(),
    cell = 24;
  const key = (x, z) => x * 65536 + z;
  for (const [x, y, z] of [...track.center, ...(track.pit?.center || [])]) {
    const k = key(Math.floor(x / cell), Math.floor(z / cell));
    if (!spots.has(k)) spots.set(k, []);
    spots.get(k).push([x, y, z]);
  }
  // Near the road, recorded elevations override the coarser height map.
  function nearest(x, z, r = 1) {
    const i = Math.floor(x / cell),
      j = Math.floor(z / cell);
    let d = Infinity,
      h = track.groundY;
    for (let a = i - r; a <= i + r; a++)
      for (let b = j - r; b <= j + r; b++) {
        const group = spots.get(key(a, b));
        if (!group) continue;
        for (const [px, py, pz] of group) {
          const q = (px - x) ** 2 + (pz - z) ** 2;
          if (q < d) {
            d = q;
            h = py;
          }
        }
      }
    return {dist: Math.sqrt(d), height: h};
  }
  const {terrain} = data,
    ox = terrain[0],
    oz = terrain[1],
    size = 81;
  const read = (i, j) => terrain[2 + size * Math.min(80, Math.max(0, j)) + Math.min(80, Math.max(0, i))];
  const raw = (x, z) => {
    x = (x - ox) / 64;
    z = (z - oz) / 64;
    const i = Math.floor(x),
      j = Math.floor(z);
    return mix(mix(read(i, j), read(i + 1, j), x - i), mix(read(i, j + 1), read(i + 1, j + 1), x - i), z - j);
  };
  const baseline = [];
  for (let j = 0; j < data.route.length; j += 2) {
    const x = data.route[j],
      z = data.route[j + 1];
    baseline.push(raw(x, z) - nearest(...project(x, z), 2).height);
  }
  baseline.sort((a, b) => a - b);
  const datum = baseline[Math.floor(baseline.length / 2)];
  const land = {
    forest: 0x57703e,
    park: 0x80915a,
    dunes: 0xcdbb91,
    sand: 0xd3b784,
    coast: 0x98978a,
    city: 0x797a78,
    dry: 0xa79e65,
    tropical: 0x709151,
  }[v.land];
  function floor(x, z) {
    const [a, b] = project(x, z),
      n = nearest(a, b, 4),
      h = raw(x, z) - datum;
    const blend = Math.max(0, Math.min(1, (n.dist - 18) / 70));
    return [a, mix(n.height - 0.6, h, blend), b];
  }
  const grid = [];
  for (let i = 0; i < size; i++)
    for (let j = 0; j < size; j++) {
      const x = ox + j * 64,
        z = oz + i * 64;
      const p = floor(x, z);
      // A triangle covering a road must never stick up through it. Constrain
      // all four vertices to the lowest sample within the cell.
      const ix = Math.floor(p[0] / cell),
        iz = Math.floor(p[2] / cell);
      for (let a = ix - 4; a <= ix + 4; a++)
        for (let b = iz - 4; b <= iz + 4; b++) {
          const rows = spots.get(key(a, b));
          if (rows)
            for (const q of rows) if (Math.abs(p[0] - q[0]) < 76 && Math.abs(p[2] - q[2]) < 76) p[1] = Math.min(p[1], q[1] - 0.7);
        }
      grid.push(p);
    }
  // Interpolate the height of the actual ground mesh below local structures.
  function ground(x, z) {
    const u = Math.max(0, Math.min(79.999, (x - ox) / 64)),
      w = Math.max(0, Math.min(79.999, (z - oz) / 64));
    const j = Math.floor(u),
      i = Math.floor(w),
      k = i * size + j;
    const a = u - j,
      b = w - i;
    return a + b <= 1
      ? grid[k][1] * (1 - a - b) + grid[k + 1][1] * a + grid[k + size][1] * b
      : grid[k + size + 1][1] * (a + b - 1) + grid[k + 1][1] * (1 - b) + grid[k + size][1] * (1 - a);
  }
  function ring(coords) {
    const result = [];
    for (let i = 0; i < coords.length; i += 2) result.push(new T.Vector2(...project(coords[i], coords[i + 1])));
    return result;
  }
  function surface(rings, y, col, region) {
    const triangles = T.ShapeUtils.triangulateShape(rings[0], rings.slice(1)),
      points = rings.flat();
    const start = batch.positions.length / 3,
      t = batch.color.set(col);
    for (const p of points) {
      batch.positions.push(p.x, y, p.y);
      batch.colors.push(t.r, t.g, t.b);
      if (region) {
        const [x, z, w, h] = region;
        batch.uv.push(
          (x + w * Math.max(0, Math.min(1, 0.5 + (p.x - track.bounds.cx) / 5600))) / 2048,
          1 - (z + h * Math.max(0, Math.min(1, 0.5 + (p.y - track.bounds.cz) / 5600))) / 1024
        );
      } else batch.uv.push(1812 / 2048, 1 - 882 / 1024);
    }
    for (const [a, b, c] of triangles) batch.indices.push(start + a, start + c, start + b);
  }
  for (const polygon of data.water) {
    const heights = [],
      outer = polygon[0];
    for (let i = 0; i < outer.length; i += 2) heights.push(ground(outer[i], outer[i + 1]));
    heights.sort((a, b) => a - b);
    const level = Math.min(track.groundY - 0.12, heights[Math.floor(heights.length * 0.65)] + 0.7);
    const rings = polygon.map(ring);
    // Keep large lakes and harbour basins above their local terrain. Sink
    // the terrain inside the shoreline alone, preserving islands and piers.
    const loops = polygon;
    function inside(x, z) {
      let cover = false;
      for (const loop of loops)
        for (let i = 0, j = loop.length - 2; i < loop.length; j = i, i += 2) {
          if (
            loop[i + 1] > z !== loop[j + 1] > z &&
            x < ((loop[j] - loop[i]) * (z - loop[i + 1])) / (loop[j + 1] - loop[i + 1]) + loop[i]
          )
            cover = !cover;
        }
      return cover;
    }
    const xs = outer.filter((_, i) => !(i % 2)),
      zs = outer.filter((_, i) => i % 2);
    const minX = Math.min(...xs),
      minZ = Math.min(...zs),
      maxX = Math.max(...xs),
      maxZ = Math.max(...zs);
    for (let j = 0; j < size; j++)
      for (let i = 0; i < size; i++) {
        const x = ox + i * 64,
          z = oz + j * 64;
        if (x < minX - 40 || x > maxX + 40 || z < minZ - 40 || z > maxZ + 40 || !inside(x, z)) continue;
        const index = j * size + i;
        grid[index][1] = Math.min(grid[index][1], level - 1);
      }
    const city = [22, 61, 152].includes(v.id);
    surface(rings, level, city ? (v.id === 22 ? 0x257896 : 0x122b41) : 0x288ba3, city ? atlas.water : null);
  }
  // Build the terrain after the shoreline has adjusted its heights.
  for (let j = 1; j < size; j++)
    for (let i = 1; i < size; i++) {
      const k = j * size + i;
      batch.quad(
        grid[k - size - 1],
        grid[k - size],
        grid[k],
        grid[k - 1],
        v.id === 152 || v.id === 61 ? 0x333341 : land,
        atlas.ground
      );
    }
  for (const [width, points] of data.roads) {
    for (let i = 2; i < points.length; i += 2) {
      const ax = points[i - 2],
        az = points[i - 1],
        bx = points[i],
        bz = points[i + 1];
      const [x, z] = project(ax, az),
        [u, w] = project(bx, bz);
      const scale = width / 2 / (Math.hypot(x - u, z - w) || 1),
        dx = (w - z) * scale,
        dz = (x - u) * scale;
      const a = ground(ax, az) + 0.08,
        b = ground(bx, bz) + 0.08;
      // Long access-road segments can cross the lap even when both ends
      // are distant. Test the full strip before emitting its geometry.
      const steps = Math.ceil(Math.hypot(u - x, w - z) / 5) || 1;
      let clear = true;
      for (let j = 0; j <= steps; j++) {
        if (nearest(mix(x, u, j / steps), mix(z, w, j / steps)).dist < width / 2 + 9) {
          clear = false;
          break;
        }
      }
      if (!clear) continue;
      batch.quad([x - dx, a, z - dz], [x + dx, a, z + dz], [u + dx, b, w + dz], [u - dx, b, w - dz], 0x646669);
    }
  }
  let buildings = 0;
  for (const [height, outline] of data.buildings) {
    if (replacedBuilding(v.id, height, outline)) continue;
    const r = ring(outline);
    if (r.length < 3) continue;
    let min = Infinity,
      max = -Infinity,
      clear = true;
    for (let i = 0; i < r.length; i++) {
      const a = r[i],
        b = r[(i + 1) % r.length],
        y = ground(outline[i * 2], outline[i * 2 + 1]);
      min = Math.min(min, y);
      max = Math.max(max, y);
      const n = Math.ceil(a.distanceTo(b) / 9) || 1;
      for (let j = 0; j < n; j++)
        if (nearest(mix(a.x, b.x, j / n), mix(a.y, b.y, j / n)).dist < (v.street ? 11 : 21)) {
          clear = false;
          break;
        }
      if (!clear) break;
    }
    if (!clear) continue;
    buildings++;
    const h = Math.min(230, height),
      top = max + h;
    const color =
      v.id === 61 || v.id === 152
        ? [0x889dc5, 0xd4c6b6, 0x949dce, 0xd3bbc1, 0xd9d5ce][Math.floor(random() * 5)]
        : [0xf4efde, 0xd9dbd9, 0xc7d5df, 0xf5d7b9, 0xf0efeb][Math.floor(random() * 5)];
    for (let i = 0; i < r.length; i++) {
      const a = r[i],
        b = r[(i + 1) % r.length];
      const levels = Math.min(9, Math.ceil(h / 21)),
        cols = Math.min(6, Math.ceil(a.distanceTo(b) / 29) || 1);
      for (let j = 0; j < levels; j++)
        for (let k = 0; k < cols; k++) {
          const p = (u, n) => [mix(a.x, b.x, u / cols), mix(min - 1, top, n / levels), mix(a.y, b.y, u / cols)];
          batch.quad(p(k, j + 1), p(k + 1, j + 1), p(k + 1, j), p(k, j), color, v.light === 'day' ? atlas.facade : atlas.lit);
        }
    }
    surface([r], top, 0xb6b5b2);
  }
  let trees = 0;
  for (let i = 0; i < data.trees.length; i += 2) {
    const a = data.trees[i],
      b = data.trees[i + 1],
      [x, z] = project(a, b),
      near = nearest(x, z, 2);
    if (near.dist < (v.street ? 14 : 31)) continue;
    const y = ground(a, b),
      h = (v.land === 'forest' ? 14 : 8) + random() * 12;
    const tex = random() < 0.5 ? atlas.tree : atlas.oak;
    for (let j = 0; j < 2; j++) {
      const dx = j ? h * 0.39 : 0,
        dz = j ? 0 : h * 0.39;
      batch.quad(
        [x - dx, y + h, z - dz],
        [x + dx, y + h, z + dz],
        [x + dx, y - 1, z + dz],
        [x - dx, y - 1, z - dz],
        0xffffff,
        tex
      );
    }
    trees++;
  }
  return {nearest, ground, project, buildings, trees};
}
