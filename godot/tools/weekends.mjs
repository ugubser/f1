// Prepare compact offline timing references. No replay trajectory, weather
// history or credentials are part of the game. Run from the repository root
// with --check to compare the checked-in data to the historical source.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';

const events = [
  // Grand Prix, practice, qualifying, optional Sprint Qualifying and Sprint.
  [9507, [9497], 9498, 9502, 9506],
  [9523, [9516, 9517, 9518], 9519],
  [9590, [9583, 9584, 9585], 9586],
  [9598, [9591, 9592, 9593], 9594],
  [9606, [9599, 9600, 9601], 9602],
  [9644, [9637, 9638, 9639], 9640],
];

async function field(endpoint, session) {
  const data = await upstream(endpoint, {session_key: String(session)});
  assert.equal(data.length, 20, String(session));
  assert.equal(new Set(data.map(row => row.driver_number)).size, 20);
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
  assert.deepEqual(new Set(rows.map(r => r.driver_number)), new Set(grid.map(r => r.driver_number)), 'qualifiers ' + session);
  return {
    session,
    order: rows.map(row => row.driver_number),
    times: [0, 1, 2].map(index => times(rows, index)),
    grid: grid.map(row => row.driver_number),
  };
}

const book = {};
const art = new URL('../art/', import.meta.url);
const catalog = JSON.parse(await readFile(new URL('circuits.json', art)));
for (const [id, practice, qualifying, shootout, sprint] of events) {
  const event = {practice: [], qualifying: await knockout(qualifying)};
  const slug = Object.values(catalog.studies).find(row => row.session === id).slug;
  const {grid} = JSON.parse(await readFile(new URL(slug + '/opponents.json', art)));
  assert.deepEqual(event.qualifying.grid, grid.map(row => row.number), slug + ' race grid');
  const seats = new Set(event.qualifying.grid);
  for (const session of practice) {
    const rows = await field('session_result', session);
    // Antonelli took Russell’s seat for Monza FP1. Timing.recorded_ms()
    // applies the same correspondence when looking up a practice time.
    const numbers = rows.map(r => r.driver_number);
    if (session === 9583) {
      assert.ok(numbers.includes(12));
      numbers[numbers.indexOf(12)] = 63;
    }
    assert.deepEqual(new Set(numbers), seats, 'practice field ' + session);
    event.practice.push({session, times: times(rows)});
  }
  if (shootout) {
    event.shootout = await knockout(shootout);
    assert.deepEqual(new Set(event.shootout.grid), seats, 'Sprint grid ' + shootout);
    const rows = await field('session_result', sprint);
    assert.deepEqual(new Set(rows.map(r => r.driver_number)), seats, 'Sprint result ' + sprint);
    event.sprint = sprint;
    event.laps = rows[0].number_of_laps;
    assert.equal(event.laps, 19);
    assert.deepEqual(rows.slice(0, 8).map(row => row.points), [8, 7, 6, 5, 4, 3, 2, 1]);
  }
  book[id] = event;
  console.log(slug, practice.length, 'practice sessions, 20 seats checked', sprint ? 'and Sprint' : '');
}
const output = new URL('weekends.json', art);
const text = JSON.stringify(book, null, 2) + '\n';
if (process.argv.includes('--check')) assert.equal(await readFile(output, 'utf8'), text);
else await writeFile(output, text);
