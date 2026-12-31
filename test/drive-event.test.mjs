import test from 'node:test';
import assert from 'node:assert/strict';
import {fix, projector, reviewStarts} from '../godot/tools/drive_event.mjs';
import {completeLap, assignBays} from '../godot/tools/standing_race.mjs';

test('Drive preparation never extrapolates recorded fixes or crosses large gaps', () => {
  const points = [[500, -20, 10], [1000, 40, 70], [2101, 98, 3]];
  assert.deepEqual(fix(points, 750), [10, 40]);
  assert.deepEqual(fix(points, 1000), [40, 70]);
  assert.deepEqual(fix(points, 2101), [98, 3]);
  for (const t of [-1, 1300, 2102]) assert.equal(fix(points, t), null);
  const samples = Array.from({length: 242}, (_, i) => [i * 400, i, 3]);
  const ref = {start: 120, durationMs: 93000};
  assert.equal(completeLap(samples, ref), true);
  assert.equal(completeLap(samples.slice(1), ref), false);
  samples.splice(23, 2);
  assert.equal(completeLap(samples, ref), false);
});

test('Survey projection accounts for rotation, scale and missing coverage', () => {
  const project = projector({fit: [0, 2], offset: [3, -4], path: [[1, 5, 9], [3, 9, 12]]});
  assert.equal(project([-210, -20]), 1);
  assert.equal(project([-150, 20]), 0);
  assert.equal(project(null), null);
  assert.equal(project([700, 500]), null);
});

test('A partial field and a missing start are surfaced separately', () => {
  const opening = Array.from({length: 20}, (_, i) => ({
    driver_number: i + 1, lap_number: 1, date_start: new Date(0).toISOString(),
  }));
  const results = opening.map(row => ({...row, number_of_laps: 52}));
  const race = {start: 0, laps: opening, drivers: results};
  assert.deepEqual(reviewStarts(race, results), []);
  const duplicate = opening.with(19, opening[0]);
  assert.match(reviewStarts({...race, laps: duplicate}, results).join(' '), /numbers in opening laps/);
  const other = results.with(19, {...results[19], driver_number: 80});
  assert.match(reviewStarts(race, other).join(' '), /numbers in results/);
  const incomplete = results.with(4, {...results[4], number_of_laps: null});
  assert.match(reviewStarts(race, incomplete).join(' '), /classification of #5/);
  opening.pop();
  opening[4].date_start = null;
  assert.match(reviewStarts(race, results).join(' '), /field size.*#5/);
});

test('Only measured pit locations can be assigned to a team', () => {
  const survey = {fit: [1, 0], offset: [0, 0], pit: Array.from({length: 40}, (_, i) => [i, 0, 0])};
  const make = (...points) => [{chassis: 'a', strategy: points.map(i => ({box: [i * 10, 0]}))}];
  const team = make(21, 22);
  assert.equal(assignBays(team, survey, [10, 35]).get('a'), 21);
  assert.deepEqual(team[0].strategy, [{bay: 21}, {bay: 21}]);
  const range = [];
  assignBays(make(19, 21, 24), survey, [10, 35], range);
  assert.deepEqual(range, [{team: 'a', first: 19, last: 24, bay: 21}]);
  assert.throws(() => assignBays(make(5), survey, [10, 35]), /recorded bay/);
  assert.throws(() => assignBays(make(21, 32), survey, [10, 35], []), /differing/);
});
