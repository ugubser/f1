// Classic script so a checked-out study opens in a browser without a server.
const element = (id) => document.getElementById(id);
const {study, versions, stations, rebuild} = JSON.parse(element('pairing').textContent);
const press = (button, active) => button.setAttribute('aria-pressed', String(active));
const slider = element('slide');
const film = element('film');
const renders = study === 'Monaco' ? '../../../monaco/output' : '../../output/' + study;
const modes = {
  road: {
    labels: ['Before', 'Split', 'After'],
    names: ['Godot ' + versions[0], 'Godot ' + versions[1]],
    views: stations.map((row, i) => [row[2], row[3], 'images/before-' + (i + 1) + '.jpg', 'images/after-' + (i + 1) + '.jpg']),
  },
  fixed: {
    labels: ['Blender', 'Split', 'Godot'],
    names: ['Blender · Cycles', 'Godot ' + versions[1]],
    views: stations.map((row, i) => [
      i === 5 ? 'Aerial' : row[2], row[4],
      renders + '/view-' + String(1 + i * 24).padStart(4, '0') + '.png',
      'images/preset-' + (i + 1) + '.jpg',
    ]),
  },
};
if (rebuild) {
  const [a, b] = rebuild.years;
  modes.rebuild = {
    labels: [a, 'Split', b],
    names: [a + ' · Godot', b + ' · Godot'],
    views: rebuild.views.map(([preset, name, description]) => [
      name, description, 'images/preset-' + a + '-' + preset + '.jpg', 'images/preset-' + b + '-' + preset + '.jpg',
    ]),
  };
}
let mode = modes.road;
let position = 2;
let version = 2;

function selection(value) {
  version = value;
  ['first', 'both', 'last'].forEach((name, i) => {
    element(name).textContent = mode.labels[i];
    press(element(name), version === i);
  });
  slider.hidden = element('divider').hidden = version !== 1;
  const percent = version === 1 ? slider.value : version === 0 ? 100 : 0;
  element('stage').style.setProperty('--at', percent + '%');
  const [a, b] = mode.names;
  element('note').textContent = [a, a + '  /  ' + b, b + ' · High'][version];
}

function selectPosition(index) {
  position = index;
  const [, title, before, after] = mode.views[index];
  element('current').src = after;
  element('old').src = before;
  element('current').alt = title + ', ' + mode.names[1];
  element('old').alt = title + ', ' + mode.names[0];
  element('label').textContent = title;
  Array.from(film.children).forEach((button, i) => press(button, i === index));
}

function setMode(id) {
  mode = modes[id];
  for (const key of Object.keys(modes)) press(element(key), key === id);
  film.replaceChildren();
  mode.views.forEach(([name, , , after], i) => {
    const button = document.createElement('button');
    const image = new Image();
    image.alt = '';
    image.src = after;
    button.append(image, name);
    button.onclick = () => selectPosition(i);
    film.append(button);
  });
  selectPosition(Math.min(position, mode.views.length - 1));
  selection(version);
}

for (const id of Object.keys(modes)) element(id).onclick = () => setMode(id);
element('first').onclick = () => selection(0);
element('last').onclick = () => selection(2);
element('both').onclick = () => {
  slider.value = 50;
  selection(1);
};
slider.oninput = () => selection(1);
document.addEventListener('keydown', (event) => {
  if (event.target === slider || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (!['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
  event.preventDefault();
  const n = mode.views.length;
  selectPosition((position + (event.key === 'ArrowRight' ? 1 : -1) + n) % n);
  if (film.contains(event.target)) film.children[position].focus();
});
setMode('road');
