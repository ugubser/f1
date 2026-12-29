// Build the 2024 Las Vegas challenges and the independent race strategy.
// The FIA grid lists Colapinto in the lane. His stationary opening samples
// are on Sands until the location feed jumps to the pit at +951 ms.
import assert from 'node:assert/strict';
import {challenge, emit, field} from './standing_race.mjs';
import {readFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';

const venue = new URL('../art/vegas/', import.meta.url);
const launch = {firstFixMs: 951, releaseMs: 12491, pitIndex: 505};
const gp = await challenge(9644, 50, 40, {43: launch});
const {start, targets, reference} = gp;
assert.equal(start, 1732428220010);
assert.equal(targets[63].score, 4925969);
assert.equal(targets[16].score, 4940252);
assert.equal(targets[16].place, 4);
assert.equal(targets[43].first, 116036);
assert.equal(targets[43].place, 14);
assert.equal(targets[31].laps, 49);
assert.equal(targets[23].place, null);
assert.equal(targets[10].place, null);
assert.deepEqual(reference.sectorsMs, [27381, 32254, 36039]);

// Check the first usable pit fix and the queue against the real lane.
// Use its final stationary sample as the independent game's launch point.
const {fit: [a, b], offset: [east, south], pit} = JSON.parse(await readFile(new URL('vegas.json', venue)));
const points = await upstream('location', {session_key: '9644', driver_number: '43'});
function lane(t, index) {
  const [, x, y] = points.find(row => row[0] === start + t);
  const [px, , pz] = pit[index];
  assert.ok(Math.hypot(.1*x-east-(a*px-b*pz), -.1*y-south-(b*px+a*pz)) < 1.);
}
lane(launch.firstFixMs, 445);
lane(launch.releaseMs, launch.pitIndex);

// Grand Prix Plaza door groups from blender/studies/vegas_pits.py.
const bays = new Map([
  ['Red Bull Racing', 271], ['Mercedes', 292], ['Ferrari', 317], ['McLaren', 339],
  ['Aston Martin', 361], ['Alpine', 383], ['Williams', 403], ['RB', 425],
  ['Kick Sauber', 447], ['Haas F1 Team', 467],
]);
const opponents = await field(gp, 94000, 108000, bays, [{driver: 31, lap: 11}]);
const {grid} = opponents;
assert.deepEqual(grid.map(r => r.number), [63, 55, 10, 16, 1, 4, 22, 81, 27, 44, 31, 20, 24, 30, 11, 14, 23, 18, 77, 43]);
assert.deepEqual(grid[3].strategy.map(s => s.bay), [317, 317]);
assert.deepEqual(grid[10].strategy.map(s => s.lap), [12, 45]);
assert.equal(grid.flatMap(row => row.strategy).length, 38);
assert.equal(new Set(grid.map(r => r.strategy[0].bay)).size, 10);
await emit(new URL('grand_prix.json', venue), gp);
await emit(new URL('opponents.json', venue), opponents);
console.log('Las Vegas 2024 verified. 19 grid starters, one pit start, 50 laps, 38 stops, one transit and reference lap 40.');
