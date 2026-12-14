// The local map and surveyed lap use metres east, south and up.
import {onboardReference} from './reference.mjs';
import {mkdirSync, writeFileSync} from 'node:fs';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap, pitLaneFromStops} from '../../domain/replay.mjs';
import {buildTrack} from '../../public/track3d.js';
import {alignVenue} from '../../public/venue.js';
import {station} from '../../public/monza.js';
import {replacedBuilding} from '../../public/street-layout.js';

const history = new HistoryService();
// Local marks read from the FIA Madrid circuit map. The online provider
// has no 2026 corner file. Keep the two lettered changes of direction.
// These are offline viewing aids, independent of API turns and race timing.
const madrid = [
  [1, -188, 36], [2, -211, 84], [3, -336, 82], [4, -654, -539],
  [5, -608, -718], ['5A', -617, -745], [6, -611, -780],
  [7, -696, -1029], [8, -714, -1062], [9, -677, -1110],
  [10, -703, -1376], [11, -630, -1459], [12, -576, -1720],
  [13, -644, -1235], [14, -524, -1131], [15, -431, -882],
  [16, -270, -870], [17, -208, -892], [18, -70, -700], [19, 124, -669],
  [20, 205, -347], ['20A', 246, -364], [21, 349, -368], [22, 398, -75],
];
// 2026 Bahrain Grand Prix in Malaysia. The provider also has no corner
// file here. Read the numbers from the Sepang plan, including both T7/T8.
const sepang = [
  [1, -335, -24], [2, -246, -32], [3, -242, -330], [4, 199, -507],
  [5, 366, -192], [6, 545, -272], [7, 819, -13], [8, 783, 71],
  [9, 300, 150], [10, 395, 236], [11, 340, 427], [12, 64, 252],
  [13, -100, 302], [14, -225, 204], [15, 651, -39],
];
const studies = [
  ['Singapore', 61, '9606', 3, 60, {qualifying: '9602', car: 4, lap: 15, videoStart: 1.54, control: 32}],
  ['LasVegas', 152, '9644', 4, 50, {qualifying: '9314', car: 16, lap: 22, videoStart: 2.70, control: -32}],
  ['Miami', 151, '9507', 81, 43, {qualifying: '9498', car: 1, lap: 14, videoStart: 5.18}],
  ['Baku', 144, '9598', 4, 42, {qualifying: '9594', car: 16, lap: 19, videoStart: 3.48}],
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
  ['Barcelona', 15, '9539', 4, 51, {qualifying: '9535', car: 4, lap: 11, videoStart: 5.20}],
  ['Spielberg', 19, '9550', 1, 68, {qualifying: '9541', car: 1, lap: 17, videoStart: 5.20}],
  ['Silverstone', 2, '9558', 55, 52, {qualifying: '9554', car: 63, lap: 25, videoStart: 5.20}],
  ['Spa', 7, '9574', 4, 31, {qualifying: '9570', car: 1, lap: 17, videoStart: 5.64}],
  ['Hungaroring', 4, '9566', 63, 55, {qualifying: '9562', car: 4, lap: 17, videoStart: 5.52}],
  ['Zandvoort', 55, '9582', 81, 36, {qualifying: '9578', car: 4, lap: 13, videoStart: 5.82}],
  ['Monza', 39, '9590', 1, 43, {qualifying: '9586', car: 4, lap: 11, videoStart: 5.22}],
  ['Madrid', 153, '11369', 22, 54, {qualifying: '11365', car: 1, lap: 18, videoStart: 2.16, year: 2026, markers: madrid}],
  ['Sepang', 12, '11731', 3, 55, {qualifying: '11730', car: 3, lap: 11, videoStart: 2.1, year: 2026, markers: sepang}],
  ['Austin', 9, '9617', 31, 53, {qualifying: '9608', car: 4, lap: 13, videoStart: 5.08}],
  ['Mexico', 65, '9625', 16, 71, {qualifying: '9621', car: 55, lap: 20, videoStart: 5.10}],
  ['Interlagos', 14, '9636', 1, 67, {qualifying: '9627', car: 4, lap: 32, videoStart: 5.20, control: -47}],
  ['Lusail', 150, '9655', 4, 56, {qualifying: '9646', car: 1, lap: 21, videoStart: 5.20}],
  ['AbuDhabi', 70, '9662', 20, 57, {qualifying: '9658', car: 4, lap: 15, videoStart: 3.78, control: -61}],
  ['Bahrain', 63, '9472', 1, 39, {qualifying: '9468', car: 1, lap: 16, videoStart: 5.2}],
  ['Jeddah', 149, '9480', 16, 50, {qualifying: '9476', car: 1, lap: 14, videoStart: 5.2}],
  ['Imola', 6, '9515', 63, 54, {qualifying: '9511', car: 1, lap: 17, videoStart: 5.2}],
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
  if (!lap) throw new Error('Missing reference lap for ' + name);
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
  // A race lap can begin with a sample upstream of the timing line.
  // Rotate only the scene station labels. Keep the path and UTC samples.
  if (pole?.control) line.push(...line.splice(0, (n + pole.control) % n));
  const buildings = data.buildings.filter(([height, p]) => !replacedBuilding(id, height, p));
  const out = new URL('output/' + name + '/', import.meta.url);
  mkdirSync(out, {recursive: true});
  const survey = {...data, buildings, line, offset: [x, z], fit: [a, b]};
  if (pole) {
    survey.pit = track.pit.center.map(local);
    if (pole.year) survey.year = pole.year;
    if (pole.markers) {
      survey.corners = pole.markers.map(([, x, y]) => [x, y, 0]);
      survey.turnLabels = pole.markers.map(([label]) => String(label));
    } else {
      const {corners} = await history.loadCircuit(session_key);
      survey.corners = corners.map((c) => local([c.x * 0.1, 0, -c.y * 0.1]));
    }
    Object.assign(survey, await onboardReference(history, pole, local, name));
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
