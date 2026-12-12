import {test} from 'node:test';
import assert from 'node:assert/strict';
import {followView} from '../public/view-stream.js';
import {createRadioPlayer} from '../public/radio-player.js';

test('the stream gives a new snapshot a fresh retry budget and stops after five consecutive failures', async () => {
  const waits = [],
    stops = [];
  let attempts = 0;
  const client = {
    async stream(id, events) {
      assert.equal(id, 'view');
      if (++attempts === 3) events.onState({id});
      throw Error('network interrupted');
    },
  };
  await followView(
    client,
    'view',
    {
      signal: new AbortController().signal,
      onState: (s) => assert.equal(s.id, 'view'),
      onInterrupt() {},
      onStop: (message) => stops.push(message),
    },
    async (ms) => waits.push(ms)
  );
  assert.deepEqual(waits, [1000, 2000, 1000, 2000, 4000, 8000]);
  assert.equal(stops.length, 1);
  assert.equal(attempts, 7);
});

test('aborting a view ignores late snapshots, motion and clock samples', async () => {
  const controller = new AbortController();
  const events = [];
  const record = (item) => events.push(item);
  await followView(
    {
      async stream(id, hooks) {
        hooks.onClock(12);
        controller.abort();
        hooks.onClock(42);
        hooks.onState({});
        hooks.onCoordinates({});
        throw Error('connection closed');
      },
    },
    'view',
    {
      signal: controller.signal,
      onState: record,
      onCoordinates: record,
      onClock: record,
      onInterrupt: record,
      onStop: record,
    }
  );
  assert.deepEqual(events, [12]);
});

function fixture(fetchAudio) {
  const calls = [];
  const ui = Object.fromEntries(
    ['close-radio', 'radio-title', 'radio-toggle', 'radio-seek', 'radio-player'].map((id) => [id, {}])
  );
  const audio = (ui['radio-audio'] = {
    pause() {
      this.paused = true;
    },
    async play() {
      this.paused = false;
    },
    removeAttribute(name) {
      delete this[name];
    },
    load() {
      this.currentTime = 0;
    },
  });
  const player = createRadioPlayer({ui, fetchAudio, timeLabel: String, command: (path, body) => calls.push({path, body})});
  return {player, audio, ui, calls};
}
const clip = {clipId: 'a', eventTime: 0, playing: true, time: 0};

test('radio applies a newer pause and seek when the original media request finishes', async (t) => {
  const {promise, resolve} = Promise.withResolvers();
  const {player, audio} = fixture(() => promise);
  t.after(player.stop);
  const loading = player.render(clip);
  await player.render({...clip, time: 3, playing: false});
  resolve(new Blob());
  await loading;
  assert.equal(audio.currentTime, 3);
  assert.ok(audio.paused);
  await player.render({...clip, time: 3});
  assert.equal(audio.paused, false);
  audio.currentTime = 4;
  await player.render({...clip, time: 3});
  assert.equal(audio.currentTime, 4);
});

test('closing and reopening the same radio clip rejects the first late response', async (t) => {
  const first = Promise.withResolvers();
  let count = 0;
  const {player, audio} = fixture(() => (++count === 1 ? first.promise : new Blob()));
  t.after(player.stop);
  const loading = player.render(clip);
  await player.render(null);
  await player.render(clip);
  const src = audio.src;
  first.resolve(new Blob());
  await loading;
  assert.ok(src);
  assert.equal(audio.src, src);
});

test('radio failure allows explicit retry without retrying on every stream update', async (t) => {
  let count = 0;
  const {player, audio, ui, calls} = fixture(async () => {
    if (++count === 1) throw Error('offline');
    return new Blob();
  });
  t.after(player.stop);
  await player.render(clip);
  await player.render(clip);
  assert.equal(count, 1);
  assert.equal(ui['radio-toggle'].textContent, 'Retry clip');
  ui['radio-toggle'].onclick();
  assert.deepEqual(calls, [{path: '/views/{view}/radio', body: {action: 'play', clipId: 'a'}}]);
  await player.render(clip);
  assert.equal(audio.paused, false);
});
