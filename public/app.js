import {configuredClient} from './connection.js';
import {renderLoop} from './render-loop.js';
import {MotionBuffer} from './motion-buffer.js';
import {CameraGrid} from './camera-grid.js';
import {node, duration} from './format.js';
import {createTrackMap} from './track-map.js';
import {createLiveControls} from './live-controls.js';
import {createRadioPlayer} from './radio-player.js';
import {createRacePanels} from './race-panels.js';
import {followView} from './view-stream.js';
const motion = new MotionBuffer();
const ui = Object.fromEntries([...document.querySelectorAll('[id]')].map((el) => [el.id, el]));
let api = null,
  viewId = null,
  state = null,
  geometry = null,
  lastSequence = 0,
  epoch = 0,
  streamAbort = null,
  queue = Promise.resolve();
const timeLabel = (time) =>
  state?.source === 'live'
    ? new Date(time).toISOString().slice(11, 19)
    : (time < state?.playback.start ? '−' : '') + duration(Math.abs(time - (state?.playback.start ?? time)));
const option = (value, text) => new Option(text, value);
function status(text, error = false) {
  ui.status.textContent = text;
  ui.status.classList.toggle('error', error);
}
function fail(error) {
  status(error.message, true);
  if (error.code === 'API_UNAUTHORIZED') lock('Configured access token rejected. Check public/.env and restart the server.');
}
const patch = (body) => command('/views/{view}', body, 'PATCH');
const playback = (body) => command('/views/{view}/playback', body);

const map = createTrackMap({ui, motion, patch});
const radio = createRadioPlayer({ui, command, fetchAudio: (id, signal) => api.audio(id, signal), timeLabel});
const panels = createRacePanels({ui, patch, playback, timeLabel, selectClip: radio.select});
const liveControls = createLiveControls({ui, getClient: () => api, command, patch, status, fail});
const redraw = renderLoop(
  draw,
  () => motion.connected && (state?.playback.playing || (state?.source === 'live' && state.status === 'streaming'))
);
const grid = new CameraGrid({
  redraw,
  grid: ui['tile-grid'],
  mapTile: ui['map-tile'],
  addButton: ui['add-camera'],
  motion,
  onChange: (cameras) => patch({cameras}),
  dots2d: map.dots2d,
  mapToSession: map.mapToSession,
});
function enabled(connected) {
  for (const el of [
    ui.year,
    ui.month,
    ui.track,
    ui.race,
    ui.load,
    ui['mode-history'],
    ui['mode-live'],
    ui['show-sectors'],
    ui['show-turns'],
    ui['show-names'],
    ui['events-control'],
    ui['events-pit'],
    ui['events-radio'],
    ui['f1-login'],
    ui['live-delay'],
    ...document.querySelectorAll('.delay-step'),
  ])
    el.disabled = !connected;
  for (const el of [ui.play, ui.seek, ui.reset, ui.speed, ui['live-connect'], ui['live-disconnect'], ui['f1-logout']])
    el.disabled = true;
}
function lock(message = 'Connection closed. Retry to reconnect using the UI configuration.') {
  epoch++;
  streamAbort?.abort();
  motion.reset();
  grid.reset();
  api = null;
  viewId = null;
  state = null;
  geometry = null;
  lastSequence = 0;
  ui['lines-option'].hidden = true;
  liveControls.reset();
  radio.stop();
  panels.clear();
  map.clear();
  ui['driver-count'].textContent = '00 CARS';
  ui['driver-detail'].textContent = 'Connect to the server to view a race.';
  ui['driver-timing'].hidden = true;
  ui['event-count'].textContent = '';
  ui['race-title'].textContent = 'Your race awaits';
  ui['lap-label'].textContent = 'TRACK VIEW';
  ui.empty.hidden = false;
  ui.empty.querySelector('h3').textContent = 'Connect to your server';
  ui.empty.querySelector('p').textContent = 'The UI connects using its server configuration.';
  ui['api-connect'].hidden = false;
  enabled(false);
  status(message);
}
function command(path, body, method = 'POST') {
  const own = epoch,
    client = api,
    id = viewId;
  const work = queue
    .catch(() => {})
    .then(async () => {
      if (!client || own !== epoch) return;
      const result = await client.request(path.replace('{view}', id), {method, body});
      if (own !== epoch) return;
      if (result?.id === viewId) apply(result);
      return result;
    });
  queue = work;
  work.catch((error) => {
    if (own === epoch) fail(error);
  });
  return work;
}
async function calendar() {
  const own = epoch,
    client = api;
  if (!client) return;
  ui.load.disabled = true;
  ui.race.disabled = true;
  const query = new URLSearchParams({year: ui.year.value});
  if (ui.month.value) query.set('month', ui.month.value);
  if (ui.track.value) query.set('circuit', ui.track.value);
  try {
    const result = await client.request('/races?' + query);
    if (
      own !== epoch ||
      ui.year.value !== query.get('year') ||
      ui.month.value !== (query.get('month') || '') ||
      ui.track.value !== (query.get('circuit') || '')
    )
      return;
    const track = ui.track.value,
      previous = ui.race.value;
    ui.track.replaceChildren(option('', 'All circuits'), ...result.circuits.map((c) => option(c.id, c.name)));
    ui.track.value = track;
    ui.race.replaceChildren(
      ...result.races.map((r) =>
        option(
          r.session_key,
          `${r.circuit_short_name} · ${new Date(r.date_start).toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'})}`
        )
      )
    );
    if (!result.races.length) ui.race.add(option('', 'No races match these filters'));
    else if (result.races.some((r) => String(r.session_key) === previous)) ui.race.value = previous;
    else if (result.races.some((r) => r.session_key === 9590)) ui.race.value = '9590';
    ui.race.disabled = !result.races.length;
    ui.load.disabled = !result.races.length || state?.status === 'loading';
  } catch (error) {
    if (own === epoch) fail(error);
  }
}

function stream() {
  streamAbort = new AbortController();
  return followView(api, viewId, {
    signal: streamAbort.signal,
    onState: apply,
    onCoordinates(packet) {
      if (motion.coordinates(packet)) redraw();
    },
    onClock: (offset) => motion.setOffset(offset),
    onStop: lock,
    onInterrupt() {
      motion.reset();
      redraw();
      status('Connection interrupted. Display paused while reconnecting…', true);
      radio.stop();
      if (state) {
        state.cars = state.cars.map((c) => ({...c, location: null}));
        for (const el of [ui.play, ui.seek, ui.reset, ui.speed, ui.load]) el.disabled = true;
      }
    },
  });
}
async function connect() {
  const own = ++epoch;
  streamAbort?.abort();
  ui['api-connect'].disabled = true;
  status('Connecting…');
  try {
    const client = await configuredClient();
    if (own !== epoch) return;
    const system = await client.request('/system');
    if (own !== epoch) return;
    const created = await client.request('/views', {method: 'POST', body: {source: 'history'}});
    if (own !== epoch) return;
    api = client;
    viewId = created.id;
    lastSequence = 0;
    geometry = null;
    ui['api-connect'].hidden = true;
    enabled(true);
    apply(created);
    const delay = liveControls.savedDelay();
    if (delay) patch({liveDelayMs: delay});
    ui.year.replaceChildren();
    for (let y = new Date(system.serverTime).getUTCFullYear(); y >= 2023; y--) ui.year.add(option(y, y));
    ui.year.value = '2024';
    ui.month.replaceChildren(option('', 'All months'));
    for (let m = 1; m <= 12; m++) ui.month.add(option(m, new Date(2024, m - 1, 1).toLocaleString('en', {month: 'long'})));
    await calendar();
    if (own !== epoch) return;
    const auth = await client.request('/f1/auth');
    if (own !== epoch) return;
    liveControls.authStatus(auth);
    stream();
  } catch (error) {
    if (own === epoch)
      lock(
        error.code === 'API_UNAUTHORIZED'
          ? 'Configured access token rejected. Check public/.env and restart the server.'
          : error.message
      );
  } finally {
    ui['api-connect'].disabled = false;
  }
}
ui['api-connect'].onclick = connect;
for (const source of ['history', 'live']) ui['mode-' + source].onclick = () => patch({source});
ui.year.onchange = () => {
  ui.track.value = '';
  calendar();
};
ui.month.onchange = calendar;
ui.track.onchange = calendar;
ui.load.onclick = () => {
  if (!ui.race.disabled && ui.race.value) patch({source: 'history', raceId: +ui.race.value});
};
ui.play.onclick = () => playback({action: state?.playback.playing ? 'pause' : 'play'});
ui.reset.onclick = () => playback({action: 'reset'});
ui.speed.onchange = () => playback({action: 'speed', speed: +ui.speed.value});
ui.seek.onblur = redraw;
ui.seek.onchange = () => {
  if (state?.playback.start != null)
    playback({
      action: 'seek',
      time: state.playback.start + ((state.playback.end - state.playback.start) * +ui.seek.value) / 1000,
    });
};
ui['estimated-lines'].onchange = () => patch({overlays: {estimatedLines: ui['estimated-lines'].checked}});
ui['all-drivers'].onclick = () => patch({selectedDriver: null});
for (const key of ['sectors', 'turns', 'names'])
  ui['show-' + key].onchange = () => patch({overlays: {[key]: ui['show-' + key].checked}});
for (const key of ['control', 'pit', 'radio'])
  ui['events-' + key].onchange = () =>
    patch({notifications: ['control', 'pit', 'radio'].filter((k) => ui['events-' + k].checked)});
function apply(snapshot) {
  if (snapshot.id !== viewId || snapshot.sequence <= lastSequence) return;
  lastSequence = snapshot.sequence;
  if (state?.motionEpoch !== snapshot.motionEpoch) {
    ui['live-utc'].textContent = '--:--:-- UTC';
    ui.map.dataset.drawnFrames = '0';
    ui.map.dataset.distinctFrames = '0';
    ui.map.dataset.lastDrawTime = '';
    delete ui.map.dataset.renderTime;
    ui.map.dataset.buffering = 'true';
  }
  state = snapshot;
  motion.state(snapshot);
  if (Object.hasOwn(snapshot, 'geometry')) {
    geometry = snapshot.geometry;
    if (!geometry) {
      map.clear();
    }
  }
  const live = state.source === 'live',
    ready = state.status === 'ready',
    settings = state.settings;
  for (const source of ['history', 'live']) ui['mode-' + source].setAttribute('aria-pressed', String(state.source === source));
  ui['lines-option'].hidden = !Object.hasOwn(settings.overlays, 'estimatedLines');
  ui['estimated-lines'].checked = Boolean(settings.overlays.estimatedLines);
  ui['history-filters'].hidden = live;
  ui['live-controls'].hidden = !live;
  ui.transport.hidden = live;
  ui['live-clock'].hidden = !live;
  ui['source-caption'].textContent = live ? 'F1 subscription · direct connection' : 'Recorded races · OpenF1';
  const badge = document.querySelector('.mode');
  badge.replaceChildren(
    node('span', 'pulse'),
    document.createTextNode(live ? 'LIVE F1 MODE' : 'REPLAY MODE'),
    node('small', '', live ? 'Direct F1 timing' : 'Recorded positions')
  );
  document.querySelector('.map-corner').firstChild.textContent = live ? 'F1 LIVE POSITIONS ' : 'POSITION REPLAY ';
  document.querySelector('.notifications-heading .eyebrow').textContent = live
    ? 'EVENT TIMES IN UTC · LIVE FEED'
    : 'AT THIS MOMENT IN THE REPLAY';
  document.querySelector('.notebook-note').textContent = live
    ? 'Includes track-wide messages for every driver. Times are UTC from the F1 feed; radio clips are a selection.'
    : 'Includes track-wide messages for every driver. Times follow the replay clock; radio clips are a selection. Click a timestamp to pause at that moment.';
  for (const key of ['sectors', 'turns', 'names']) ui['show-' + key].checked = settings.overlays[key];
  ui['show-turns'].disabled = live;
  ui['show-names'].disabled = live || !settings.overlays.turns;
  for (const key of ['control', 'pit', 'radio']) ui['events-' + key].checked = settings.notifications.includes(key);
  ui['sector-legend'].hidden = !settings.overlays.sectors || !geometry?.sectors.length;
  ui['turn-directory'].hidden = !settings.overlays.turns || !settings.overlays.names || !geometry?.corners.length;
  ui['race-title'].textContent = state.session?.circuit || (live ? 'F1 live timing' : 'Your race awaits');
  ui['race-date'].textContent = state.session?.start
    ? new Date(state.session.start).toLocaleDateString('en-GB', {timeZone: 'UTC'}).toUpperCase()
    : live
      ? 'DIRECT F1'
      : 'SELECT A RACE';
  ui['lap-label'].textContent = `${live ? 'LIVE · ' : ''}LAP ${state.lap || '—'} / ${state.totalLaps || '—'}`;
  ui['driver-count'].textContent = `${state.cars.length} CARS`;
  ui.play.disabled = ui.seek.disabled = ui.reset.disabled = ui.speed.disabled = !ready || live;
  ui.play.textContent = state.playback.playing ? 'Ⅱ' : '▶';
  ui.play.setAttribute('aria-label', state.playback.playing ? 'Pause replay' : 'Start replay');
  ui.speed.value = state.playback.speed;
  ui.load.disabled = ui.race.disabled || !ui.race.value || state.status === 'loading';
  if (!live && state.playback.start !== null) ui.duration.textContent = duration(state.playback.end - state.playback.start);
  liveControls.render(state);
  ui.empty.hidden = Boolean(geometry?.points.length);
  ui.empty.querySelector('h3').textContent =
    state.status === 'loading'
      ? 'Bringing the field back together.'
      : live
        ? state.status === 'waiting'
          ? 'Waiting for a live session.'
          : 'Waiting for live circuit data.'
        : state.status === 'error'
          ? 'Could not load this replay.'
          : 'A whole race, in your hands.';
  ui.empty.querySelector('p').textContent =
    state.status === 'loading'
      ? `${state.progress.completed}/${state.progress.total} cars ready. First downloads can take a few minutes.`
      : live
        ? 'The map needs a complete clean lap captured after connecting.'
        : state.message;
  const selectedCorner = geometry?.corners.find((c) => c.id === settings.selectedTurn);
  ui['track-detail'].textContent = selectedCorner
    ? `Turn ${selectedCorner.id} · ${selectedCorner.name || 'Name not supplied'}${selectedCorner.sector ? ' · Sector ' + selectedCorner.sector : ''}`
    : geometry?.corners.length
      ? 'Select a numbered turn for details.'
      : live
        ? 'Turn markers are not supplied by this live feed.'
        : 'Turn details unavailable for this session.';
  ui['track-source'].textContent = geometry
    ? `Approximate session coordinates · reference car ${geometry.referenceLap.driverNumber}, lap ${geometry.referenceLap.lap}. ${geometry.sectors.length ? 'Sector colors follow recorded timing.' : 'Sector timing unavailable.'} ${geometry.corners.length ? geometry.corners.length + ' aligned turns · ' + geometry.source + '.' : ''}`
    : 'Waiting for a complete clean reference lap.';
  ui['timing-status'].textContent = live
    ? 'Direct F1 gaps · seconds or laps'
    : 'Recorded gaps · seconds or laps · follow the replay clock';
  ui['insights-status'].textContent = live
    ? 'Direct F1 feed · race control, pit transitions and radio when supplied.'
    : Object.entries(state.availability)
        .map(([name, v]) => `${name.replaceAll('_', ' ')}: ${v.status}${v.count !== undefined ? ' (' + v.count + ')' : ''}`)
        .join(' · ');
  status(state.message, ['error', 'auth_required', 'stale'].includes(state.status));
  panels.render(state);
  radio.render(state.radio);
  grid.sync(state, geometry);
}
function draw() {
  const at = motion.now();
  map.draw(at, state, geometry);
  if (state) {
    const sample = motion.time(at);
    if (sample.time !== null) {
      const t = sample.time;
      if (state.source === 'history') {
        ui.elapsed.textContent = duration(t - state.playback.start);
        if (document.activeElement !== ui.seek)
          ui.seek.value = ((t - state.playback.start) / (state.playback.end - state.playback.start)) * 1000;
        ui.clock.textContent = 'SESSION TIME · ' + new Date(t).toISOString().slice(11, 19) + ' UTC';
      } else ui['live-utc'].textContent = new Date(t).toISOString().slice(11, 19) + ' UTC';
      ui.map.dataset.buffering = String(sample.buffering);
      ui.map.dataset.renderTime = String(t);
      ui.map.dataset.motionPackets = String(motion.receivedPackets);
      ui.map.dataset.drawnFrames = String(+(ui.map.dataset.drawnFrames || 0) + 1);
      if (ui.map.dataset.lastDrawTime !== String(t)) {
        ui.map.dataset.distinctFrames = String(+(ui.map.dataset.distinctFrames || 0) + 1);
        ui.map.dataset.lastDrawTime = String(t);
      }
    }
  }
  grid.frame(at);
}
const resize = new ResizeObserver(redraw);
resize.observe(ui['tile-grid']);
resize.observe(ui.map);
window.addEventListener('resize', redraw);
window.addEventListener('pageshow', redraw);
document.addEventListener('visibilitychange', redraw);
grid.canvas.addEventListener('webglcontextrestored', redraw);
lock('Connecting using UI configuration…');
connect();
