// Optional source-side review. Only aggregate timing and game inputs
// leave this process. Recorded trajectories stay with the replay API.
import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {upperBound} from '../../domain/replay.mjs';
import {upstream} from '../../providers.mjs';
import {assignBays, challenge, completeLap, field, recording} from './standing_race.mjs';

const art = new URL('../art/', import.meta.url);
const load = async path => JSON.parse(await readFile(new URL(path, art)));
const milliseconds = seconds => Math.round(seconds * 1000);

export function fix(rows, time) {
  const next = upperBound(rows, time);
  const a = rows[next - 1], b = rows[next];
  if (!a) return null;
  if (a[0] === time) return a.slice(1, 3);
  if (!b || b[0] - a[0] > 1100) return null;
  const t = (time - a[0]) / (b[0] - a[0]);
  return [a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2])];
}

// Compare in the recording's own east/south frame, accounting for the
// survey's rotation and scale. Reject points far from the racing surface.
export function projector({path, fit: [a, b], offset: [east, south]}) {
  const line = path.map(([x, , z]) => [east + a*x - b*z, south + b*x + a*z]);
  return point => {
    if (!point) return null;
    let index = null, best = 15 * 15;
    for (let i = 0; i < line.length; i++) {
      const dx = point[0] * .1 - line[i][0], dz = point[1] * -.1 - line[i][1];
      const d = dx*dx + dz*dz;
      if (d < best) { index = i; best = d; }
    }
    return index;
  };
}

function median(list, minimum = 1) {
  if (list.length < minimum) return null;
  list.sort((a, b) => a - b);
  return Math.round((list[(list.length - 1) >> 1] + list[list.length >> 1]) / 2);
}

function timedLap(row) {
  const start = Date.parse(row.date_start);
  const durationMs = milliseconds(row.lap_duration);
  const sectorsMs = [1, 2, 3].map(n => milliseconds(row['duration_sector_' + n]));
  if (!Number.isFinite(start) || !sectorsMs.every(ms => ms > 0) ||
      sectorsMs.reduce((a, b) => a + b) !== durationMs) return null;
  return {sessionKey: row.session_key, driverNumber: row.driver_number, lap: row.lap_number,
    start, durationMs, sectorsMs};
}

export function measure(source, survey, telemetry) {
  const {race, stops} = source;
  const project = projector(survey);
  const grid = (race.geometry?.gridBoxes || []).map(b => project([b.x, b.y])).filter(i => i != null);
  const signed = grid.map(i => i > survey.path.length / 2 ? i - survey.path.length : i);
  const wrap = i => (i + survey.path.length) % survey.path.length;
  const gridRange = signed.length ? [wrap(Math.min(...signed) - 8), wrap(Math.max(...signed) + 8)] : null;
  const clean = race.laps.filter(l => l.lap_number > 1 && !l.is_pit_out_lap &&
    !stops.some(v => v.driver_number === l.driver_number && [v.lap_number, v.lap_number + 1].includes(l.lap_number)))
    .map(timedLap).filter(Boolean).sort((a, b) => a.durationMs - b.durationMs);
  const reference = clean.find(l => l.driverNumber === 16 && completeLap(race.points.get(16) ?? [], l)) ?? null;
  const splits = [[], []], pace = [];
  const speeds = survey.landmarks.map(() => []);
  for (const lap of clean) {
    if (lap.durationMs > clean[0].durationMs * 1.10) break;
    const rows = race.points.get(lap.driverNumber) || [], [a, b] = lap.sectorsMs;
    const s1 = project(fix(rows, lap.start + a)), s2 = project(fix(rows, lap.start + a + b));
    if (s1 == null || s2 == null || s2 <= s1) continue;
    splits[0].push(s1);
    splits[1].push(s2);
    pace.push(lap.durationMs);
    if (lap.driverNumber !== 16) continue;
    for (let i = upperBound(telemetry, lap.start); i < telemetry.length; i++) {
      const [time, speed] = telemetry[i];
      if (time > lap.start + lap.durationMs) break;
      const station = project(fix(rows, time));
      if (station == null || !(speed > 0)) continue;
      survey.landmarks.forEach(([k], n) => {
        if (Math.abs(k - station) <= 9) speeds[n].push(speed);
      });
    }
  }
  return {reference, boxes: grid.length, gridRange, samples: pace.length,
    paceMs: median(pace, 20), sectors: splits.map(s => median(s, 20)),
    corners: speeds.map(s => ({kmh: median(s, 5), samples: s.length}))};
}

export function reviewStarts(race, results) {
  const issues = [];
  const opening = race.laps.filter(l => l.lap_number === 1);
  if (results.length !== 20 || race.drivers.length !== 20 || opening.length !== 20) {
    issues.push('Check field size (' + race.drivers.length + ' drivers, ' + opening.length +
      ' opening laps, ' + results.length + ' results)');
  }
  const field = new Set(race.drivers.map(row => row.driver_number));
  for (const [source, rows] of [['opening laps', opening], ['results', results]]) {
    const seen = new Set(rows.map(row => row.driver_number));
    if (field.size !== race.drivers.length || seen.size !== rows.length ||
        seen.size !== field.size || [...seen].some(n => !Number.isInteger(n) || !field.has(n))) {
      issues.push('Reconcile driver numbers in ' + source + ' with the entry list');
    }
  }
  const unusual = opening.filter(l => Date.parse(l.date_start) !== race.start);
  if (unusual.length) issues.push('Check start times for ' + unusual.map(l => '#' + l.driver_number).join(', '));
  for (const row of results) {
    if (row.dns || row.dsq || !Number.isInteger(row.number_of_laps) || row.number_of_laps < 3) {
      issues.push('Check classification of #' + row.driver_number);
    }
  }
  return issues;
}

async function prepare(study, measureOnly) {
  const {studies} = await load('circuits.json');
  const {slug, session, year} = studies[study];
  const survey = await load(slug + '/' + slug + '.json');
  if (survey.variants?.[session] || !survey.fit) throw Error('This variant needs a dedicated survey fit');
  const garage = await load(slug + '/pit.json');
  const source = await recording(session);
  const {race, stops} = source;
  const params = {session_key: String(session)};
  const results = await upstream('session_result', params);
  const issues = reviewStarts({...race, laps: await upstream('laps', params)}, results);
  let telemetry = [];
  try {
    telemetry = await upstream('car_data', {...params, driver_number: '16'});
  } catch {
    issues.push('Speed samples unavailable');
  }
  const data = measure(source, survey, telemetry);
  const distance = results.find(r => r.position === 1)?.number_of_laps;
  const slot = race.positions.get(16)?.findLast(p => Date.parse(p.date) <= race.start)?.position;
  const report = {session, year, ...data, distance, slot, drivers: race.drivers.length, visits: stops.length, issues};
  if (year !== 2024) issues.push('Review the season and car roster');
  if (!data.reference) issues.push('No complete reference lap for #16');
  if (data.boxes !== 20 || !slot) issues.push('Check the starting grid (' + data.boxes + ' mapped boxes)');
  if (!distance || !data.paceMs) issues.push('Insufficient race timing');
  for (const [driver, stints] of race.stints) {
    const runs = [...stints].sort((a, b) => a.stint_number - b.stint_number);
    for (let i = 1; i < runs.length; i++) {
      const before = runs[i - 1], after = runs[i];
      if (before.compound === after.compound &&
          after.tyre_age_at_start === before.tyre_age_at_start + before.lap_end - before.lap_start + 1) {
        issues.push('Check unchanged tyre set for #' + driver + ' on lap ' + before.lap_end);
      }
    }
  }
  // Released challenges have their own audited start and service rules.
  // Compare measurements without attempting to replace those race files.
  if (measureOnly || issues.length) return {report};
  let gp;
  try {
    gp = await challenge(session, distance, data.reference.lap);
    const rivals = await field(gp, .8 * data.paceMs, 1.2 * data.paceMs, null, [], source);
    report.bays = [];
    assignBays(rivals.grid, survey, garage.service_bounds, report.bays);
    return {report, grand_prix: gp, opponents: rivals};
  } catch (error) {
    if (error.code !== 'ERR_ASSERTION') throw error;
    issues.push('Review starts, stops and stints. ' + error.message.split('\n')[0]);
    return {report, grand_prix: gp};
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.stdout.write(JSON.stringify(await prepare(process.argv[2], process.argv.includes('--measure'))) + '\n');
}
