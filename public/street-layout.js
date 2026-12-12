// All anchors are in the corresponding pack's local east/south metres.
// Project onto the session once so start phase and lap length can vary.
import {nearestIndex} from './track3d.js';

export function streetLayout(track, site, id) {
  const mark = (x, z) => (nearestIndex(track.center, ...site.project(x, z)).index * track.length) / track.center.length;
  if (id === 22) return {casino: mark(5, -10), hairpin: mark(204, -92), portal: mark(252, -119), exit: mark(63, 181)};
  if (id === 61) return {bridge: mark(-1240, 492)};
  if (id === 152) return {sphere: mark(87, -1232), strip: mark(-1059, -290)};
  return null;
}

// Ignore only the massing replaced by a purpose-built model. Otherwise a
// cylindrical block of "hotel windows" covers the Sphere's whole display.
export function replacedBuilding(id, height, outline) {
  if (id !== 152 && id !== 61) return false;
  let x = 0,
    z = 0;
  for (let i = 0; i < outline.length; i += 2) {
    x += outline[i];
    z += outline[i + 1];
  }
  x *= 2 / outline.length;
  z *= 2 / outline.length;
  if (id === 61) return Math.hypot(x + 1227, z - 610) < 47 && height >= 20;
  return (Math.hypot(x + 77, z + 1262) < 45 && height > 90) || (x > -1030 && x < -740 && z > -360 && z < -163 && height > 70);
}

// Bake a longitudinal light profile into both road colour buffers once.
// Sector toggles must retain the same exposure. No per-frame point lights.
export function lightStreet(track, layout, colors) {
  if (!layout) return;
  const n = track.center.length;
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const pitch = (track.length / Math.ceil(track.length / 6)) * (layout.bridge !== undefined ? 4 : 5);
  for (let i = 0; i < n; i++) {
    const d = (i * track.length) / n;
    let r, g, b;
    if (layout.portal !== undefined) {
      const lit = clamp(Math.min(d - layout.portal, layout.exit - d) / 6);
      const shade = 1 - lit * (0.73 + 0.05 * Math.sin(d * 1.03));
      r = shade * (1 + 0.4 * lit);
      g = shade;
      b = shade * (1 - 0.17 * lit);
    } else {
      const lamp = 1.04 + 0.34 * Math.cos((d * 2 * Math.PI) / pitch);
      const sphere = clamp(1 - Math.abs(d - (layout.sphere ?? -1000)) / 315);
      const paris = clamp(1 - Math.abs(d - (layout.strip ?? -1000)) / 260);
      r = lamp + 0.28 * sphere + 0.37 * paris;
      g = lamp * 0.98;
      b = lamp + 0.25 * sphere;
    }
    for (const buffer of [colors.plain, colors.tinted])
      for (const j of [2 * i, 2 * i + 1]) {
        buffer.setXYZ(j, buffer.getX(j) * r, buffer.getY(j) * g, buffer.getZ(j) * b);
      }
  }
  colors.plain.needsUpdate = colors.tinted.needsUpdate = true;
}
