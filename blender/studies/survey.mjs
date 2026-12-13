// The local map and surveyed lap use metres east, south and up.
import {mkdirSync, writeFileSync} from 'node:fs';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap} from '../../domain/replay.mjs';
import {buildTrack} from '../../public/track3d.js';
import {alignVenue} from '../../public/venue.js';
import {station} from '../../public/monza.js';
import {replacedBuilding} from '../../public/street-layout.js';

const history = new HistoryService();
for (const [name, id, session_key, driver, number] of [
  ['Singapore', 61, '9606', 3, 60],
  ['LasVegas', 152, '9644', 4, 50],
  ['Miami', 151, '9507', 81, 43],
  ['Baku', 144, '9598', 4, 42],
]) {
  if (process.argv[2] && process.argv[2] !== name) continue;
  const {default: data} = await import('../../public/circuits/' + id + '.js');
  const laps = await history.load('laps', {session_key});
  const rows = await history.load('location', {session_key, driver_number: String(driver)});
  const lap = referenceLap(rows, laps.filter(l => l.driver_number === driver && l.lap_number === number));
  if (!lap) throw new Error('Missing 2024 reference lap for ' + name);
  const track = buildTrack(lap);
  const fit = alignVenue(track, data.route);
  const [x, z] = fit.project(0, 0);
  const [a, b] = fit.project(1, 0).map((e, i) => e - [x, z][i]);
  const n = Math.round(track.length);
  const line = Array.from({length: n}, (_, i) => {
    const [u, h, v] = station(track, track.length * i / n);
    return [((u-x)*a+(v-z)*b)/(a*a+b*b), ((v-z)*a-(u-x)*b)/(a*a+b*b), h];
  });
  const buildings = data.buildings.filter(([height, p]) => !replacedBuilding(id, height, p));
  const out = new URL('output/' + name + '/', import.meta.url);
  mkdirSync(out, {recursive: true});
  writeFileSync(new URL('survey.json', out), JSON.stringify({...data, buildings, line, offset: [x, z], fit: [a, b]}));
  console.log(name, n, buildings.length, data.water.length, data.trees.length/2);
}
