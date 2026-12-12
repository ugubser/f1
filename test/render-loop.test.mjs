import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderLoop} from '../public/render-loop.js';

test('paused redraws coalesce, sleep, and wake up again on input or playback', () => {
  let playing = false,
    frames = 0;
  const queue = [],
    redraw = renderLoop(
      () => frames++,
      () => playing,
      (fn) => queue.push(fn)
    );
  redraw();
  redraw();
  redraw();
  assert.equal(queue.length, 1);
  queue.shift()();
  assert.equal(frames, 1);
  assert.equal(queue.length, 0);
  redraw();
  queue.shift()();
  assert.equal(frames, 2);
  assert.equal(queue.length, 0);
  playing = true;
  redraw();
  for (let i = 0; i < 60; i++) {
    redraw();
    queue.shift()();
    assert.equal(queue.length, 1);
  }
  playing = false;
  queue.shift()();
  assert.equal(frames, 63);
  assert.equal(queue.length, 0);
});
