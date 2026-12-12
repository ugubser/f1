import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {gzipSync, gunzipSync} from 'node:zlib';
import {readCachedJSON, writeCachedJSON} from '../services/json-cache.mjs';

test('the asynchronous cache accepts existing gzip files and keeps their format', async t => {
  const dir = await mkdtemp(join(tmpdir(), 'replay-cache-'));
  t.after(() => rm(dir, {recursive: true, force: true}));
  const file = join(dir, 'test.json.gz');
  for (const value of [{name: 'São Paulo', corners: []}, [[1, 0, 4, 0], [2, 3, null, 0]]]) {
    await writeFile(file, gzipSync(JSON.stringify(value)));
    assert.deepEqual(await readCachedJSON(file), value);
    await writeCachedJSON(file, value);
    assert.deepEqual(JSON.parse(gunzipSync(await readFile(file))), value);
  }
  await writeFile(file, 'truncated');
  await assert.rejects(readCachedJSON(file));
  await writeFile(file, gzipSync('['));
  await assert.rejects(readCachedJSON(file), SyntaxError);
});
