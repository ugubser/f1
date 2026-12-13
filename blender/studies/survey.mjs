// The local map and surveyed lap use metres east, south and up.
import {mkdirSync, writeFileSync} from 'node:fs';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap, pitLaneFromStops} from '../../domain/replay.mjs';
import {buildTrack} from '../../public/track3d.js';
import {alignVenue} from '../../public/venue.js';
import {station} from '../../public/monza.js';
import {replacedBuilding} from '../../public/street-layout.js';

const history = new HistoryService();
const studies = [
  ['Singapore', 61, '9606', 3, 60],
  ['LasVegas', 152, '9644', 4, 50],
  ['Miami', 151, '9507', 81, 43, {qualifying: '9498', car: 1, lap: 14, videoStart: 5.18}],
  ['Baku', 144, '9598', 4, 42],
  ['Melbourne', 10, '9488', 16, 56, {qualifying: '9484', car: 1, lap: 20, videoStart: 4.5}],
  [
    'Shanghai',
    49,
    '9673',
    14,
    45,
    {qualifying: '9664', car: 1, lap: 17, videoStart: 5.34, variant: {session: '11245', driver: 12, lap: 52}},
  ],
  ['Suzuka', 46, '9496', 4, 51, {qualifying: '9492', car: 1, lap: 11, videoStart: 4.44}],
  ['Montreal', 23, '9531', 44, 70, {qualifying: '9527', car: 63, lap: 19, videoStart: 5.22}],
];
const requested = process.argv[2];
if (requested && !studies.some(([name]) => name === requested)) throw new Error('Unknown study ' + requested);
for (const [name, id, session_key, driver, number, pole] of studies) {
  if (requested && requested !== name) continue;
  const {default: data} = await import('../../public/circuits/' + id + '.js');
  const laps = await history.load('laps', {session_key});
  const rows = await history.load('location', {session_key, driver_number: String(driver)});
  const lap = referenceLap(
    rows,
    laps.filter((l) => l.driver_number === driver && l.lap_number === number),
  );
  if (!lap) throw new Error('Missing 2024 reference lap for ' + name);
  let pitLane;
  if (pole) {
    const stops = await history.load('pit', {session_key});
    pitLane = pitLaneFromStops(lap.points, stops, new Map([[driver, rows]]));
    if (!pitLane) throw new Error('Missing pit trace for ' + name);
  }
  const track = buildTrack({...lap, pitLane});
  const fit = alignVenue(track, data.route);
  const [x, z] = fit.project(0, 0);
  const [a, b] = fit.project(1, 0).map((e, i) => e - [x, z][i]);
  const n = Math.round(track.length);
  const local = ([u, h, v]) => [
    ((u - x) * a + (v - z) * b) / (a * a + b * b),
    ((v - z) * a - (u - x) * b) / (a * a + b * b),
    h,
  ];
  const line = Array.from({length: n}, (_, i) => local(station(track, (track.length * i) / n)));
  const buildings = data.buildings.filter(([height, p]) => !replacedBuilding(id, height, p));
  const out = new URL('output/' + name + '/', import.meta.url);
  mkdirSync(out, {recursive: true});
  const survey = {...data, buildings, line, offset: [x, z], fit: [a, b]};
  if (pole) {
    survey.pit = track.pit.center.map(local);
    const {corners} = await history.loadCircuit(session_key);
    survey.corners = corners.map((c) => local([c.x * 0.1, 0, -c.y * 0.1]));
    // Only visual reference timing. Race positions and the API clock are untouched.
    const key = {session_key: pole.qualifying};
    const laps = await history.load('laps', key);
    const ref = laps.find((l) => l.driver_number === pole.car && l.lap_number === pole.lap);
    if (!ref?.lap_duration) throw new Error('Missing qualifying reference lap for ' + name);
    const locations = await history.load('location', {...key, driver_number: String(pole.car)});
    const timed = (entry, samples) => {
      const start = Date.parse(entry.date_start);
      return samples
        .filter(([t]) => t >= start - 1000 && t <= start + 1000 * (entry.lap_duration + 1))
        .map(([t, e, north]) => [(t - start) / 1000, ...local([e * 0.1, 0, -north * 0.1]).slice(0, 2)]);
    };
    survey.onboard = timed(ref, locations);
    survey.duration = ref.lap_duration;
    survey.videoStart = pole.videoStart;
    if (pole.variant) {
      // Keep the separate survey in the SAME local coordinates. Registering the
      // later lap to the earlier racing line would lose real lateral differences.
      const v = pole.variant;
      const key = {session_key: v.session};
      const laps = await history.load('laps', key);
      const rows = await history.load('location', {...key, driver_number: String(v.driver)});
      const lap = referenceLap(
        rows,
        laps.filter((l) => l.driver_number === v.driver && l.lap_number === v.lap),
      );
      if (!lap) throw new Error('Missing alternate survey for ' + name);
      const other = buildTrack(lap);
      const count = Math.round(other.length);
      survey.variant = {
        session: Number(v.session),
        path: Array.from({length: count}, (_, i) => local(station(other, (other.length * i) / count))),
      };
    }
  }
  writeFileSync(new URL('survey.json', out), JSON.stringify(survey));
  console.log(name, n, buildings.length, data.water.length, data.trees.length / 2);
}
