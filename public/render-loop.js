// Schedule one frame for a change. Live timing and running replays need a
// continuous clock. Paused views sleep after camera motion has settled.
export function renderLoop(draw, running, request = requestAnimationFrame) {
  let pending = false;
  const invalidate = () => {
    if (pending) return;
    pending = true;
    request(() => {
      pending = false;
      draw();
      if (running()) invalidate();
    });
  };
  return invalidate;
}
