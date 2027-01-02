// Prepare compact offline timing references. No replay trajectory, weather
// history or credentials are part of the game. Run from the repository root
// with --check to compare the checked-in data to the historical source.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';

const art = new URL('../art/', import.meta.url);
const events = JSON.parse(await readFile(new URL('season_2024.json', art)));
// Race seat -> person who actually ran the practice session in that car.
// Keep the original timing keyed by the driver in the car that day.
const substitutions = {
  9473: {38: 55}, 9474: {38: 55}, 9482: {23: 2}, 9489: {3: 40}, 9508: {20: 50},
  9524: {31: 61}, 9532: {27: 50}, 9551: {2: 45, 10: 61, 11: 37, 20: 50},
  9559: {27: 50}, 9575: {77: 97}, 9583: {63: 12},
  9618: {4: 29, 14: 34, 16: 38, 24: 97, 44: 12},
  9461: {1: 37, 18: 34, 22: 40, 23: 46, 55: 39, 81: 28},
};
// Missing entries in interrupted sessions. No time is assigned to these seats.
const absent = {9490: [1, 2, 10, 11, 14, 18, 63], 9619: [23]};

async function field(endpoint, session) {
  const data = await upstream(endpoint, {session_key: String(session)});
  assert.ok(data.length > 0 && data.length <= 20, String(session));
  assert.equal(new Set(data.map(row => row.driver_number)).size, data.length);
  assert.ok(data.every(row => row.session_key === session && Number.isInteger(row.driver_number)));
  return data;
}

function times(rows, index) {
  return Object.fromEntries(rows.map(row => {
    const seconds = index == null ? row.duration : row.duration[index];
    // An absent time is distinct from a valid reference lap.
    assert.ok(seconds == null || (seconds > 50 && seconds < 240));
    return [row.driver_number, seconds == null ? 0 : Math.round(seconds * 1000)];
  }));
}

async function knockout(session) {
  const rows = await field('session_result', session);
  // Keep the source order. It includes drivers excluded after qualifying
  // who have a null final position but took part in the earlier stages.
  const classified = rows.filter(row => row.position != null);
  assert.ok(classified.every((row, i) => row.position === i + 1), 'qualifying order ' + session);
  assert.ok(rows.every(row => Array.isArray(row.duration) && row.duration.length === 3));
  const grid = await field('starting_grid', session);
  assert.ok(grid.every((row, i) => row.position === i + 1));
  // Sargeant missed Zandvoort qualifying. The stewards allowed him
  // to start. Keep the empty time separate from Albon's disqualification.
  const order = rows.map(r => r.driver_number);
  if (session === 9578) order.push(2);
  // The final British GP grid moved Pérez to the pits after the initial listing.
  if (session === 9554) {
    assert.deepEqual(grid.slice(-2).map(r => r.driver_number), [11, 10]);
    grid.push(grid.splice(-2, 1)[0]);
  }
  assert.deepEqual(new Set(order), new Set(grid.map(r => r.driver_number)), 'qualifiers ' + session);
  return {
    session,
    order,
    times: [0, 1, 2].map(index => times(rows, index)),
    grid: grid.map(row => row.driver_number),
  };
}

const book = {};
const catalog = JSON.parse(await readFile(new URL('circuits.json', art)));
for (const {session: id, practice, qualifying, shootout, sprint} of events) {
  const event = {practice: [], qualifying: await knockout(qualifying)};
  const slug = Object.values(catalog.studies).find(row => row.session === id).slug;
  const {grid} = JSON.parse(await readFile(new URL(slug + '/opponents.json', art)));
  assert.deepEqual(event.qualifying.grid, grid.map(row => row.number), slug + ' race grid');
  const seats = new Set(event.qualifying.grid);
  assert.equal(seats.size, id === 9488 ? 19 : 20);
  assert.equal(practice.length, sprint ? 1 : 3);
  for (const session of practice) {
    const rows = await field('session_result', session);
    const drivers = substitutions[session] ?? {};
    const expected = [...seats].filter(n => !absent[session]?.includes(n)).map(n => drivers[n] ?? n);
    if (session === 9481) expected.push(2); // Both Williams cars ran FP1.
    assert.deepEqual(new Set(rows.map(r => r.driver_number)), new Set(expected), 'practice field ' + session);
    const sheet = {session, times: times(rows)};
    if (substitutions[session]) sheet.drivers = drivers;
    event.practice.push(sheet);
  }
  if (shootout) {
    event.shootout = await knockout(shootout);
    assert.deepEqual(new Set(event.shootout.grid), seats, 'Sprint grid ' + shootout);
    const rows = await field('session_result', sprint);
    assert.deepEqual(new Set(rows.map(r => r.driver_number)), seats, 'Sprint result ' + sprint);
    event.sprint = sprint;
    event.laps = rows[0].number_of_laps;
    assert.ok(event.laps >= 19 && event.laps <= 24);
    assert.deepEqual(rows.slice(0, 8).map(row => row.points), [8, 7, 6, 5, 4, 3, 2, 1]);
  }
  book[id] = event;
  console.log(slug, practice.length, 'practice sessions,', grid.length, 'seats checked', sprint ? 'and Sprint' : '');
}
assert.equal(events.length, 24);
assert.equal(events.filter(r => r.sprint).length, 6);
const output = new URL('weekends.json', art);
const text = JSON.stringify(book, null, 2) + '\n';
if (process.argv.includes('--check')) assert.equal(await readFile(output, 'utf8'), text);
else await writeFile(output, text);
