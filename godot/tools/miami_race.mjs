// Miami 2024. Only timing targets, start boxes and strategy summaries
// are stored here. Recorded motion always comes from the replay service.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {assignBays, challenge, emit, field} from './standing_race.mjs';

const venue = new URL('../art/miami/', import.meta.url);
const gp = await challenge(9507, 57, 56);
const {start, targets, reference} = gp;
assert.equal(start, 1714939403795);
// The older server counted Norris's empty post-flag timing row. Accept
// that one extra row only on this exact, full-length recording.
gp.legacyTotalLaps = 58;
assert.equal(Math.max(...Object.values(targets).map(row => row.end)), 5526423);
assert.equal(targets[4].score, 5449876);
assert.equal(targets[16].score, 5459796);
assert.equal(targets[16].place, 3);
assert.equal(targets[2].place, null);
assert.equal(targets[2].laps, 27);
assert.equal(targets[20].place, 19);
assert.equal(reference.durationMs, 91084);
assert.deepEqual(reference.sectorsMs, [30383, 35017, 25684]);

// #20 stopped to serve a penalty on lap 31 and kept the same set.
// The feed starts a new stint on three-lap-old mediums at that point.
const opponents = await field(gp, 90000, 97000, null, [{driver: 20, lap: 31, sameSet: true}]);
const {grid} = opponents;
assert.deepEqual(grid.map(r => r.number), [1, 16, 55, 11, 4, 81, 63, 44, 27, 22, 18, 10, 31, 23, 14, 77, 2, 20, 24, 3]);

const survey = JSON.parse(await readFile(new URL('miami.json', venue)));
const pit = JSON.parse(await readFile(new URL('pit.json', venue)));
const bays = assignBays(grid, survey, pit.service_bounds);
assert.equal(bays.size, 10);
assert.deepEqual(grid[1].strategy.map(s => [s.lap, s.bay, s.compound]), [[19, 322, 'HARD']]);
assert.deepEqual(grid[17].strategy.map(s => s.lap), [22, 28]);
assert.equal(grid.flatMap(r => r.strategy).length, 27);
await emit(new URL('grand_prix.json', venue), gp);
await emit(new URL('opponents.json', venue), opponents);
console.log('Miami 2024 verified. 20 grid starters, 57 laps, 27 changes, one penalty-only stop and reference lap 56.');
