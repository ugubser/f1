import {test} from 'node:test';
import assert from 'node:assert/strict';
import {circuits, venueFor, alignVenue} from '../public/venue.js';
import {buildTrack, roadContact, nearestIndex} from '../public/track3d.js';
import {buildVenue} from '../public/circuit-scene.js';
import {publicFiles} from '../server.mjs';
import * as T from 'three';

test('the venue catalogue only activates on supported historical layouts', () => {
  const session = {circuit: 'Monte Carlo', start: '2024-05-26T13:00:00Z'};
  assert.equal(venueFor({session, source: 'history'}).id, 22);
  assert.equal(venueFor({session, source: 'live'}), null);
  assert.equal(venueFor({source: 'history', session: {...session, start: '2027-01-01'}}), null);
  assert.equal(venueFor({source: 'history', session: {...session, circuit: 'Unknown'}}), null);
  assert.equal(new Set(circuits.map((v) => v.name)).size, 26);
});
test('registration supports both directions and shifted start lines and rejects the wrong shape', () => {
  const route = [0, 0, 200, 0, 200, 100, 120, 180, 0, 160];
  const center = [
    [120, 180],
    [200, 100],
    [200, 0],
    [0, 0],
    [0, 160],
  ].map(([x, z]) => [300 - z, 5, x + 150]);
  const fit = alignVenue({center}, route);
  assert.ok(fit.error < 1);
  const [x, z] = fit.project(120, 180);
  assert.ok(Math.hypot(x - 120, z - 270) < 1);
  assert.equal(alignVenue({center}, [0, 0, 1, 0, 1, 1]), null);
  assert.equal(alignVenue({center}, [0, 0, 300, 0, 300, 20, 0, 20]), null);
});
test('a car follows the pitch and direction of the nearest road or pit surface', () => {
  const track = {
    center: [
      [0, 1, 0],
      [4, 3, 0],
    ],
    ribbon: {
      tangents: [
        [1, 0],
        [1, 0],
      ],
    },
    pit: {
      center: [
        [0, 6, 14],
        [0, 6, 18],
      ],
      ribbon: {
        tangents: [
          [0, 1],
          [0, 1],
        ],
      },
    },
  };
  const place = (x, z) => roadContact(track, x, z, nearestIndex(track.center, x, z));
  assert.equal(place(1, 0).height, 1.5);
  assert.equal(place(3, 0).height, 2.5);
  assert.equal(place(0, 15).heading, -Math.PI / 2);
  assert.equal(place(0, 15).height, 5.98);
});
for (const venue of circuits)
  test(venue.name + ' pack builds bounded, finite scenery from its registration outline', async () => {
    const route = 'circuits/' + venue.id + '.js';
    assert.equal(publicFiles['/' + route], route);
    const {default: data} = await import('../public/' + route);
    assert.equal(data.terrain.length, 81 * 81 + 2);
    const points = [];
    for (let i = 0; i < data.route.length; i += 2) points.push([i * 100, 10 * data.route[i], -10 * data.route[i + 1], 0]);
    const track = buildTrack({points}, {width: venue.width});
    const result = buildVenue(T, track, data, venue);
    assert.ok(result);
    assert.ok(result.buildings > 0);
    for (const g of [result.land, result.detail]) {
      assert.ok(g.index.count > 0 && g.index.count / 3 < 75000);
      for (const a of Object.values(g.attributes)) {
        assert.equal(a.count, g.attributes.position.count);
        assert.ok(a.array.every(Number.isFinite));
      }
      assert.ok(g.index.array.every((i) => i < g.attributes.position.count));
      assert.ok(g.attributes.uv.array.every((x) => x >= 0 && x <= 1));
      g.dispose();
    }
  });
