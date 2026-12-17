import {DEFAULT_VIEW_LIMIT} from './limits.mjs';
import {offsetAt} from '../domain/estimated-lines.mjs';
import {randomUUID} from 'node:crypto';
import {positionAt, upperBound, lapAt, tireAt, timingAt, eventsAt} from '../domain/replay.mjs';
import {liveTimingAt} from '../domain/live.mjs';
import {telemetryDrivers, telemetryWindow} from '../domain/telemetry.mjs';
import {HistoryService, makeGeometry} from './history.mjs';
import {ApiError, invalid, objectBody, positiveId} from '../api-errors.mjs';
import {MAX_LIVE_DELAY_MS} from '../live-delay.mjs';

const kinds = ['control','pit','radio'];
export const cameraModes = ['orbit','birdseye','onboard','chase','trackside','director'];
const defaultCameras = () => [{id: 'cam-1', mode: 'chase', driver: null, position: null, target: null, fov: 55, hud: true}];
const defaults = () => ({selectedDriver: null, selectedTurn: null, notifications: [...kinds], overlays: {sectors: true, turns: true, names: false}, cameras: defaultCameras(), liveDelayMs: 0});
// Plans arrive asynchronously. Store only the per-view choice and default to
// estimates once the loaded historical race can supply them.
const estimatesEnabled = v => v.source === 'history' && Boolean(v.history?.linePlan) && (v.overlays.estimatedLines ?? true);
const vector = (value, name) => {
  if (value === null) return null;
  objectBody(value, ['x','y','z']);
  if (['x','y','z'].some(k => typeof value[k] !== 'number' || !Number.isFinite(value[k]) || Math.abs(value[k]) > 1e7)) throw invalid(`Camera ${name} needs finite x, y and z within ±1e7 session units.`);
  return {x: value.x, y: value.y, z: value.z};
};
// Camera windows are view settings (owner decision D4). The array replaces the
// whole list; omitted optional fields take defaults; unknown fields are rejected.
export function cameraSettings(list) {
  if (!Array.isArray(list) || list.length > 4) throw invalid('cameras must be an array of at most 4 cameras.');
  const ids = new Set();
  return list.map(c => {
    objectBody(c, ['id','mode','driver','position','target','fov','hud']);
    if (typeof c.id !== 'string' || !/^[a-z0-9-]{1,16}$/.test(c.id)) throw invalid('Camera id must be 1-16 lowercase letters, digits or hyphens.');
    if (ids.has(c.id)) throw invalid('Camera ids must be unique.'); ids.add(c.id);
    if (!cameraModes.includes(c.mode)) throw invalid('Invalid camera mode.');
    if (c.driver !== undefined && c.driver !== null && (!Number.isInteger(c.driver) || c.driver < 1 || c.driver > 999)) throw invalid('Camera driver must be an integer 1..999 or null.');
    if (c.fov !== undefined && (typeof c.fov !== 'number' || !Number.isFinite(c.fov) || c.fov < 15 || c.fov > 110)) throw invalid('Camera fov must be 15..110 degrees.');
    if (c.hud !== undefined && typeof c.hud !== 'boolean') throw invalid('Camera hud must be a boolean.');
    const position = c.position === undefined ? null : vector(c.position, 'position'), target = c.target === undefined ? null : vector(c.target, 'target');
    if (c.mode === 'trackside' && !position) throw invalid('Trackside cameras need a position.');
    return {id: c.id, mode: c.mode, driver: c.driver ?? null, position, target, fov: c.fov ?? 55, hud: c.hud ?? true};
  });
}
export class ViewService {
  constructor({history = new HistoryService(), live, now = Date.now, clock = () => performance.now(), maxViews = DEFAULT_VIEW_LIMIT, idleMs = 1800000} = {}) {
    this.history = history; this.live = live; this.now = now; this.clock = clock; this.maxViews = maxViews; this.idleMs = idleMs; this.views = new Map();
  }
  create(body) {
    objectBody(body, ['source','raceId']);
    if (!['history','live'].includes(body.source)) throw invalid('source must be history or live.');
    if (body.raceId !== undefined) { positiveId(body.raceId); if (!Number.isInteger(body.raceId)) throw invalid('raceId must be an integer.'); }
    if (body.source === 'live' && body.raceId !== undefined) throw invalid('Live views do not take a raceId.');
    this.prune(); if (this.views.size >= this.maxViews) throw new ApiError(429, 'VIEW_LIMIT', 'Close an unused view before creating another.');
    const v = {id: randomUUID(), source: body.source, ...defaults(), history: null, playing: false, speed: 10, time: null, anchor: this.clock(), radio: null, revision: 1, sequence: 0, motionRevision: 0, touched: this.now()};
    if (body.raceId !== undefined) v.history = this.history.acquire(body.raceId);
    this.views.set(v.id, v); return v;
  }
  prune() { for (const [id,v] of this.views) if (this.now() - v.touched > this.idleMs) this.remove(id); }
  get(id) { this.prune(); const v = this.views.get(id); if (!v) throw new ApiError(404, 'VIEW_NOT_FOUND', 'This view has expired or the server restarted. Create a new view.'); v.touched = this.now(); return v; }
  remove(id) { const v = this.views.get(id); if (!v) return; this.history.release(v.history); this.views.delete(id); }
  // Live views may be shown later than real time to line up with a delayed TV picture (D9).
  liveDelay(v) { return v.source === 'live' ? v.liveDelayMs : 0; }
  liveRevision(v) { const delay = this.liveDelay(v); if (delay && this.live.shifted) { const s = this.live.shifted(delay); return `${s.state.revision}/${s.connection.state}`; } return this.live.store?.revision; }
  currentTime(v) {
    const d = v.history;
    if (v.source === 'live') return this.now() - v.liveDelayMs;
    if (!d || d.start === null) return null;
    const value = (v.time ?? d.start) + (v.playing ? Math.max(0, this.clock() - v.anchor) * v.speed : 0);
    return Math.min(d.end, Math.max(d.start, value));
  }
  pause(v) { v.motionRevision++; if (v.source === 'history') v.time = this.currentTime(v); v.anchor = this.clock(); v.playing = false; }
  patch(id, body) {
    objectBody(body, ['source','raceId','selectedDriver','selectedTurn','notifications','overlays','cameras','liveDelayMs']); const v = this.get(id);
    if (body.source !== undefined && !['history','live'].includes(body.source)) throw invalid('source must be history or live.');
    const nextSource = body.source ?? v.source;
    if (body.raceId !== undefined) { positiveId(body.raceId); if (!Number.isInteger(body.raceId)) throw invalid('raceId must be an integer.'); if (nextSource !== 'history') throw invalid('raceId requires a historical view.'); }
    if (body.selectedDriver !== undefined && body.selectedDriver !== null && (!Number.isInteger(body.selectedDriver) || body.selectedDriver < 1 || body.selectedDriver > 999)) throw invalid('Invalid selectedDriver.');
    if (body.selectedTurn !== undefined && body.selectedTurn !== null && (typeof body.selectedTurn !== 'string' || !/^\d{1,3}[A-Za-z]?$/.test(body.selectedTurn))) throw invalid('Invalid selectedTurn.');
    if (body.notifications !== undefined && (!Array.isArray(body.notifications) || body.notifications.some(k => !kinds.includes(k)) || new Set(body.notifications).size !== body.notifications.length)) throw invalid('Invalid notification categories.');
    if (body.overlays !== undefined) { objectBody(body.overlays, ['sectors','turns','names','estimatedLines']); if (Object.values(body.overlays).some(v => typeof v !== 'boolean')) throw invalid('Overlay settings must be booleans.'); }
    const estimate = body.overlays?.estimatedLines;
    const changingRace = body.raceId !== undefined && body.raceId !== v.history?.id;
    if (estimate && (nextSource !== 'history' || changingRace || !v.history?.linePlan)) {
      throw invalid('Estimated lines require a loaded historical race with usable position data.');
    }
    const cameras = body.cameras === undefined ? undefined : cameraSettings(body.cameras);
    if (body.liveDelayMs !== undefined && (!Number.isInteger(body.liveDelayMs) || body.liveDelayMs < 0 || body.liveDelayMs > MAX_LIVE_DELAY_MS)) throw invalid(`liveDelayMs must be an integer from 0 to ${MAX_LIVE_DELAY_MS}.`);
    if (body.source !== undefined && body.source !== v.source) { this.pause(v); v.source = body.source; v.radio = null; }
    if (body.raceId !== undefined && (+body.raceId !== v.history?.id || ['error','cancelled'].includes(v.history?.status))) {
      this.pause(v); this.history.release(v.history); v.history = this.history.acquire(body.raceId); v.time = null; v.selectedDriver = null; v.selectedTurn = null; v.radio = null;
    }
    for (const key of ['selectedDriver','selectedTurn','notifications']) if (body[key] !== undefined) v[key] = body[key];
    if (estimate !== undefined && estimate !== estimatesEnabled(v)) v.motionRevision++;
    if (body.overlays) Object.assign(v.overlays, body.overlays);
    if (nextSource !== 'history' || changingRace || !v.history?.linePlan) delete v.overlays.estimatedLines;
    // Camera changes are presentation settings: revision only, never a new motion epoch.
    if (cameras) v.cameras = cameras;
    // A delay change moves the live clock, so live coordinates start a new motion epoch.
    if (body.liveDelayMs !== undefined && body.liveDelayMs !== v.liveDelayMs) { if (v.source === 'live') v.motionRevision++; v.liveDelayMs = body.liveDelayMs; v.radio = null; }
    if (body.selectedDriver !== undefined || body.notifications !== undefined) v.radio = null;
    v.revision++; return v;
  }
  // A comparison may use only a completed lap on this view's timeline.
  // Missing splits stay unavailable, including laps with partial timing.
  lapTiming(id, driver, lap) {
    const v = this.get(id), d = v.history;
    if (v.source !== 'history' || d?.status !== 'ready') throw new ApiError(409, 'REPLAY_NOT_READY', 'Load a historical race first.');
    const driverNumber = positiveId(driver, 'driver'), lapNumber = positiveId(lap, 'lap');
    const row = d.driverLaps.get(driverNumber)?.find(l => l.lap_number === lapNumber);
    const ms = seconds => Number.isFinite(seconds) && seconds > 0 ? Math.round(seconds * 1000) : 0;
    const start = Date.parse(row?.date_start), durationMs = ms(row?.lap_duration);
    const sectorsMs = [1, 2, 3].map(n => ms(row?.['duration_sector_' + n]));
    if (!Number.isFinite(start) || start < d.start || !durationMs || start + durationMs > this.currentTime(v)
        || sectorsMs.includes(0) || sectorsMs.reduce((sum, t) => sum + t, 0) !== durationMs) {
      throw new ApiError(404, 'LAP_UNAVAILABLE', 'No complete lap timing at this point in the replay.');
    }
    return {sessionKey: d.id, driverNumber, lap: lapNumber, start, durationMs, sectorsMs};
  }
  playback(id, body) {
    objectBody(body, ['action','time','speed']); const v = this.get(id), d = v.history;
    if (v.source !== 'history' || d?.status !== 'ready') throw new ApiError(409, 'REPLAY_NOT_READY', 'Load a historical race before controlling playback.');
    if (!['play','pause','seek','reset','speed'].includes(body.action)) throw invalid('Invalid playback action.');
    if (body.time !== undefined && body.action !== 'seek' || body.speed !== undefined && body.action !== 'speed') throw invalid('Unexpected field for this playback action.');
    if (body.action === 'seek' && (!Number.isFinite(body.time) || body.time < d.start || body.time > d.end)) throw invalid('Seek time must be UTC milliseconds inside this race.');
    if (body.action === 'speed' && ![1,5,10,30,60].includes(body.speed)) throw invalid('Unsupported playback speed.');
    const wasPlaying = v.playing; this.pause(v);
    if (body.action === 'play') { if (v.time >= d.end) { v.time = d.start; v.radio = null; } v.playing = true; }
    if (body.action === 'seek') { v.time = body.time; v.radio = null; }
    if (body.action === 'reset') { v.time = d.start; v.radio = null; }
    if (body.action === 'speed') { v.speed = body.speed; v.playing = wasPlaying; }
    v.revision++; return v;
  }
  async radio(id, body) {
    objectBody(body, ['action','clipId','time']); const v = this.get(id);
    if (!['play','pause','stop','seek'].includes(body.action)) throw invalid('Invalid radio action.');
    if (body.action === 'play' && body.clipId) {
      const s = await this.snapshot(id, {geometry: false, eventLimit: Infinity});
      const event = s.events.items.find(e => e.clipId === body.clipId);
      if (!event) throw new ApiError(404, 'CLIP_NOT_AVAILABLE', 'This clip is not available in the current view.');
      this.pause(v); v.radio = {clipId: body.clipId, playing: true, time: 0, title: event.message, eventTime: event.time};
    } else if (!v.radio && body.action !== 'stop') throw new ApiError(409, 'NO_CLIP_SELECTED', 'Select a radio clip first.');
    else if (body.action === 'stop') v.radio = null;
    else if (body.action === 'seek') { if (!Number.isFinite(body.time) || body.time < 0) throw invalid('Invalid radio time.'); v.radio.time = body.time; }
    else { v.radio.playing = body.action === 'play'; if (v.radio.playing) this.pause(v); }
    v.revision++; return v;
  }
  async snapshot(id, {geometry = true, eventOffset = 0, eventLimit = 80} = {}) {
    const v = this.get(id), d = v.source === 'history' ? v.history : null, revision = v.revision, source = v.source;
    const delay = this.liveDelay(v), live = v.source === 'live' ? await this.live.snapshot({delayMs: delay}) : null;
    if (!this.views.has(id)) throw new ApiError(404, 'VIEW_NOT_FOUND', 'This view was closed.');
    if (v.revision !== revision || v.source !== source || this.liveDelay(v) !== delay) return this.snapshot(id, {geometry, eventOffset, eventLimit});
    const time = this.currentTime(v);
    if (v.source === 'history' && d && time === d.end && v.playing) { this.pause(v); v.revision++; }
    const connected = live?.connection.state === 'streaming' && this.now() - delay - live.updatedAt < 30000;
    const drivers = live?.cars || d?.drivers || [], allEvents = live ? live.events.map(e => ({...e, clipId: e.kind === 'radio' && e.clipAvailable ? Buffer.from(`l:${live.session.key}:${e.id}`).toString('base64url') : null})) : d?.events || [];
    const recent = time === null ? [] : eventsAt(allEvents, time, {window: 60000});
    const ordered = drivers.map(driver => {
      if (live) return {driver, position: driver.position, since: driver.positionSince};
      const records = d.positions.get(driver.driver_number) || [], index = time === null ? -1 : upperBound(records, time, r => Date.parse(r.date)) - 1, record = records[index];
      return {driver, position: record?.position ?? null, since: record ? Date.parse(record.date) : -Infinity};
    }).sort((a,b) => (a.position ?? 999) - (b.position ?? 999) || a.driver.driver_number - b.driver.driver_number);
    const classification = new Map(); for (const car of ordered) if (Number.isInteger(car.position)) { const group = classification.get(car.position) || []; group.push(car); classification.set(car.position, group); }
    const unique = pos => classification.get(pos)?.length === 1 ? classification.get(pos)[0] : null, leader = unique(1);
    const cars = ordered.map(({driver, position, since}) => {
      const n = driver.driver_number, laps = live ? [] : d.driverLaps.get(n) || [];
      const points = live ? connected && !driver.retired && !driver.stopped ? driver.points : [] : d.points.get(n) || [];
      const location = time === null ? null : positionAt(points, time);
      const ahead = unique(position - 1), context = {position: unique(position) ? position : null, positionSince: since, aheadSince: ahead?.since ?? null, leaderSince: leader?.since ?? null, raceStart: d?.start ?? -Infinity, active: Boolean(location)};
      const timing = live ? liveTimingAt(driver, time, {...context, connected}) : timingAt(d.intervals.get(n) || [], time ?? -Infinity, context);
      return {driverNumber: n, name: driver.full_name, abbreviation: driver.name_acronym, teamName: driver.team_name, color: /^[a-f\d]{6}$/i.test(driver.team_colour) ? '#' + driver.team_colour : '#b8c4c9', position,
        lap: live ? driver.lap : time === null ? null : lapAt(laps, time)?.lap_number ?? null, tire: live ? driver.tire : time === null ? null : tireAt(d.stints.get(n) || [], laps, time), location,
        timing: {...timing, aheadDriver: ahead?.driver.driver_number ?? null, leaderDriver: leader?.driver.driver_number ?? null}, selected: v.selectedDriver === n, hasNotification: recent.some(e => !e.drivers.length || e.drivers.includes(n))};
    });
    const filtered = time === null ? [] : eventsAt(allEvents, time, {driver: v.selectedDriver, kinds: v.notifications}).reverse();
    const events = filtered.map(({url,sourceUrl,clipAvailable,...event}) => event);
    if (live && v.radio && !allEvents.some(event => event.clipId === v.radio.clipId)) {
      v.radio = null; v.revision++;
    }
    const reference = live?.reference;
    const shape = !geometry ? null : live ? reference ? makeGeometry(reference.points, reference.sectors, null, reference.lap) : null : d?.geometry ?? null;
    const geometryRevision = live ? reference ? `${live.session.key}/${reference.lap.driver_number}/${reference.lap.lap_number}` : 'none' : `${d?.id ?? 'none'}/${d?.geometryRevision ?? 0}`;
    return {id, motionEpoch: this.motionEpoch(v, live), sequence: ++v.sequence, revision: v.revision, serverTime: this.now(), source: v.source, status: live ? live.connection.state : d?.status ?? 'empty', message: live ? live.connection.message + (delay && live.connection.state === 'streaming' ? ` Shown ${delay / 1000} s behind live timing.` : '') : d?.message ?? 'Choose a race and load the replay.',
      session: live ? live.session : d?.session ? {key: d.id, circuit: d.session.circuit_short_name, name: d.session.session_name, start: d.session.date_start} : null,
      auth: live?.auth ?? null, liveStatus: live ? {session: live.sessionStatus, track: live.trackStatus, updatedAt: live.updatedAt} : null,
      playback: {time, start: v.source === 'history' ? d?.start ?? null : null, end: v.source === 'history' ? d?.end ?? null : null, playing: v.playing, speed: v.speed, supportedSpeeds: [1,5,10,30,60], delayMs: delay},
      rendering: {maxGapMs: 5000, staleAfterMs: 2000, liveBufferMs: 300},
      settings: {selectedDriver: v.selectedDriver, selectedTurn: v.selectedTurn, notifications: v.notifications, overlays: {...v.overlays, ...(d?.linePlan ? {estimatedLines: estimatesEnabled(v)} : {})}, cameras: v.cameras, liveDelayMs: v.liveDelayMs}, radio: v.radio && {...v.radio},
      progress: {completed: d?.completed ?? 0, total: d?.total ?? 0, missingDrivers: d?.errors.slice() ?? []}, cars, lap: live ? live.lapCount.CurrentLap ?? null : cars.reduce((max,c) => Math.max(max,c.lap ?? 0),0), totalLaps: live ? live.lapCount.TotalLaps ?? null : d?.laps.length ? Math.max(...d.laps.map(l => l.lap_number)) : null,
      events: {total: events.length, items: events.slice(eventOffset,eventOffset + eventLimit)}, geometryRevision, ...(geometry ? {geometry: shape} : {}), availability: live ? {turns: {status: 'unavailable', message: 'Turn markers are not supplied by the live feed.'}, car_data: {status: 'unavailable', completed: 0, total: 0, missingDrivers: [], message: 'Car telemetry is not supplied for live views.'}} : {...d?.availability}};
  }
  motionEpoch(v, live) {
    return v.source === 'history' ? `h/${v.history?.id ?? 'empty'}/${v.motionRevision}` : `l/${live?.session.key ?? 'empty'}/${this.live.generation ?? 0}/${live?.connection.state ?? 'disconnected'}/${v.motionRevision}`;
  }
  coordinates(id, snapshot, cursor = null) {
    const v = this.get(id), epoch = snapshot.motionEpoch;
    if (v.source !== snapshot.source || v.revision !== snapshot.revision) return null;
    // Telemetry goes only to the HUD set; a change of that set (or newly loaded
    // telemetry for it) forces a replace packet within the same motion epoch.
    const leaders = snapshot.cars.filter(c => c.position === 1), d = v.history;
    const wanted = v.source === 'history' && d?.telemetry ? telemetryDrivers({cameras: v.cameras, selectedDriver: v.selectedDriver, leader: leaders.length === 1 ? leaders[0].driverNumber : null}).filter(n => d.telemetry.has(n)) : [];
    const telemetryKey = wanted.join(',');
    const replace = !cursor || cursor.epoch !== epoch || v.source === 'history' && (cursor.until === null || cursor.until < snapshot.playback.time || cursor.telemetry !== undefined && cursor.telemetry !== telemetryKey);
    if (v.source === 'history') {
      const time = snapshot.playback.time;
      if (d?.status !== 'ready' || time === null) return {epoch, replace: true, from: null, until: null, latest: null, cars: [], telemetryKey};
      const speed = snapshot.playback.playing ? snapshot.playback.speed : 1;
      if (!replace && (cursor.until >= d.end || cursor.until - time > speed * 1500)) return null;
      const from = replace ? Math.max(d.start, time - 5000) : cursor.until;
      const until = Math.min(d.end, time + Math.max(3000, speed * 2500));
      const cars = [...d.points].map(([driverNumber, rows]) => {
        const points = rows.slice(Math.max(0, upperBound(rows, from) - 1), upperBound(rows, until) + 1);
        const car = {driverNumber, points};
        if (wanted.includes(driverNumber)) car.telemetry = telemetryWindow(d.telemetry.get(driverNumber), from, until);
        const plan = snapshot.settings.overlays.estimatedLines && d.linePlan?.get(driverNumber);
        if (plan?.length) {
          const offsets = points.map(([t]) => Math.round(offsetAt(plan, t) * 1000));
          if (offsets.some(Boolean)) car.lateralMm = offsets;
        }
        return car;
      });
      return {epoch, replace, from, until, latest: until, cars, telemetryKey};
    }
    if (snapshot.status !== 'streaming') return replace ? {epoch, replace: true, from: null, until: null, latest: null, cars: []} : null;
    const cars = [], delay = this.liveDelay(v), now = this.now() - delay; let latest = null;
    const store = delay && this.live.shifted ? this.live.shifted(delay).state : this.live.store;
    for (const [driverNumber, points] of store.points) {
      const after = replace ? now - 8000 : cursor.drivers.get(driverNumber) ?? now - 8000;
      const index = Math.max(0, upperBound(points, after) - (replace ? 1 : 0));
      const selected = points.slice(index);
      if (selected.length) { cars.push({driverNumber, points: selected}); latest = Math.max(latest ?? -Infinity, selected.at(-1)[0]); }
    }
    return cars.length || replace ? {epoch, replace, from: null, until: null, latest, cars} : null;
  }
  async events(id, {offset = '0', limit = '80'} = {}) {
    if (!/^\d+$/.test(offset) || !/^\d+$/.test(limit) || +limit < 1 || +limit > 100 || +offset > 100000) throw invalid('Invalid event pagination.');
    const s = await this.snapshot(id, {geometry: false, eventOffset: +offset, eventLimit: +limit});
    return {...s.events, offset: +offset};
  }
  close() { for (const id of this.views.keys()) this.remove(id); this.history.close(); }
}
