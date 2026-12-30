// Bake timing targets and an independent game grid from Azerbaijan 2024.
// Only the authenticated replay stream can supply recorded motion.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {upstream} from '../../providers.mjs';
import {challenge, emit, field} from './standing_race.mjs';

const venue = new URL('../art/baku/', import.meta.url);
const launches = {
  44: {firstFixMs: -200, releaseMs: 10900, pitIndex: 582},
  31: {firstFixMs: -200, releaseMs: 10900, pitIndex: 575},
};
const gp = await challenge(9598, 51, 44, launches);
const {start, targets, reference} = gp;
assert.equal(start, 1726398250844);
assert.equal(targets[81].score, 5578007);
assert.equal(targets[16].score, 5588917);
assert.equal(targets[16].place, 2);
assert.equal(targets[44].first, 126051);
assert.equal(targets[31].first, 127352);
assert.equal(targets[31].laps, 50);
assert.equal(targets[77].laps, 50);
assert.equal(targets[11].place, 17);
assert.equal(targets[55].place, 18);
assert.equal(targets[22].place, null);
assert.equal(reference.durationMs, 107067);
assert.deepEqual(reference.sectorsMs, [38405, 43521, 25141]);

// Validate the two distinct stationary locations against the pit survey.
// Both cars move in the same sample interval. Keep the common clock.
const {fit: [a, b], offset: [east, south], pit} = JSON.parse(await readFile(new URL('baku.json', venue)));
for (const [driver, launch] of Object.entries(launches)) {
  const points = await upstream('location', {session_key: '9598', driver_number: driver});
  const [, x, y] = points.find(row => row[0] === start + launch.releaseMs);
  const [px, , pz] = pit[launch.pitIndex];
  assert.ok(Math.hypot(.1*x-east-(a*px-b*pz), -.1*y-south-(b*px+a*pz)) < .5);
}

// Service at the centre of each numbered door group in azadliq.py. The
// historical stream retains its own fixes, including stops near the lane end.
const bays = new Map([
  ['Red Bull Racing', 269], ['Mercedes', 295], ['Ferrari', 320], ['McLaren', 346],
  ['Aston Martin', 378], ['Alpine', 403], ['Williams', 429], ['RB', 454],
  ['Kick Sauber', 480], ['Haas F1 Team', 505],
]);
const opponents = await field(gp, 104000, 116000, bays);
const {grid} = opponents;
assert.deepEqual(grid.map(r => r.number), [16, 81, 55, 11, 63, 1, 14, 43, 23, 50, 22, 27, 18, 3, 4, 77, 24, 10, 44, 31]);
assert.deepEqual(grid[0].strategy.map(s => s.bay), [320]);
assert.equal(grid.flatMap(row => row.strategy).length, 22);
assert.equal(new Set(grid.map(r => r.strategy[0].bay)).size, 10);
await emit(new URL('grand_prix.json', venue), gp);
await emit(new URL('opponents.json', venue), opponents);
console.log('Azerbaijan 2024 verified. 18 grid starters, two pit starts, 51 laps, 22 stops and reference lap 44.');
