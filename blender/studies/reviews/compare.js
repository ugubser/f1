// Classic script so a checked-out study opens in a browser without a server.
const element = (id) => document.getElementById(id);
const {study, versions, stations} = JSON.parse(element('pairing').textContent);
const press = (button, active) => button.setAttribute('aria-pressed', String(active));
const slider = element('slide');
const film = element('film');
let scenery = false;
let position = 2;
let version = 2;

function selection(value) {
  version = value;
  const labels = scenery ? ['Blender', 'Split', 'Godot'] : ['Before', 'Split', 'After'];
  ['first', 'both', 'last'].forEach((name, i) => {
    element(name).textContent = labels[i];
    press(element(name), version === i);
  });
  slider.hidden = element('divider').hidden = version !== 1;
  const percent = version === 1 ? slider.value : version === 0 ? 100 : 0;
  element('stage').style.setProperty('--at', percent + '%');
  const a = scenery ? 'Blender · Cycles' : 'Godot ' + versions[0];
  const b = 'Godot ' + versions[1];
  element('note').textContent = [a, a + '  /  ' + b, b + ' · High'][version];
}

function selectPosition(index) {
  position = index;
  const title = stations[index][scenery ? 4 : 3];
  const renders = study === 'Monaco' ? '../../../monaco/output' : '../../output/' + study;
  const src = scenery
    ? renders + '/view-' + String(1 + index * 24).padStart(4, '0') + '.png'
    : 'images/before-' + (index + 1) + '.jpg';
  element('current').src = film.children[index].firstChild.src;
  element('old').src = src;
  element('current').alt = title + ', Godot ' + versions[1];
  element('old').alt = title + (scenery ? ', Blender' : ', Godot ' + versions[0]);
  element('label').textContent = title;
  Array.from(film.children).forEach((button, i) => press(button, i === index));
}

function setMode(fixed) {
  scenery = fixed;
  press(element('road'), !scenery);
  press(element('fixed'), scenery);
  film.replaceChildren();
  stations.forEach((row, i) => {
    const button = document.createElement('button');
    const image = new Image();
    image.alt = '';
    image.src = 'images/' + (scenery ? 'preset-' : 'after-') + (i + 1) + '.jpg';
    button.append(image, scenery && i === 5 ? 'Aerial' : row[2]);
    button.onclick = () => selectPosition(i);
    film.append(button);
  });
  selectPosition(position);
  selection(version);
}

element('road').onclick = () => setMode(false);
element('fixed').onclick = () => setMode(true);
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
  selectPosition((position + (event.key === 'ArrowRight' ? 1 : -1) + stations.length) % stations.length);
  if (film.contains(event.target)) film.children[position].focus();
});
setMode(false);
