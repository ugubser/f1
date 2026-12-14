// Opt-in, like scripts/check-venues.mjs. Keep the raw historical data outside the project.
import {mkdtemp, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {HistoryService} from '../../services/history.mjs';
import {referenceLap} from '../../domain/replay.mjs';
import entries from '../tools/entries.json' with {type: 'json'};

const history = new HistoryService();
const results = [];
for (const year of Object.keys(entries)) {
  const {races} = await history.races({year});
  if (!races.length) throw Error('No races for ' + year);
  for (const race of races) {
    const session_key = String(race.session_key);
    const drivers = await history.load('drivers', {session_key});
    if (!drivers.length) throw Error('Missing roster for ' + session_key);
    for (const driver of drivers) {
      if (!entries[year][driver.team_name]?.includes(driver.driver_number))
        throw Error('Unknown team or number at ' + session_key);
    }
    const laps = await history.load('laps', {session_key});
    const timed = laps
      .filter((l) => l.lap_duration > 30 && !l.is_pit_out_lap)
      .sort((a, b) => a.lap_duration - b.lap_duration);
    let lap, exits;
    for (const n of new Set(timed.map((l) => l.driver_number))) {
      const rows = await history.load('location', {session_key, driver_number: String(n)});
      lap = referenceLap(
        rows,
        laps.filter((l) => l.driver_number === n),
      );
      if (!lap) continue;
      // At Yas Marina only the pit exit uses the lower deck. Include the
      // reference driver's actual out-laps without changing the survey fit.
      if (race.circuit_short_name === 'Yas Marina Circuit') {
        const starts = laps
          .filter((l) => l.driver_number === n && l.is_pit_out_lap)
          .map((l) => Date.parse(l.date_start));
        exits = rows.filter(([t]) => starts.some((start) => t >= start && t < start + 55_000));
      }
      break;
    }
    if (!lap) throw Error('Missing lap for ' + session_key);
    results.push([race.circuit_short_name, race.session_key, lap.points, exits]);
  }
}
const temp = await mkdtemp(join(tmpdir(), 'f1-registration-'));
try {
  const file = join(temp, 'laps.json');
  await writeFile(file, JSON.stringify(results));
  const log = execFileSync(
    process.env.GODOT || 'godot',
    ['--headless', '--path', 'godot', '--script', 'tests/registration.gd', '--', file],
    {encoding: 'utf8'},
  );
  if (!log.includes('Registered ' + results.length + ' races')) throw Error(log);
  console.log(log);
} finally {
  await rm(temp, {force: true, recursive: true});
}
