import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from 'three';
import {teamKey, scheme} from '../public/teams.js';
import {carGeometry} from '../public/car-model.js';

const common = ['Ferrari', 'McLaren', 'Mercedes', 'Aston Martin', 'Alpine', 'Red Bull Racing', 'Williams', 'Haas F1 Team'];
const changes = [
  ['Alfa Romeo', 'AlphaTauri'],
  ['Kick Sauber', 'RB'],
  ['Kick Sauber', 'Racing Bulls'],
  ['Audi', 'Racing Bulls', 'Cadillac'],
];
test('41 seasonal models resolve by team, including substitutions, without sharing paint across seasons', () => {
  const keys = new Set();
  for (const [index, field] of changes.entries()) {
    const year = 2023 + index;
    for (const teamName of [...common, ...field]) {
      const key = teamKey({teamName, driverNumber: 99}, year);
      assert.ok(key, teamName);
      assert.equal(scheme(key).year, year);
      keys.add(key);
      const g = carGeometry(T, key);
      g.computeBoundingBox();
      assert.equal(g.boundingBox.min.y, 0);
      assert.ok(g.boundingBox.max.z <= (year === 2026 ? 0.951 : 1));
      assert.ok(g.boundingBox.max.x <= 2.8);
      assert.ok(g.attributes.position.array.every(Number.isFinite));
      assert.ok(g.index.count < 60000);
      g.dispose();
    }
  }
  assert.equal(keys.size, 41);
  assert.equal(teamKey({teamName: 'Ferrari'}, 2024, true), 'ferrari');
  assert.equal(teamKey({teamName: 'Ferrari'}, 2024), 'ferrari-2024');
  assert.equal(teamKey({teamName: 'Audi'}, 2025), null);
  assert.equal(teamKey({teamName: 'Ferrari'}, 2027), null);
  assert.equal(teamKey({teamName: 'Unmapped'}, 2024), null);
});
