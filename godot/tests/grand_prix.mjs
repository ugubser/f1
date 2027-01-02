// Isolated tests of the real historical recording. No live account.
import {createReplayServer} from '../../server.mjs';
import {ViewService} from '../../services/views.mjs';
import {fakeLive} from '../../test/fixtures.mjs';
import {randomBytes} from 'node:crypto';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {resolve} from 'node:path';
import {pipeline} from 'node:stream/promises';
import assert from 'node:assert/strict';

import {readFile} from 'node:fs/promises';

const {drive, studies} = JSON.parse(await readFile(new URL('../art/circuits.json', import.meta.url)));
const venues = drive.map(({study}) => [studies[study].slug, studies[study].session]);
const selected = venues.filter(([slug]) => process.argv.includes('--' + slug));
assert(selected.length <= 1, 'Choose one venue');
const [venue, session] = selected[0] || venues[0];

async function run(suite, env, input) {
  const launch = env.F1_GP_PACK ? ['--main-pack', resolve(env.F1_GP_PACK)] : ['--path', 'godot'];
  const options = !input && env.F1_GP_CAPTURE ? ['--audio-driver', 'Dummy'] : ['--headless'];
  const args = [...options, ...launch, '--script', resolve('godot/tests', suite), '--', '--drive'];
  args.push(venue);
  const child = spawn(env.GODOT || 'godot', args, {
    stdio: [input ? 'pipe' : 'ignore', 'inherit', 'pipe'],
    timeout: Number(env.F1_GP_LAPS) > 3 ? 12000000 : 550000,
    env,
  });
  let failed = false;
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', (text) => {
    if (text.includes('ERROR:')) failed = true;
    process.stderr.write(text);
  });
  const [[code, signal]] = await Promise.all([
    once(child, 'close'),
    input && pipeline(input, child.stdin),
  ]);
  assert.equal(code, 0, signal ? 'Godot stopped by ' + signal : 'Godot test failed');
  assert.equal(failed, false, 'Engine or script error');
}

// Move the service clock without waiting for wall time. Stream bounded windows
// to the test only. The normal client tests below still use tickets and sockets.
async function* fieldWindows() {
  let elapsed = 0;
  const views = new ViewService({now: () => elapsed, clock: () => elapsed});
  try {
    const {id, history} = views.create({source: 'history', raceId: session});
    await history.task;
    assert.equal(history.status, 'ready', history.message);
    const restart = {monaco: 1716731224470, suzuka: 1712468140382};
    const start = restart[venue] ?? history.start;
    if (start !== history.start) views.playback(id, {action: 'seek', time: start});
    views.patch(id, {cameras: []});
    views.playback(id, {action: 'speed', speed: 1});
    views.playback(id, {action: 'play'});
    let cursor = null;
    const duration = history.end - start;
    for (; elapsed < duration; elapsed += 2000) {
      const state = await views.snapshot(id, {geometry: elapsed === 0, eventLimit: 0});
      assert.equal(state.playback.time, start + elapsed);
      const packet = views.coordinates(id, state, cursor);
      if (packet) cursor = {epoch: packet.epoch, until: packet.until, telemetry: packet.telemetryKey};
      yield JSON.stringify({state, packet, until: Math.min(duration, elapsed + 2000)}) + '\n';
    }
  } finally {
    views.close();
  }
}

if (process.argv.includes('--field')) {
  await run('grand_prix_field.gd', process.env, fieldWindows());
} else {
  const apiToken = randomBytes(32).toString('base64url');
  const {live, tokens} = fakeLive();
  const server = createReplayServer({apiToken, uiConfig: {apiToken}, live, tokens});
  const trial = process.argv.includes('--trial');
  const legacy = trial && process.argv.includes('--legacy');
  const reject = trial && process.argv.includes('--mismatch');
  let timingRequests = 0;
  if (trial) {
    const [route] = server.listeners('request');
    server.removeListener('request', route);
    server.on('request', (req, res) => {
      if (req.url.includes('/lap-timing?')) timingRequests++;
      if (legacy && req.url === '/api/v1/system') {
        assert.equal(req.headers.authorization, 'Bearer ' + apiToken);
        res.writeHead(200, {'Content-Type': 'application/json'});
        return res.end(JSON.stringify({apiVersion: '1', capabilities: {stream: 'websocket'}}));
      }
      route(req, res);
    });
    if (reject) {
      // When a server advertises split times, discrepancies must block the run.
      const views = server.services.views;
      const timing = views.lapTiming.bind(views);
      views.lapTiming = (...args) => {
        const data = timing(...args);
        return {...data, durationMs: data.durationMs - 1};
      };
    }
  }
  try {
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const env = {...process.env, F1_API_URL: 'http://127.0.0.1:' + server.address().port};
    delete env.F1_API_TOKEN;
    const suite = trial ? 'time_trial.gd' : process.argv.includes('--transitions') ? 'grand_prix_transitions.gd' : 'grand_prix.gd';
    if (trial) env.F1_TRIAL_REFERENCE = reject ? 'mismatch' : legacy ? 'legacy' : 'recording';
    await run(suite, env);
    // One timing check per new recording. A reconnect or rewind reuses the
    // same private view, a fresh challenge after the finish opens another.
    if (trial) assert.equal(timingRequests, legacy ? 0 : reject ? 1 : 2, 'Unexpected timing request count');
    assert.equal(server.services.views.views.size, 0, 'A historical view was left open');
  } finally {
    server.shutdown();
    server.close();
  }
}
