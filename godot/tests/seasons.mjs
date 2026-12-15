// Opt-in, real historical geometry and line plans. Keep raw positions outside the
// project, and discard the temporary files even if a season check fails.
import {execFileSync} from 'node:child_process';
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {HistoryService} from '../../services/history.mjs';
import {offsetAt} from '../../domain/estimated-lines.mjs';
import {upstream} from '../../providers.mjs';
import entries from '../tools/entries.json' with {type: 'json'};

const folder = await mkdtemp(join(tmpdir(), 'f1-seasons-'));
const sessions = new Map();
const history = new HistoryService({
  // Reuse the official race listings. No second metadata download per session.
  load(resource, params) {
    if (resource === 'sessions' && params.session_key) return [sessions.get(Number(params.session_key))];
    return upstream(resource, params);
  },
});
// Replay geometry needs location and timing, never throttle or engine telemetry.
history.loadTelemetry = () => {};

async function prepare(race) {
  const id = race.session_key;
  sessions.set(id, race);
  const d = history.acquire(id);
  try {
    await d.task;
    if (d.status !== 'ready' || !d.geometry) throw Error('Missing replay geometry for ' + id);
    const count = [...d.points.values()].reduce((n, rows) => n + rows.length, 0);
    const points = new Int32Array(count * 5);
    let j = 0;
    for (const [n, rows] of d.points) {
      const plan = d.linePlan?.get(n);
      for (const [t, x, y] of rows) {
        if (t < d.start - 1000 || t > d.end) continue;
        points[j++] = t - d.start;
        points[j++] = n;
        points[j++] = x;
        points[j++] = y;
        points[j++] = Math.round(offsetAt(plan, t) * 1000);
      }
    }
    const base = join(folder, String(id));
    await writeFile(base + '.points', Buffer.from(points.buffer, 0, j * 4));
    await writeFile(base + '.json', JSON.stringify({
      id, circuit: race.circuit_short_name, year: race.year, start: d.start, end: d.end,
      roster: d.drivers.map(driver => [driver.driver_number, driver.team_name]),
      geometry: d.geometry, lines: Object.fromEntries(d.linePlan || []), pitStatus: d.availability.pit.status,
    }));
    console.log('Prepared', id, race.year, race.circuit_short_name, j / 5);
  } finally {
    history.release(d);
  }
}

try {
  for (const year of Object.keys(entries)) {
    const {races} = await history.races({year});
    if (!races.length) throw Error('No races for ' + year);
    for (const race of races) await prepare(race);
  }
  const report = join(folder, 'report.json');
  const output = execFileSync(process.env.GODOT || 'godot',
    ['--headless', '--path', 'godot', '--script', 'tests/seasons.gd', '--', folder, report],
    {encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit']});
  process.stdout.write(output);
  if (!output.includes('Reviewed ' + sessions.size + ' historical races, failures = 0'))
    throw Error('Incomplete native season check');
  const results = JSON.parse(await readFile(report, 'utf8'));
  if (results.length !== sessions.size || results.some(r => !sessions.delete(r.id)))
    throw Error('Incomplete season review');
  if (process.argv[2]) await writeFile(process.argv[2], JSON.stringify(results, null, 2) + '\n');
} finally {
  history.close();
  await rm(folder, {recursive: true, force: true});
}
