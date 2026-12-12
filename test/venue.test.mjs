import {test} from 'node:test';
import assert from 'node:assert/strict';
import {circuits, venueFor, alignVenue} from '../public/venue.js';
import {buildTrack, roadContact, nearestIndex} from '../public/track3d.js';
import {streetLayout, lightStreet, replacedBuilding} from '../public/street-layout.js';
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
    const special = [22, 61, 152].includes(venue.id);
    assert.equal(Boolean(result.street), special);
    assert.equal(result.lamps.length > 0, venue.id === 61 || venue.id === 152);
    assert.ok(result.lamps.every(Number.isFinite));
    for (const g of [result.land, result.detail, result.street].filter(Boolean)) {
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

test('landmark anchors use whichever session start and scale are loaded', () => {
  const points = [
    [102, 0, 200],
    [110, 0, 200],
    [120, 0, 200],
    [130, 0, 200],
  ];
  const track = {length: 48, center: points};
  const site = {project: (x, z) => [x + 1360, z - 292]};
  assert.equal(streetLayout(track, site, 61).bridge, 24);
  assert.equal(streetLayout({...track, center: [...points.slice(1), points[0]]}, site, 61).bridge, 12);
  assert.equal(streetLayout(track, site, 39), null);
});

test('replacement geometry removes the Sphere window block without losing nearby buildings', () => {
  const footprint = [-160, -1259, -79, -1348, 8, -1259, -79, -1174];
  assert.equal(replacedBuilding(152, 112, footprint), true);
  assert.equal(replacedBuilding(152, 15, footprint), false);
  assert.equal(replacedBuilding(61, 112, footprint), false);
});

test('tunnel road is shaded only inside its portals and keeps sector tint', () => {
  const track = {center: Array(10), length: 100};
  const color = (n) => new T.Float32BufferAttribute(new Float32Array(60).fill(n), 3);
  const plain = color(1),
    tinted = color(0.7);
  lightStreet(track, {portal: 20, exit: 70}, {plain, tinted});
  assert.equal(plain.getX(2), 1);
  assert.equal(plain.getX(18), 1);
  assert.ok(plain.getX(8) < 0.6);
  assert.ok(Math.abs(tinted.getX(8) - plain.getX(8) * 0.7) < 1e-6);
  assert.equal(tinted.getX(8), tinted.getX(9));
});
