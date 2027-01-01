// Build the offline Drive model from public OpenF1 timing, never replay
// positions. One basis point = 0.01%. Positive numbers mean faster.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';

// 2024 qualifying and Grand Prix session keys in calendar order. A
// Sprint weekend has other sessions between these keys.
const rounds = [
  [9468, 9472], [9476, 9480], [9484, 9488], [9492, 9496], [9664, 9673], [9498, 9507],
  [9511, 9515], [9519, 9523], [9527, 9531], [9535, 9539], [9541, 9550], [9554, 9558],
  [9562, 9566], [9570, 9574], [9578, 9582], [9586, 9590], [9594, 9598], [9602, 9606],
  [9608, 9617], [9621, 9625], [9627, 9636], [9640, 9644], [9646, 9655], [9658, 9662],
];
const art = new URL('../art/', import.meta.url);
const json = async path => JSON.parse(await readFile(new URL(path, art)));
const venues = await json('circuits.json');
const cars = await json('cars/catalog.json');
const teams = Object.fromEntries(Object.entries(cars).filter(([name]) => name.startsWith('2024/'))
  .map(([name, car]) => [name.slice(5), car.chassis]));
const keys = Object.values(teams);
assert.equal(new Set(keys).size, 10);
const clamp = (n, limit) => Math.max(-limit, Math.min(n, limit));
const valid = xs => xs.filter(Number.isFinite);
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
const gap = (a, b) => 10000 * Math.log(a / b);
function median(xs) {
  const sorted = valid(xs).sort((a, b) => a - b);
  if (!sorted.length) return NaN;
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

async function rowsFor(endpoint, id) {
  const rows = await upstream(endpoint, {session_key: id});
  assert.ok(rows.length && rows.every(r => r.session_key === id), endpoint + ' ' + id);
  return rows;
}

// Match the race lap number so fuel burn and changing conditions do
// not favour a short first stint. Drop starts, pit visits, unusually
// slow groups (including safety cars) and large individual outliers.
function racePace(laps, stops) {
  const pit = new Set(stops.flatMap(r => [0, 1].map(i => r.driver_number + '/' + (r.lap_number + i))));
  const timed = laps.filter(r => r.lap_number > 1 && r.lap_duration > 0 && !r.is_pit_out_lap &&
    !pit.has(r.driver_number + '/' + r.lap_number));
  const typical = median(timed.map(r => r.lap_duration));
  const marks = new Map();
  for (const group of Map.groupBy(timed, r => r.lap_number).values()) {
    const centre = median(group.map(r => r.lap_duration));
    if (group.length < 8 || centre > typical * 1.08) continue;
    for (const row of group) {
      const value = gap(centre, row.lap_duration);
      if (Math.abs(value) > 350) continue;
      if (!marks.has(row.driver_number)) marks.set(row.driver_number, new Map());
      marks.get(row.driver_number).set(row.lap_number, value);
    }
  }
  return marks;
}

// Compare only with the driver sharing that chassis at this event.
// Retain one paired observation per weekend, even for very long races.
const pairs = new Map();
function compare(a, b) {
  const shared = [];
  for (const [lap, v] of a.marks) {
    if (b.marks.has(lap)) shared.push((v - b.marks.get(lap)) / 2);
  }
  const q = median(a.times.map((s, j) => s && b.times[j] ? gap(b.times[j], s) / 2 : NaN));
  const race = shared.length >= 6 ? median(shared) : NaN;
  for (const driver of [a, b]) {
    const sign = driver === a ? 1 : -1;
    if (!pairs.has(driver.n)) pairs.set(driver.n, {qualifying: [], race: []});
    const samples = pairs.get(driver.n);
    if (Number.isFinite(q)) samples.qualifying.push(sign * q);
    if (Number.isFinite(race)) samples.race.push(sign * race);
  }
}

const counts = {rounds: 0, qualifying: 0, raceLaps: 0, traps: 0};
async function measure([q, race]) {
  const drivers = await rowsFor('drivers', race);
  const results = await rowsFor('session_result', q);
  const laps = await rowsFor('laps', q);
  const marks = racePace(await rowsFor('laps', race), await rowsFor('pit', race));
  const meeting = drivers[0].meeting_key;
  assert.ok(results.every(row => row.meeting_key === meeting && row.duration.length === 3));
  const q1 = median(results.map(r => r.duration[0]));
  const samples = [];
  for (const {team_name, driver_number: n} of drivers) {
    const seat = teams[team_name];
    assert.ok(seat);
    const times = results.find(row => row.driver_number === n)?.duration ?? [];
    const best = Math.min(...times.filter(s => s > 0));
    // Only speed traps on fast qualifying laps. Use the driver's median,
    // so a single tow or a car making more runs cannot dominate the team.
    const traps = laps.filter(r => r.driver_number === n && !r.is_pit_out_lap &&
      r.st_speed > 180 && r.st_speed < 390 && r.lap_duration >= best * .99 && r.lap_duration <= best * 1.03);
    const clean = marks.get(n) ?? new Map();
    const first = times[0] > 0 ? gap(q1, times[0]) : NaN;
    const entry = {
      n, seat, times, marks: clean,
      qualifying: Math.abs(first) < 350 ? first : NaN,
      race: clean.size >= 6 ? median([...clean.values()]) : NaN,
      speed: median(traps.map(r => r.st_speed)),
    };
    samples.push(entry);
    counts.qualifying += Number(Number.isFinite(entry.qualifying));
    counts.raceLaps += clean.size >= 6 ? clean.size : 0;
    counts.traps += traps.length;
  }
  const trap = median(samples.map(s => s.speed));
  const field = {};
  for (const [seat, members] of Map.groupBy(samples, s => s.seat)) {
    if (members.length === 2) compare(...members);
    else assert.equal(members.length, 1);
    const quali = median(members.map(m => m.qualifying));
    const raceForm = median(members.map(m => m.race));
    const timed = valid([quali, raceForm]);
    const pace = timed.length === 2 ? .42 * quali + .58 * raceForm : timed[0];
    const speed = gap(median(members.map(m => m.speed)), trap);
    field[seat] = {pace, speed};
  }
  assert.equal(Object.keys(field).length, keys.length);
  counts.rounds++;
  return field;
}

const samples = [];
for (const round of rounds) samples.push(await measure(round));
function estimate(i, key, attr) {
  const values = samples.map(event => event[key][attr]);
  const season = median(values);
  const nearby = median(values.slice(Math.max(0, i - 3), i + 4));
  const venue = values[i];
  // Keep a wet or interrupted session from swinging the whole profile.
  assert.ok(Number.isFinite(season));
  return season + (Number.isFinite(nearby) ? .25 * clamp(nearby - season, 100) : 0)
    + (Number.isFinite(venue) ? .42 * clamp(venue - season, 140) : 0);
}
function fieldModel(i) {
  const table = {};
  for (const attr of ['pace', 'speed']) {
    const values = keys.map(key => estimate(i, key, attr));
    const baseline = mean(values);
    keys.forEach((key, j) => {
      table[key] ??= {};
      table[key][attr] = Math.round(clamp(values[j] - baseline, 145));
    });
  }
  return table;
}

const circuits = {}, drivers = {};
for (const course of venues.drive) {
  const {slug, session} = venues.studies[course.study];
  const i = rounds.findIndex(([, id]) => session === id);
  assert.ok(i >= 0);
  circuits[session] = fieldModel(i);
  const {grid} = await json(slug + '/opponents.json');
  for (const {number, chassis} of grid) {
    assert.ok(circuits[session][chassis]);
    const data = pairs.get(number);
    // Shrink small samples towards neutral, especially substitute drivers.
    function skill(xs) {
      return xs.length ? Math.round(clamp(median(xs) * xs.length / (xs.length + 4), 45)) : 0;
    }
    drivers[number] = {qualifying: skill(data.qualifying), race: skill(data.race)};
  }
}
const file = new URL('performance.json', art);
const text = JSON.stringify({year: 2024, counts, drivers, circuits}, null, 2) + '\n';
if (process.argv.includes('--check')) assert.equal(await readFile(file, 'utf8'), text);
else await writeFile(file, text);
console.log(counts, Object.keys(circuits).length, 'circuits,', Object.keys(drivers).length, 'drivers');
