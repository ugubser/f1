'use strict';
const $ = selector => document.querySelector(selector);
const number = n => n.toLocaleString('en-US');
const label = site => ({
  AbuDhabi: 'Abu Dhabi', LasVegas: 'Las Vegas', Mexico: 'Mexico City', Montreal: 'Montréal',
  Spa: 'Spa-Francorchamps',
}[site.study] || site.study);
const lens = (race, index) => {
  if (index === 2) return 'Circuit';
  const mode = race.cuts[index][1];
  if (mode === 'chase') return 'On track';
  if (mode === 'onboard') return 'Onboard';
  return index ? 'Pit stop' : 'Starting grid';
};
const list = seasonReview.slice().sort((a, b) => label(a).localeCompare(label(b), 'en'));
const races = new Map(list.flatMap(site => site.races.map(race => [race.id, {site, race}])));
const years = [...new Set([...races.values()].map(({race}) => race.year))].sort();
const search = $('input');
const views = [...$('#views').children];
const dialog = $('dialog');
const circuits = $('#circuits');
const compare = $('#compare');
let current, site, second, view;

function element(tag, text) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  return el;
}

function icon(path) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('viewBox', '0 0 100 100');
  const shape = document.createElementNS(svg.namespaceURI, 'path');
  shape.setAttribute('d', path);
  svg.append(shape);
  return svg;
}

function clock(seconds) {
  const pad = value => String(value).padStart(2, '0');
  return `${pad(Math.floor(seconds / 3600))}:${pad(Math.floor(seconds / 60) % 60)}:${pad(Math.floor(seconds % 60))}`;
}

function go(race, angle = view, other = second) {
  const suffix = other ? '/' + other.id : '';
  location.hash = race.id + (angle || suffix ? ['/start', '/pit', '/circuit'][angle] + suffix : '');
}

function switchSite(next) {
  const selected = next.races.find(r => r.year === current.year) || next.races.at(-1);
  const paired = next.races.find(r => r !== selected && r.year === second?.year);
  search.value = '';
  filter();
  go(selected, view, paired || null);
}

function tidy(s) {
  return s.normalize('NFD').replace(/\p{Mark}/gu, '').toLowerCase().replace(/\s+/g, '');
}

function filter() {
  const term = tidy(search.value);
  for (const b of circuits.children) b.hidden = !tidy(b.textContent).includes(term);
  $('#empty').hidden = Boolean(circuits.querySelector('button:not([hidden])'));
}

function photo(race, shared = false) {
  const [at, , driver] = race.cuts[view] || [];
  const landmark = view === 2 && site.renders[race.report];
  const title = landmark ? landmark.landmark : lens(race, view);
  const detail = landmark ? 'Offline survey' : 'Car ' + driver;
  const year = shared ? race.year + ' · ' + second.year : String(race.year);
  const holder = element('figure');
  const button = element('button');
  button.className = 'shot';
  const image = element('img');
  image.alt = `${label(site)} ${year} · ${title} · ${detail}`;
  image.src = landmark ? 'sessions/' + landmark.image : `sessions/${race.id}-${view}.webp`;
  button.setAttribute('aria-label', 'Enlarge ' + image.alt);
  button.append(image, element('span', year), icon('M8 37V8H37M63 8H92V37M92 63V92H63M37 92H8V63'));
  const caption = element('figcaption');
  caption.append(element('strong', title), element('span', detail));
  if (!landmark) caption.append(element('time', clock(at)));
  button.onclick = () => {
    dialog.querySelector('img').src = image.src;
    dialog.querySelector('img').alt = image.alt;
    dialog.querySelector('p').textContent = image.alt + (landmark ? '' : ' · ' + clock(at));
    dialog.showModal();
  };
  holder.append(button, caption);
  return holder;
}

function describe(race) {
  const report = site.renders[race.report];
  const card = element('section');
  const heading = [race.year, 'Race ' + race.id];
  if (site.study === 'Hungaroring') heading.push(race.architecture === 'modern' ? 'Rebuilt pits' : 'Original pits');
  if (site.study === 'Mexico') heading.push(race.architecture === 'modern' ? 'Roofed stadium' : 'Open-air stadium');
  if (site.study === 'Shanghai') heading.push(`${race.survey === 11245 ? 2026 : 2024} survey`);
  card.append(element('h2', heading.join(' · ')));
  const stats = element('dl');
  for (const [name, value] of [
    ['Entries', race.cars],
    ['Grid marks', race.marks || 'Original'],
    ['Stops on apron', race.stops ? `${race.apron} / ${race.stops}` : '—'],
  ]) {
    const item = element('div');
    item.append(element('dt', name), element('dd', value));
    stats.append(item);
  }
  card.append(stats);
  const notes = [];
  if (!race.marks) {
    notes.push(race.anchors
      ? 'The opening samples are bunched together. This replay keeps the original painted grid.'
      : 'No standing grid could be confirmed. This replay keeps the original painted grid.');
  } else if (race.anchors > race.marks) {
    notes.push(`The replay uses ${race.marks} of ${race.anchors} suggested positions after checking spacing and distance from the grid.`);
  }
  if (race.drivers < race.cars) notes.push(`${race.drivers} entries have position samples in the replay window.`);
  if (race.pit !== 'available') notes.push('Pit data was unavailable for this review.');
  if (race.offsite) notes.push(`${race.offsite} stop estimates have no usable position on the surveyed roads.`);
  if (race.outside) notes.push(`${race.outside === 1 ? 'One stop falls' : race.outside + ' stops fall'} outside the checked apron. The car stays on its recorded line.`);
  if (race.id === 11245) notes.push('This survey has no pit trace.');
  if (race.id === 11342) notes.push('The source repeatedly jumps to a remote position. Some cars disappear until their next usable sample.');
  if (notes.length) card.append(element('p', notes.join(' ')));
  const link = element('a', `${number(report.frames)} camera frames · ${number(report.contacts)} wheel checks ↗`);
  link.href = `${site.study}/${race.report}`;
  card.append(link);
  return card;
}

function render() {
  if (dialog.open) dialog.close();
  const [id, angle, pair] = location.hash.slice(1).split('/');
  ({site, race: current} = races.get(Number(id)) || races.get(9644) || races.values().next().value);
  second = site.races.find(r => r.id === Number(pair) && r !== current);
  view = angle === 'circuit' ? 2 : angle === 'pit' ? 1 : 0;
  const selection = second ? [current, second] : [current];
  $('h1').textContent = label(site);
  document.title = `${label(site)} ${selection.map(r => r.year).join(' / ')} · F1 Replay`;
  const selected = circuits.children[list.indexOf(site)];
  for (const button of circuits.children) button.setAttribute('aria-current', String(button === selected));
  if (selected.hidden) {
    search.value = '';
    filter();
  }
  if (selected.offsetTop < circuits.offsetTop + circuits.scrollTop || selected.offsetTop + selected.offsetHeight > circuits.offsetTop + circuits.scrollTop + circuits.clientHeight)
    circuits.scrollTop = selected.offsetTop - circuits.offsetTop - (circuits.clientHeight - selected.offsetHeight) / 2;
  $('#mobile').value = site.slug;
  for (const button of $('#years').children) {
    const race = site.races.find(r => String(r.year) === button.textContent);
    button.disabled = !race;
    button.setAttribute('aria-pressed', String(race === current));
    button.onclick = () => go(race, view, race === second ? current : second);
  }
  views.forEach((button, i) => {
    button.textContent = second && lens(second, i) !== lens(current, i)
      ? (i ? 'Pit / onboard' : 'Grid / on track') : lens(current, i);
    button.setAttribute('aria-pressed', String(i === view));
    button.onclick = () => go(current, i);
  });
  $('#pair').hidden = site.races.length === 1;
  compare.setAttribute('aria-pressed', String(Boolean(second)));
  compare.textContent = second ? 'Single year' : 'Compare years';
  compare.onclick = () => go(current, view, second ? null :
    site.races.findLast(r => r.year < current.year) || site.races.find(r => r !== current));
  const other = $('#other');
  other.hidden = !second;
  other.replaceChildren(...site.races.filter(r => r !== current).map(r => new Option(r.year, r.id, false, r === second)));
  other.onchange = () => go(current, view, races.get(Number(other.value)).race);
  const shared = view === 2 && second?.report === current.report;
  $('#photos').replaceChildren(...(shared ? [photo(current, true)] : selection.map(race => photo(race))));
  $('#checks').replaceChildren(...selection.map(describe));
  $('#study').href = `${site.study}/index.html`;
  $('#geometry').href = `${site.study}/geometry.json`;
}

for (const item of list) {
  const button = element('button');
  button.append(icon(item.outline), label(item));
  button.onclick = () => switchSite(item);
  circuits.append(button);
  $('#mobile').add(new Option(label(item), item.slug));
}
$('#mobile').onchange = event => switchSite(list.find(item => item.slug === event.target.value));
for (const year of years) $('#years').append(element('button', year));
$('#totals').textContent = `${list.length} circuits · ${races.size} races`;
const reports = list.flatMap(item => Object.values(item.renders));
const sum = key => number(reports.reduce((n, report) => n + report[key], 0));
$('#coverage').textContent = `The ${reports.length} inspections cover ${sum('frames')} camera frames and ${sum('contacts')} wheel contacts.`;
search.oninput = filter;
dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
document.addEventListener('keydown', event => {
  if (event.ctrlKey || event.altKey || event.metaKey || dialog.open) return;
  if (event.target === search) {
    if (event.key === 'Enter') circuits.querySelector('button:not([hidden])')?.click();
    if (event.key === 'Escape') {
      search.value = '';
      filter();
      search.blur();
    }
  } else if (event.key === '/' && search.offsetWidth) {
    event.preventDefault();
    search.focus();
  } else if (circuits.contains(event.target) && ['ArrowDown', 'ArrowUp'].includes(event.key)) {
    event.preventDefault();
    const buttons = [...circuits.querySelectorAll('button:not([hidden])')];
    const delta = event.key === 'ArrowDown' ? 1 : -1;
    buttons[(buttons.indexOf(event.target) + buttons.length + delta) % buttons.length]?.focus();
  }
});
window.addEventListener('hashchange', render);
render();
