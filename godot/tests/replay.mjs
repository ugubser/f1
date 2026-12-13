// Opt-in integration test with real Monaco, Las Vegas and Monza data and a disposable loopback API.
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
let connects = 0, disconnects = 0;
live.store = store;
live.connection = {state: 'disconnected', message: 'Test feed is idle'};
live.snapshot = async () => ({...store.snapshot(), connection: live.connection, auth: await tokens.status()});
live.connect = async () => {
  connects++;
  const now = Date.now(), at = new Date(now).toISOString();
  store.apply('SessionInfo', {Key: 88, Name: 'Race'}, at);
  store.apply('DriverList', {4: {Tla: 'NOR'}}, at);
  store.apply('TimingData', {Lines: {4: {Position: '1'}}}, at);
  store.apply('Position.z', {Position: [500, 0].map(offset => ({
    Timestamp: new Date(now-offset).toISOString(), Entries: {4: {X: 40-offset/100, Y: 30, Z: 2}}
  }))}, at);
  live.connection = {state: 'streaming', message: 'Test feed'};
};
live.disconnect = () => { disconnects++; };
const server = createReplayServer({apiToken, uiConfig: {apiToken}, live, tokens});
try {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const env = {...process.env, F1_TEST_LIVE_FIXTURE: '1', F1_API_URL: 'http://127.0.0.1:' + server.address().port};
  delete env.F1_API_TOKEN;
  const child = spawn(env.GODOT || 'godot', ['--headless', '--path', 'godot', '--script', 'tests/replay.gd'],
    {stdio: ['ignore', 'inherit', 'inherit'], env, timeout: 450000});
  const [code] = await once(child, 'exit');
  assert.equal(code, 0);
  assert.equal(connects, 1, 'Only the explicit connect action should start the shared feed');
  assert.equal(disconnects, 0, 'Leaving a view must not disconnect the shared feed');
  assert.equal(server.services.views.views.size, 0, 'Native view should be deleted on exit');
} finally {
  server.shutdown();
  server.close();
}
