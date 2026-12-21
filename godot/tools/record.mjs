// Record a historical lap or a shot list through a disposable loopback API.
// Use real historical windows, an ephemeral application key and no live account.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {randomBytes} from 'node:crypto';
import {once} from 'node:events';
import {mkdir, readdir, readFile, writeFile} from 'node:fs/promises';
import {join, resolve} from 'node:path';
import {parseArgs} from 'node:util';
import {createReplayServer} from '../../server.mjs';
import {fakeLive} from '../../test/fixtures.mjs';

const {positionals, values} = parseArgs({
  allowPositionals: true,
  options: {
    shotlist: {type: 'string'},
    stills: {type: 'boolean', default: false},
    driver: {type: 'string'},
    lap: {type: 'string'},
    camera: {type: 'string', default: 'onboard'},
    fps: {type: 'string', default: '60'},
    size: {type: 'string', default: '1920x1080'},
  },
});
const session = Number(positionals[0]),
  fps = Number(values.fps);
if (
  positionals.length !== 2 ||
  !Number.isSafeInteger(session) ||
  session <= 0 ||
  !(fps >= 1 && fps <= 120 && Number.isInteger(fps)) ||
  !/^[1-9]\d*x[1-9]\d*$/.test(values.size)
) {
  throw Error(
    'Usage: node godot/tools/record.mjs SESSION FOLDER (--driver N --lap N | --shotlist FILE [--stills]) [--fps 60] [--size 1920x1080]',
  );
}
const directory = resolve(positionals[1]);
await mkdir(directory, {recursive: true});
// ffmpeg follows the numbered sequence past a shorter retake's final frame.
assert.ok(
  !(await readdir(directory)).some((name) => /^race-\d+\.jpg$/i.test(name)),
  'This folder already has numbered frames. Use a new take folder.',
);
const {live, tokens} = fakeLive();
const apiToken = randomBytes(32).toString('base64url');
const server = createReplayServer({apiToken, live, tokens});
try {
  let config;
  if (values.shotlist) {
    config = JSON.parse(await readFile(values.shotlist, 'utf8'));
    assert.equal(config.session, session);
  } else {
    assert.ok(!values.stills, '--stills needs a shot list');
    const driver = Number(values.driver),
      number = Number(values.lap);
    assert.ok(
      Number.isInteger(driver) && driver > 0 && Number.isInteger(number) && number > 0,
      'Select a driver and lap',
    );
    const laps = await server.services.history.load('laps', {session_key: String(session)});
    const lap = laps.find((l) => l.driver_number === driver && l.lap_number === number);
    assert.ok(lap?.lap_duration && Number.isFinite(Date.parse(lap.date_start)), 'No timed lap for this driver');
    config = {
      session,
      start: Date.parse(lap.date_start),
      duration: lap.lap_duration,
      shots: [[0, values.camera, driver]],
    };
  }
  const {duration, shots} = config;
  assert.ok(config.start === undefined || Number.isSafeInteger(config.start), 'Expected a UTC start in milliseconds');
  assert.ok(Number.isFinite(duration) && duration > 0 && (values.stills ? shots?.[0]?.[0] >= 0 : shots?.[0]?.[0] === 0));
  for (const [i, [start, mode, n, eye, target, fov]] of shots.entries()) {
    assert.ok(Number.isFinite(start) && start < duration && (!i || start > shots[i - 1][0]));
    assert.ok(
      ['grid', 'fixed', 'onboard', 'pod', 'chase', 'broadcast', 'birdseye'].includes(mode) &&
        Number.isSafeInteger(n) &&
        n > 0,
    );
    if (mode === 'fixed') {
      for (const point of [eye, target])
        assert.ok(Array.isArray(point) && point.length === 3 && point.every(Number.isFinite), 'Invalid camera point');
      assert.ok(Math.hypot(eye[0] - target[0], eye[2] - target[2]) > 0.01, 'Camera needs a horizontal direction');
      assert.ok(Number.isFinite(fov) && fov > 1 && fov < 170, 'Invalid camera field of view');
    }
  }
  const input = join(directory, 'record.json');
  await writeFile(input, JSON.stringify({...config, fps, stills: values.stills}, null, 2) + '\n');
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const env = {...process.env, F1_API_TOKEN: apiToken, F1_API_URL: 'http://127.0.0.1:' + server.address().port};
  const child = spawn(
    env.GODOT || 'godot',
    [
      '--path',
      'godot',
      '--audio-driver',
      'Dummy',
      '--disable-vsync',
      '--resolution',
      values.size,
      '--script',
      'tools/record.gd',
      '--',
      input,
    ],
    {stdio: ['ignore', 'inherit', 'pipe'], env},
  );
  let failed = false;
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', (text) => {
    if (text.includes('ERROR:')) failed = true;
    process.stderr.write(text);
  });
  const [code] = await once(child, 'close');
  assert.equal(code, 0, 'Capture failed');
  assert.equal(failed, false, 'Engine error');
  assert.equal(server.services.views.views.size, 0, 'View left open');
} finally {
  server.shutdown();
  server.close();
}
