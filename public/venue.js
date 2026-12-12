// Venue identity, approximate race lighting, landscape and signature colours.
// Only replay scenes opt in. Keep unknown years and mismatched layouts neutral.
const venues = [
  [2, 'Silverstone', 'park', 0x175e54, 0x1375a0],
  [4, 'Hungaroring', 'park', 0x007843, 0xb2222b],
  [6, 'Imola', 'park', 0x008253, 0xd51221],
  [7, 'Spa-Francorchamps', 'forest', 0xe62d26, 0xe8c734],
  [9, 'Austin', 'dry', 0xd9332d, 0x214991],
  [10, 'Melbourne', 'park', 0x007961, 0x126ace],
  [12, 'Kuala Lumpur', 'tropical', 0x00786c, 0xfed23a],
  [14, 'Interlagos', 'park', 0x16774b, 0xfbd732],
  [15, 'Catalunya', 'dry', 0xc62927, 0xf5cc2d],
  [19, 'Spielberg', 'forest', 0xd42126, 0x2256a8],
  [22, 'Monte Carlo', 'coast', 0xc72232, 0xe8e6d9],
  [23, 'Montreal', 'forest', 0xcd1835, 0x3674bb],
  [39, 'Monza', 'forest', 0x168958, 0xc1242e],
  [46, 'Suzuka', 'park', 0xbf162a, 0x309858],
  [49, 'Shanghai', 'park', 0xc4332c, 0x2960ab],
  [55, 'Zandvoort', 'dunes', 0xff7023, 0x3574a4],
  [61, 'Singapore', 'city', 0x2545b1, 0xff4936, 'night'],
  [63, 'Sakhir', 'sand', 0xde273c, 0xe8d7b8, 'night'],
  [65, 'Mexico City', 'park', 0x0b804b, 0xc13233],
  [70, 'Yas Marina Circuit', 'sand', 0x16bac0, 0x2369bc, 'dusk'],
  [144, 'Baku', 'city', 0x145ca8, 0xc32968],
  [149, 'Jeddah', 'coast', 0x02b398, 0x6429a8, 'night'],
  [150, 'Lusail', 'sand', 0x8a1946, 0x1bd9ce, 'night'],
  [151, 'Miami', 'tropical', 0x00cdbd, 0xf94790],
  [152, 'Las Vegas', 'city', 0xde1343, 0x5f35c8, 'night'],
  [153, 'Madring', 'dry', 0xe43437, 0x184bb6],
];
export const circuits = venues.map(([id, name, land, accent, trim, light = 'day']) => ({
  id,
  name,
  land,
  accent,
  trim,
  light,
  street: [22, 61, 144, 149, 152].includes(id),
  width: id === 22 ? 10.5 : [61, 144, 149, 152].includes(id) ? 11.5 : [9, 49, 63, 150].includes(id) ? 14 : 12,
}));
export function venueFor(state) {
  if (state?.source !== 'history') return null;
  const year = new Date(state.session?.start).getUTCFullYear();
  return year >= 2023 && year <= 2026 ? (circuits.find((v) => v.name === state.session.circuit) ?? null) : null;
}

// Fit two closed polylines by equal arc length. Solve the planar similarity
// transform for each possible start phase and both digitisation directions.
// Only the scenery moves. No GPS conversion is applied to replay samples.
function sample(line, n) {
  const dist = [0];
  for (let i = 0; i < line.length; i++) {
    const [x, z] = line[i],
      [a, b] = line[(i + 1) % line.length];
    dist.push(dist[i] + Math.hypot(a - x, b - z));
  }
  const points = [];
  let cx = 0,
    cz = 0,
    j = 0;
  for (let i = 0; i < n; i++) {
    const d = (i * dist.at(-1)) / n;
    while (j < line.length - 1 && d > dist[j + 1]) j++;
    const f = (d - dist[j]) / (dist[j + 1] - dist[j] || 1);
    const [x, z] = line[j],
      [a, b] = line[(j + 1) % line.length];
    const p = [x + f * (a - x), z + f * (b - z)];
    cx += p[0] / n;
    cz += p[1] / n;
    points.push(p);
  }
  for (const p of points) {
    p[0] -= cx;
    p[1] -= cz;
  }
  return {cx, cz, points, length: dist.at(-1)};
}
export function alignVenue(track, route) {
  const n = 384,
    line = [];
  for (let i = 0; i < route.length; i += 2) line.push([route[i], route[i + 1]]);
  if (line.length < 3 || track.center.length < 3) return null;
  const a = sample(line, n),
    b = sample(
      track.center.map(([x, , z]) => [x, z]),
      n
    );
  if (!a.length || Math.abs(a.length - b.length) > a.length * 0.055) return null;
  let norm = 0,
    total = 0;
  for (const [x, z] of a.points) norm += x * x + z * z;
  for (const [x, z] of b.points) total += x * x + z * z;
  let best = 0,
    c,
    s;
  for (const dir of [1, -1])
    for (let offset = 0; offset < n; offset++) {
      let dot = 0,
        cross = 0;
      for (let i = 0; i < n; i++) {
        const u = a.points[i],
          v = b.points[(n + offset + i * dir) % n];
        dot += u[0] * v[0] + u[1] * v[1];
        cross += u[0] * v[1] - u[1] * v[0];
      }
      const value = dot * dot + cross * cross;
      if (value > best) {
        best = value;
        c = dot / norm;
        s = cross / norm;
      }
    }
  const error = Math.sqrt(Math.max(0, (total - best / norm) / n));
  if (!Number.isFinite(error) || error > 28 || Math.abs(Math.hypot(c, s) - 1) > 0.035) return null;
  return {
    error,
    project(x, z) {
      x -= a.cx;
      z -= a.cz;
      return [b.cx + c * x - s * z, b.cz + s * x + c * z];
    },
  };
}
