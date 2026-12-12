import {mapTransform, mapProject, mapUnproject} from './camera-grid.js';
import {node} from './format.js';

// Map and camera placement share a projection of the current reference lap.
export function createTrackMap({ui, motion, patch}) {
  const ctx = ui.map.getContext('2d'),
    dots2d = new Map();
  let markerKey = '';
  let mapView = null,
    mapViewKey = null;
  const mapToSession = (clientX, clientY) => {
    if (!mapView) return null;
    const box = ui.map.getBoundingClientRect();
    return mapUnproject(mapView, clientX - box.left, clientY - box.top);
  };

  function clear() {
    mapView = null;
    mapViewKey = null;
    dots2d.clear();
    markerKey = '';
    ui['turn-markers'].replaceChildren();
    ui['turn-directory'].replaceChildren();
  }
  function stroke(points, project, color, width, close = false) {
    ctx.beginPath();
    points.forEach((p, i) => {
      const [x, y] = project(p[1], p[2]);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    });
    if (close) ctx.closePath();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
  }
  function markers(state, geometry, project, w, h) {
    const settings = state.settings,
      key = JSON.stringify([state.geometryRevision, w, h, settings.overlays, settings.selectedTurn]);
    if (key === markerKey) return;
    markerKey = key;
    ui['turn-markers'].replaceChildren();
    ui['turn-directory'].replaceChildren();
    if (!settings.overlays.turns) return;
    const placed = [];
    for (const corner of geometry.corners) {
      const [x, y] = project(corner.x, corner.y),
        angle = (corner.angle * Math.PI) / 180;
      let lx = Math.max(18, Math.min(w - 18, x + Math.cos(angle) * 28)),
        ly = Math.max(18, Math.min(h - 48, y - Math.sin(angle) * 28));
      for (let i = 0; i < 12 && placed.some((p) => Math.hypot(p[0] - lx, p[1] - ly) < 27); i++)
        ly = Math.max(18, Math.min(h - 48, ly + (i % 2 ? -1 : 1) * (30 + i * 4)));
      placed.push([lx, ly]);
      const button = node('button', 'turn-marker' + (settings.overlays.names ? ' named' : ''), corner.id);
      button.style.left = lx + 'px';
      button.style.top = ly + 'px';
      button.title = `Turn ${corner.id} · ${corner.name || 'Name not supplied'}`;
      button.setAttribute('aria-pressed', String(settings.selectedTurn === corner.id));
      button.onclick = () => patch({selectedTurn: corner.id});
      if (corner.name) {
        button.append(node('span', 'turn-name', corner.name));
        if (lx > w * 0.55) button.classList.add('label-left');
      }
      ui['turn-markers'].append(button);
      const entry = node('button', 'turn-entry');
      entry.setAttribute('aria-pressed', String(settings.selectedTurn === corner.id));
      entry.append(node('b', '', `T${corner.id}`), node('span', '', corner.name || 'Name not supplied'));
      entry.onclick = button.onclick;
      ui['turn-directory'].append(entry);
    }
  }

  function draw(at, state, geometry) {
    const box = ui.map.getBoundingClientRect(),
      dpr = devicePixelRatio || 1,
      w = box.width,
      h = box.height;
    if (ui.map.width !== Math.round(w * dpr) || ui.map.height !== Math.round(h * dpr)) {
      ui.map.width = Math.round(w * dpr);
      ui.map.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (!geometry?.points.length) mapView = null;
    dots2d.clear();
    if (state && geometry?.points.length) {
      const track = geometry.points;
      if (mapViewKey?.[0] !== geometry || mapViewKey[1] !== w || mapViewKey[2] !== h) {
        mapView = mapTransform(track, w, h);
        mapViewKey = [geometry, w, h];
      }
      const view = mapView,
        project = (x, y) => mapProject(view, x, y);
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      stroke(track, project, '#0c1012', 17, true);
      stroke(track, project, '#465257', 11, true);
      if (state.settings.overlays.sectors && geometry.sectors.length)
        for (const sector of geometry.sectors) stroke(sector.points, project, sector.color, 8);
      else stroke(track, project, '#657174', 1, true);
      markers(state, geometry, project, w, h);
      const [sx, sy] = project(track[0][1], track[0][2]);
      ctx.fillStyle = '#d9e0db';
      ctx.fillRect(sx - 3, sy - 3, 6, 6);
      ctx.font = '9px system-ui';
      ctx.fillText('S/F', sx + 10, sy - 10);
      for (const car of [...state.cars].sort((a, b) => Number(a.selected) - Number(b.selected))) {
        const location =
          state.source === 'live' && (!car.location || state.status !== 'streaming')
            ? null
            : motion.location(car.driverNumber, at);
        if (!location) continue;
        const [x, y] = project(location.x, location.y);
        dots2d.set(car.driverNumber, [x, y]);
        ctx.globalAlpha = state.settings.selectedDriver !== null && !car.selected ? 0.22 : location.stale ? 0.45 : 1;
        ctx.fillStyle = car.color;
        ctx.strokeStyle = '#101315';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(x, y, car.selected ? 7 : 5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.font = '600 9px system-ui';
        ctx.fillStyle = '#f1f5ee';
        ctx.strokeStyle = '#121719';
        ctx.lineWidth = 3;
        ctx.strokeText(car.abbreviation, x + 9, y - 7);
        ctx.fillText(car.abbreviation, x + 9, y - 7);
        ctx.globalAlpha = 1;
      }
    }
  }
  return {draw, clear, dots2d, mapToSession};
}
