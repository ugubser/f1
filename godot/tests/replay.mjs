// Opt-in integration test with real Monaco data and a disposable loopback API.
import {randomBytes} from 'node:crypto';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import assert from 'node:assert/strict';
import {createReplayServer} from '../../server.mjs';

const apiToken = randomBytes(32).toString('base64url');
const server = createReplayServer({apiToken, uiConfig: {apiToken}});
try {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const env = {...process.env, F1_API_URL: 'http://127.0.0.1:' + server.address().port};
  delete env.F1_API_TOKEN;
  const child = spawn(env.GODOT || 'godot', ['--headless', '--path', 'godot', '--script', 'tests/replay.gd'],
    {stdio: ['ignore', 'inherit', 'inherit'], env, timeout: 240000});
  const [code] = await once(child, 'exit');
  assert.equal(code, 0);
  assert.equal(server.services.views.views.size, 0, 'Native view should be deleted on exit');
} finally {
  server.shutdown();
  server.close();
}
