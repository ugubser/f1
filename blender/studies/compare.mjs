// Publish selected matched views from two local inspection manifests.
// Station numbers can change when a new survey replaces the old lap.
import {execFileSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync} from 'node:fs';
import {resolve, join} from 'node:path';
import assert from 'node:assert/strict';

const [study, before, after, rebuilt] = process.argv.slice(2);
if (!study || !before || !after || !/^[A-Za-z0-9_-]+$/.test(study)) {
  throw Error('Usage: node blender/studies/compare.mjs STUDY PREVIOUS_CAPTURE NEW_CAPTURE [REBUILT_CAPTURE]');
}
const folder = join(import.meta.dirname, 'reviews', study);
const page = readFileSync(join(folder, 'index.html'), 'utf8');
const config = JSON.parse(page.match(/<script id="pairing" type="application\/json">([\s\S]*?)<\/script>/)[1]);
assert.equal(config.study, study);
assert.equal(config.stations.length, 6);
const manifests = [before, after].map((dir) => JSON.parse(readFileSync(join(dir, 'inspection.json'), 'utf8')));
for (const manifest of manifests) assert.equal(manifest.venue, config.session, 'Wrong circuit');
assert.equal(manifests[0].quality, manifests[1].quality, 'Use the same Godot quality in both recordings');
const approved = JSON.parse(readFileSync(join(folder, 'review.json'), 'utf8'));
assert.ok(approved.art_hash && approved.art_hash === manifests[1].art_hash, 'New art differs from the review');
const images = [];
function select(current, file, station, i) {
  const mode = file === 'preset' ? 'preset' : 'onboard';
  assert.ok(manifests[Number(current)].frames[mode].includes(station), 'Missing ' + mode + ' station ' + station);
  const input = resolve(current ? after : before, mode + '-' + String(station).padStart(5, '0') + '.jpg');
  assert.ok(existsSync(input), 'Missing ' + input);
  images.push([input, join(folder, 'images', file + '-' + (i + 1) + '.jpg')]);
}
const masters = study === 'Monaco' ? join(import.meta.dirname, '../monaco/output') : join(import.meta.dirname, 'output', study);
for (const [i, [a, b]] of config.stations.entries()) {
  select(false, 'before', a, i);
  select(true, 'after', b, i);
  select(true, 'preset', i, i);
  const still = 'view-' + String(1 + i * 24).padStart(4, '0') + '.png';
  assert.ok(existsSync(join(masters, still)), 'Missing ' + still);
}
if (config.rebuild) {
  assert.ok(rebuilt, 'The year comparison also needs the second capture');
  const second = JSON.parse(readFileSync(join(rebuilt, 'inspection.json'), 'utf8'));
  const {years, views} = config.rebuild;
  assert.equal(second.venue, config.session);
  assert.equal(second.art_hash, approved.art_hash, 'Scenery changed between years');
  assert.equal(second.quality, manifests[1].quality);
  assert.deepEqual(second.size, manifests[1].size);
  // The primary capture can be either side of the renovation.
  const editions = [[manifests[1], after], [second, rebuilt]].sort(([a], [b]) => a.year - b.year);
  assert.deepEqual(editions.map(([report]) => report.year), years);
  assert.deepEqual(editions.map(([report]) => report.architecture), ['classic', 'modern']);
  for (const [id] of views) {
    for (const [report, source] of editions) {
      assert.ok(report.frames.preset.includes(id), 'Missing fixed camera ' + id);
      const input = resolve(source, 'preset-' + String(id).padStart(5, '0') + '.jpg');
      assert.ok(existsSync(input), 'Missing ' + input);
      images.push([input, join(folder, 'images', 'preset-' + report.year + '-' + id + '.jpg')]);
    }
  }
}
mkdirSync(join(folder, 'images'), {recursive: true});
for (const [input, destination] of images) {
  execFileSync('ffmpeg', [
    '-nostdin',
    '-loglevel',
    'error',
    '-y',
    '-i',
    input,
    '-frames:v',
    '1',
    '-q:v',
    '3',
    destination,
  ]);
}
console.log('Wrote', images.length, 'views in', folder);
