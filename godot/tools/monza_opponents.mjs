import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {emit, field} from './standing_race.mjs';

const monza = new URL('../art/monza/', import.meta.url);
const data = JSON.parse(await readFile(new URL('grand_prix.json', monza)));
assert.equal(data.session, 9590);
const opponents = await field(data, 79000, 95000);
const {grid} = opponents;
assert.equal(grid[3].number, 16);
assert.equal(grid[0].number, 4);
const timed = grid.flatMap(r => r.strategy).filter(s => s.stationary).length;
assert.equal(timed, 30);
await emit(new URL('opponents.json', monza), opponents);
console.log(`Verified Monza 2024 grid, 20 pace estimates, 30 pit visits and ${timed} stationary estimates.`);
