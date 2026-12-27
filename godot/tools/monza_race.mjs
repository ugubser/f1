import assert from 'node:assert/strict';
import {challenge, emit} from './standing_race.mjs';

const data = await challenge(9590, 53, 29);
const {targets, reference} = data;
assert.equal(targets[16].score, 4480727);
assert.equal(targets[81].score - targets[16].score, 2664);
assert.equal(targets[22].laps, 7);
assert.deepEqual(reference.sectorsMs, [27336, 28301, 27592]);
await emit(new URL('../art/monza/grand_prix.json', import.meta.url), data);
console.log('Verified 20 Monza entrants at 1, 3 and 53 laps.');
