// Register the 2024 reference lap to the local east/south map in metres.
import {mkdirSync, writeFileSync} from 'node:fs';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap} from '../../domain/replay.mjs';
import {buildTrack} from '../../public/track3d.js';
import {alignVenue} from '../../public/venue.js';
import {station} from '../../public/monza.js';
import data from '../../public/circuits/22.js';

const history = new HistoryService();
const session_key = '9523';
const laps = await history.load('laps', {session_key});
const rows = await history.load('location', {session_key, driver_number: '44'});
const lap = referenceLap(rows, laps.filter(l => l.driver_number === 44 && l.lap_number === 63));
if (!lap) throw new Error('Missing Monaco 2024, Hamilton lap 63');
const track = buildTrack(lap, {width: 10.5});
const fit = alignVenue(track, data.route);
const [x, z] = fit.project(0, 0);
const [a, b] = fit.project(1, 0).map((e, i) => e - [x, z][i]);
const n = Math.round(track.length);
if (n !== 3277) throw new Error('Reference line changed. Check landmark placement before rebuilding.');
const line = Array.from({length: n}, (_, i) => {
  const [u, h, v] = station(track, track.length * i / n);
  return [((u-x)*a+(v-z)*b)/(a*a+b*b), ((v-z)*a-(u-x)*b)/(a*a+b*b), h];
});
mkdirSync(new URL('output/', import.meta.url), {recursive: true});
writeFileSync(new URL('output/survey.json', import.meta.url), JSON.stringify({...data, line}));
