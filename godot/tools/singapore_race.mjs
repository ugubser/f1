// Use recorded grid fixes, race stints and service estimates for the
// independent race. The simulation stops on the painted, shared team marks.
import assert from 'node:assert/strict';
import {challenge, emit, field} from './standing_race.mjs';

const venue = new URL('../art/singapore/', import.meta.url);
const gp = await challenge(9606, 62, 46);
const {start, targets, reference} = gp;
assert.equal(start, 1727006637136);
assert.equal(targets[4].score, 6052571);
assert.equal(targets[16].score, 6115001);
assert.equal(targets[16].place, 5);
assert.equal(targets[20].place, 19);
assert.equal(targets[20].laps, 57);
assert.equal(targets[23].place, null);
assert.equal(targets[23].laps, 15);
assert.deepEqual(reference.sectorsMs, [28214, 40369, 26788]);

// Station numbers at the door-group midpoints from marina_pits.py.
// The stationary fixes are on the service path, not on these lateral marks.
const bays = new Map([
  ['Red Bull Racing', 275], ['Mercedes', 299], ['Ferrari', 326], ['McLaren', 351],
  ['Aston Martin', 375], ['Alpine', 399], ['Williams', 420], ['RB', 445],
  ['Kick Sauber', 469], ['Haas F1 Team', 490],
]);
const opponents = await field(gp, 94000, 108000, bays);
const {grid} = opponents;
assert.deepEqual(grid.map(r => r.number), [4, 1, 44, 63, 81, 27, 14, 22, 16, 55, 23, 43, 11, 20, 31, 3, 18, 10, 77, 24]);
assert.equal(grid[8].strategy[0].lap, 36);
assert.equal(grid[8].strategy[0].bay, grid[9].strategy[0].bay);
assert.equal(grid.flatMap(row => row.strategy).length, 23);
assert.equal(new Set(grid.map(r => r.strategy[0].bay)).size, 10);
await emit(new URL('grand_prix.json', venue), gp);
await emit(new URL('opponents.json', venue), opponents);
console.log('Singapore 2024 verified. 20 starters, 62 laps, 23 visits and reference lap 46.');
