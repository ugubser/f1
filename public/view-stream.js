// One abort signal owns a connection across retries. Each new socket starts
// with a full snapshot and a fresh ticket from the API client.
export async function followView(
  client,
  viewId,
  {signal, onState, onCoordinates, onClock, onInterrupt, onStop},
  wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
) {
  let failures = 0;
  while (!signal.aborted) {
    try {
      await client.stream(
        viewId,
        {
          onState(snapshot) {
            if (signal.aborted) return;
            failures = 0;
            onState(snapshot);
          },
          onCoordinates(packet) {
            if (!signal.aborted) onCoordinates(packet);
          },
          onClock(offset) {
            if (!signal.aborted) onClock(offset);
          },
        },
        {signal}
      );
      return;
    } catch (error) {
      if (signal.aborted || error.name === 'AbortError') return;
      if (['API_UNAUTHORIZED', 'VIEW_NOT_FOUND'].includes(error.code)) {
        onStop(error.message);
        return;
      }
      onInterrupt();
      if (++failures >= 5) {
        onStop('Connection attempts stopped. Reconnect to the server above.');
        return;
      }
      await wait(1000 * 2 ** (failures - 1));
    }
  }
}
