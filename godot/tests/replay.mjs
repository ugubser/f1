// Opt-in integration test with historical sessions and a disposable loopback API.
import {randomBytes} from 'node:crypto';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import assert from 'node:assert/strict';
import {LiveState} from '../../live-state.mjs';
import {fakeLive} from '../../test/fixtures.mjs';
import {createReplayServer} from '../../server.mjs';

const apiToken = randomBytes(32).toString('base64url');
// No saved credentials or upstream connection. Exercise the live transport with an explicit fixture.
const fixture = fakeLive();
const {live, tokens} = fixture;
const store = new LiveState();
let connects = 0,
  disconnects = 0;
live.store = store;
live.connection = {state: 'disconnected', message: 'Test feed is idle'};
live.snapshot = async () => ({...store.snapshot(), connection: live.connection, auth: await tokens.status()});
live.connect = async () => {
  connects++;
  const now = Date.now(),
    at = new Date(now).toISOString();
  store.apply('SessionInfo', {Key: 88, Name: 'Race'}, at);
  store.apply('DriverList', {4: {Tla: 'NOR'}}, at);
  store.apply('TimingData', {Lines: {4: {Position: '1'}}}, at);
  store.apply(
    'Position.z',
    {
      Position: [500, 0].map((offset) => ({
        Timestamp: new Date(now - offset).toISOString(),
        Entries: {4: {X: 40 - offset / 100, Y: 30, Z: 2}},
      })),
    },
    at,
  );
  live.connection = {state: 'streaming', message: 'Test feed'};
};
live.disconnect = () => {
  if (live.connection.state === 'streaming') disconnects++;
  live.connection = {state: 'disconnected', message: 'Disconnected'};
};
// Valid silent MPEG-1 Layer III frames. Do not fetch or distribute a real team recording.
const frames = Buffer.alloc(417 * 400);
for (let i = 0; i < frames.length; i += 417) frames.set([0xff, 0xfb, 0x90, 0], i);
let logins = 0,
  requests = 0;
const login = async () => {
  logins++;
  return 'fixture';
};
const fetchImpl = async () => {
  requests++;
  return new Response(frames);
};
const server = createReplayServer({apiToken, uiConfig: {apiToken}, live, tokens, login, fetchImpl});
try {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const env = {...process.env, F1_TEST_LIVE_FIXTURE: '1', F1_API_URL: 'http://127.0.0.1:' + server.address().port};
  delete env.F1_API_TOKEN;
  const child = spawn(env.GODOT || 'godot', ['--headless', '--path', 'godot', '--script', 'tests/replay.gd'], {
    stdio: ['ignore', 'inherit', 'pipe'],
    env,
    timeout: env.F1_TEST_SEASONS === '1' ? 1200000 : 450000,
  });
  let failed = false;
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', (text) => {
    if (text.includes('ERROR:')) failed = true;
    process.stderr.write(text);
  });
  const [code] = await once(child, 'close');
  assert.equal(failed, false, 'Engine or script error during replay');
  assert.equal(code, 0);
  assert.equal(connects, 1, 'Only the explicit connect action should start the shared feed');
  assert.equal(disconnects, 1, 'Only the explicit disconnect action should stop the shared feed');
  assert.equal(logins, 1);
  assert.equal(requests, 1, 'Only load media for the selected clip');
  assert.equal((await tokens.status()).signedIn, false);
  assert.equal(server.services.views.views.size, 0, 'Native view should be deleted on exit');
} finally {
  server.shutdown();
  server.close();
}
