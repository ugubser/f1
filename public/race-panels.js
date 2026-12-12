import {node} from './format.js';
export function createRacePanels({ui, patch, playback, timeLabel, selectClip}) {
  const rows = new Map();
  let state;
  const gap = (value) =>
    !value
      ? '—'
      : value.unit === 'laps'
        ? `+${value.value} ${value.value === 1 ? 'LAP' : 'LAPS'}`
        : `+${value.value.toFixed(3)}s`;
  function describe(car) {
    return `${car.name} · Ahead: ${gap(car.timing.ahead)} · To P1: ${gap(car.timing.leader)} · ${car.timing.status}${car.timing.sampleTime !== null ? ' · Recorded ' + new Date(car.timing.sampleTime).toISOString().slice(11, 19) + ' UTC' : ''}`;
  }
  function renderTable() {
    const present = new Set(state.cars.map((c) => c.driverNumber));
    for (const [n, row] of rows)
      if (!present.has(n)) {
        row.button.remove();
        rows.delete(n);
      }
    for (const [index, car] of state.cars.entries()) {
      let row = rows.get(car.driverNumber);
      if (!row) {
        const button = node('button', 'driver'),
          rank = node('span', 'rank'),
          stripe = node('span', 'stripe'),
          name = node('span', 'driver-name'),
          bold = node('b'),
          team = node('small'),
          notice = node('span', 'notice', '●'),
          ahead = node('span', 'timing-cell ahead-cell'),
          leader = node('span', 'timing-cell leader-cell'),
          av = node('span', 'timing-value'),
          lv = node('span', 'timing-value'),
          tire = node('span', 'tire-cell'),
          compound = node('span', 'compound'),
          age = node('span', 'tire-age'),
          lap = node('span', 'lap');
        notice.setAttribute('aria-hidden', 'true');
        name.append(bold, notice, team);
        ahead.append(node('span', 'timing-heading', 'Ahead'), av);
        leader.append(node('span', 'timing-heading', 'To P1'), lv);
        tire.append(compound, age);
        button.append(rank, stripe, name, ahead, leader, tire, lap);
        button.onclick = () =>
          patch({selectedDriver: state.settings.selectedDriver === car.driverNumber ? null : car.driverNumber});
        row = {button, rank, stripe, bold, team, notice, av, lv, tire, compound, age, lap};
        rows.set(car.driverNumber, row);
      }
      row.button.className = 'driver' + (car.selected ? ' selected' : '') + (!car.location ? ' missing' : '');
      row.button.setAttribute('aria-pressed', String(car.selected));
      row.button.title = describe(car);
      row.rank.textContent = car.position ?? '—';
      row.stripe.style.background = car.color;
      row.bold.textContent = `${car.abbreviation}  ${car.driverNumber}`;
      row.team.textContent = car.teamName;
      row.notice.hidden = !car.hasNotification;
      row.av.textContent = car.timing.status === 'leader' ? 'LEADER' : gap(car.timing.ahead);
      row.lv.textContent = gap(car.timing.leader);
      row.lap.textContent = car.lap ?? '—';
      const style = car.tire?.compound?.toLowerCase() || 'unknown',
        letter = {soft: 'S', medium: 'M', hard: 'H', intermediate: 'I', wet: 'W'}[style] || '?';
      row.compound.className = 'compound ' + style;
      row.compound.textContent = letter;
      row.age.textContent = car.tire?.age == null ? '—' : `${car.tire.age}L`;
      row.tire.title = car.tire ? `${car.tire.compound} · ${car.tire.age ?? 'unknown'} completed laps` : 'Tire data unavailable';
      if (ui.drivers.children[index] !== row.button) ui.drivers.insertBefore(row.button, ui.drivers.children[index] || null);
    }
  }
  let notebookKey = '';
  function renderNotebook() {
    const car = state.cars.find((c) => c.selected);
    ui['all-drivers'].hidden = !car;
    ui['notifications-title'].textContent = car ? `${car.abbreviation} / Race notebook` : 'Race notebook';
    ui['driver-detail'].textContent = car
      ? `${car.name} · ${car.tire?.compound || 'Tire unavailable'} · ${car.tire?.age ?? '—'} completed laps`
      : 'Whole field · select a driver for their tires and notification history.';
    ui['driver-timing'].hidden = !car;
    if (car) ui['driver-timing'].textContent = describe(car);
    ui['event-count'].textContent = `${state.events.total} events`;
    const key = JSON.stringify([
      state.id,
      state.source,
      state.session?.key,
      state.settings.selectedDriver,
      state.settings.notifications,
      state.events,
    ]);
    if (key === notebookKey) return;
    notebookKey = key;
    const fragment = document.createDocumentFragment();
    if (!state.events.items.length)
      fragment.append(node('p', 'placeholder', 'No notifications in these categories at the current time.'));
    for (const event of state.events.items) {
      const article = node('article', 'event ' + event.kind),
        stamp = node('button', 'event-time', timeLabel(event.time));
      stamp.disabled = state.source === 'live';
      stamp.onclick = () => playback({action: 'seek', time: Math.max(state.playback.start, event.time)});
      const content = node('div', 'event-content'),
        who =
          event.drivers.map((n) => state.cars.find((c) => c.driverNumber === n)?.abbreviation || '#' + n).join(' / ') || 'TRACK';
      content.append(
        node(
          'span',
          'event-type',
          `${event.kind === 'control' ? 'RACE CONTROL' : event.kind === 'pit' ? 'PIT LANE' : 'TEAM RADIO'} · ${who}${event.lap ? ' · LAP ' + event.lap : ''}`
        ),
        node('p', '', event.message)
      );
      article.append(stamp, content);
      if (event.kind === 'radio') {
        const listen = node('button', 'listen', event.clipId ? 'Listen' : 'Clip unavailable');
        listen.disabled = !event.clipId;
        listen.onclick = () => selectClip(event.clipId);
        article.append(listen);
      }
      fragment.append(article);
    }
    if (state.events.total > state.events.items.length)
      fragment.append(
        node('p', 'placeholder', `Showing the latest ${state.events.items.length} events. Select a driver to narrow the list.`)
      );
    ui['event-list'].replaceChildren(fragment);
  }

  function render(snapshot) {
    state = snapshot;
    renderTable();
    renderNotebook();
  }
  function clear() {
    state = null;
    notebookKey = '';
    rows.clear();
    ui.drivers.replaceChildren();
    ui['event-list'].replaceChildren();
  }
  return {render, clear};
}
