import {DEFAULT_VIEW_LIMIT} from './services/limits.mjs';
import {LiveState} from './live-state.mjs';
// Time-shifted live views (owner decision D9). A TV picture runs tens of seconds
// behind F1 live timing, so a view can ask to see the live feed `delayMs` later.
// Every operation that changes live state (source patch, reset, connection status)
// is applied to the real-time head and journaled with its server receipt time. A
// view delayed by d sees exactly the operations received at or before now − d:
// timing, positions, events and status shift together, and nothing reaches the
// view before its delayed moment.
// Checkpoints (copies of the head every checkpointMs) make any delay inside the
// retained window available at once, in either direction: a new delay starts
// from the latest checkpoint at or before its cutoff and replays the journal.
export const MAX_LIVE_DELAY_MS = 300000;
class Shifted {
  constructor(state, connection, seq) { this.state = state; this.connection = connection; this.seq = seq; this.usedAt = 0; }
  run(op, strict = false) {
    try {
      if (op.type === 'reset') this.state.reset();
      else if (op.type === 'apply') this.state.apply(op.topic, op.patch, op.utc, {snapshot: op.snapshot});
      else this.connection = op.connection;
    } catch (error) { if (strict) throw error; } // Journaled operations were already accepted by the head.
    this.seq = op.seq ?? this.seq;
  }
}
export class LiveDelay {
  constructor({now = Date.now, retainMs = MAX_LIVE_DELAY_MS, checkpointMs = 30000, maxViews = DEFAULT_VIEW_LIMIT, idleMs = 60000, connection = null} = {}) {
    this.now = now; this.retainMs = retainMs; this.checkpointMs = checkpointMs; this.maxViews = maxViews; this.idleMs = idleMs;
    this.head = new Shifted(new LiveState(), connection, 0); this.entries = []; this.seq = 0; this.views = new Map();
    this.checkpoints = [{at: -Infinity, ...this.copy(this.head)}];
  }
  copy(s) { return {state: s.state.clone(), connection: s.connection, seq: s.seq}; }
  // Applies an operation in real time (errors propagate to the feed reader), then journals it.
  record(op) {
    const entry = {...op, seq: this.seq + 1, at: this.now()};
    this.head.run(entry, true); this.seq = entry.seq; this.entries.push(entry);
    if (entry.at - this.checkpoints.at(-1).at >= this.checkpointMs) this.checkpoints.push({at: entry.at, ...this.copy(this.head)});
    this.trim(entry.at);
  }
  // Explicit connect/disconnect requests take effect for every view at once.
  catchUp() {
    this.views.clear();
    this.entries = []; this.checkpoints = [{at: -Infinity, ...this.copy(this.head)}];
  }
  advance(shifted, cutoff) {
    const first = this.entries[0]?.seq; if (first === undefined) return;
    for (let i = Math.max(0, shifted.seq + 1 - first); i < this.entries.length && this.entries[i].at <= cutoff; i++) shifted.run(this.entries[i]);
  }
  expire(now) {
    // Insertion order is access order, including requests at the same millisecond.
    for (const [delay, s] of this.views) {
      if (now - s.usedAt <= this.idleMs) break;
      this.views.delete(delay);
    }
  }
  // Keep the newest checkpoint at or before the window start and the journal after it.
  trim(now) {
    const start = now - this.retainMs; let oldest = 0;
    while (oldest + 1 < this.checkpoints.length && this.checkpoints[oldest + 1].at <= start) oldest++;
    if (!oldest) return;
    this.expire(now);
    for (const [delay, s] of this.views) this.advance(s, now - delay);
    this.checkpoints = this.checkpoints.slice(oldest);
    const keep = this.entries.findIndex(e => e.seq > this.checkpoints[0].seq);
    this.entries = keep < 0 ? [] : this.entries.slice(keep);
  }
  // Milliseconds until a delayed view reaches its next journaled operation (null when it is up to date).
  nextIn(shifted, delayMs) {
    const first = this.entries[0]?.seq; if (first === undefined) return null;
    const next = this.entries[Math.max(0, shifted.seq + 1 - first)];
    return next ? next.at + delayMs - this.now() : null;
  }
  view(delayMs) {
    if (!Number.isInteger(delayMs) || delayMs <= 0 || delayMs > this.retainMs) throw RangeError('Live delay is outside the retained window.');
    const now = this.now(), cutoff = now - delayMs;
    this.expire(now);
    let shifted = this.views.get(delayMs);
    if (!shifted) {
      if (this.views.size >= this.maxViews) this.views.delete(this.views.keys().next().value);
      const from = this.checkpoints.findLast(c => c.at <= cutoff) ?? this.checkpoints[0];
      shifted = new Shifted(from.state.clone(), from.connection, from.seq);
    } else this.views.delete(delayMs);
    this.views.set(delayMs, shifted);
    shifted.usedAt = now; this.advance(shifted, cutoff);
    return shifted;
  }
}
