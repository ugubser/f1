// Pack the rendered frames for offline review. No external network requests.
import {execFileSync} from 'node:child_process';
import {readFileSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const cities = [
  ['Singapore', 'Anderson Bridge', 'Singapore Flyer', 'Marina Bay Sands', 'Fullerton', 'Sheares viaduct', 'Marina Bay'],
  ['Las Vegas', 'Sphere', 'Paris Las Vegas', 'Grand Prix Plaza', 'High Roller', 'Bellagio', 'Las Vegas'],
  ['Miami', 'Hard Rock Stadium', 'Starting straight', 'MIA Marina', 'Beach Club', 'Turnpike', 'Miami Gardens'],
  ['Baku', 'Absheron', 'Qala divarı', 'Qoşa Qala', 'Qız Qalası', 'Neftçilər', 'Bakı körfəzi'],
  ['Melbourne', 'Fangio straight', 'Jones and Brabham', 'Lakeside Stadium', 'Palm avenue', 'Waite chicane', 'Albert Park Lake'],
  ['Suzuka', 'Grandstand V', 'Circuit Wheel', 'The Esses', 'Grade separation', 'Spoon exit', 'Suzuka Circuit'],
  ['Shanghai', 'Flying bridges', 'First complex', 'Team pavilions', 'Anting', 'Lotus terraces', 'Shanghai International Circuit'],
  ['Montreal', 'Paddock', 'Senna corner', 'Pont des Îles', 'L’Épingle', 'Wall of Champions', 'Île Notre-Dame'],
  ['Barcelona', 'Tribuna Principal', 'Elf', 'Repsol and Seat', 'Rooftop', 'Stadium', 'Montmeló'],
  ['Spielberg', 'Start–Ziel', 'Niki Lauda', 'Hairpin', 'Steel bull', 'Rindt and pit entry', 'Murtal'],
  ['Silverstone', 'Hamilton Straight', 'The Wing', 'Village and the Loop', 'National Straight', 'Maggotts and Becketts', 'Silverstone'],
  ['Spa', 'Formula 1 pit straight', 'La Source', 'Eau Rouge', 'Raidillon', 'Double Gauche', 'Ardennes'],
  ['Hungaroring', 'Super Gold', 'First hairpin', 'Valley and overpass', 'Chicane', 'Last turn', 'Mogyoród'],
  ['Zandvoort', 'Main straight', 'Tarzan', 'Hugenholtz', 'Dunes', 'Arena', 'North Sea'],
  ['Monza', 'Rettifilo', 'Prima Variante', 'Lesmo', 'Serraglio', 'Parabolica', 'Parco di Monza'],
  ['Madrid', 'Recta de meta', 'La Bandera', 'Las Cárcavas', 'La Monumental', 'IFEMA', 'Madring'],
  ['Sepang', 'Kuala Lumpur', 'Pangkor Laut', 'Genting', 'KLIA', 'Bunga Raya', 'Sepang'],
  ['Austin', 'The grid', 'Big Red', 'The Esses', 'Grand Plaza', 'The red veil', 'Travis County'],
  ['Mexico', 'Grid', 'Tridente', 'Las eses', 'Estadio', 'Peraltada', 'Ciudad Deportiva'],
  ['Interlagos', 'Largada', 'S do Senna', 'Reta Oposta', 'Descida do Lago', 'Bico de Pato', 'Cidade Dutra'],
  ['Lusail', 'Main straight', 'Paddock Club', 'Lusail Hill', 'North loop', 'Triple right', 'Qatar'],
  ['AbuDhabi', 'Pit straight', 'Shams Tower', 'North stand', 'West chicane', 'Hotel and harbour', 'Yas Island'],
  ['Bahrain', 'Main straight', 'Sakhir Tower', 'University', 'The esses', 'Victory', 'Sakhir'],
  ['Jeddah', 'Pit straight', 'First chicane', 'Central', 'Yacht Club', 'Lagoon', 'The Corniche'],
  ['Imola', 'Torre', 'Tamburello', 'Tosa', 'Acque Minerali', 'Rivazza', 'Santerno'],
];
const out = fileURLToPath(new URL('output/', import.meta.url));
const inline = !process.argv.includes('--thread');
const embedded = process.argv.includes('--thread');
const frames = [1, 25, 49, 73, 97, 121];
const gallery = cities.map(([city, ...names], i) => names.map((name, j) => {
  const frame = String(frames[j]).padStart(4, '0');
  const png = city.replace(' ', '') + '/view-' + frame + '.png';
  const jpg = out + png.replace('.png', embedded ? '-small.jpg' : '.jpg');
  const dimension = readFileSync(out + png);
  if (dimension.readUInt32BE(16) !== 1280 || dimension.readUInt32BE(20) !== 720) {
    throw new Error('Full-size render missing for ' + png);
  }
  execFileSync('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-i', out + png,
    '-vf', embedded ? 'scale=840:-2' : 'null', '-q:v', embedded ? '4' : '2', jpg]);
  const src = inline ? 'data:image/jpeg;base64,' + readFileSync(jpg).toString('base64') : jpg;
  return '<figure data-city="'+i+'" data-view="'+j+'" '+(i+j ? 'hidden' : '')+'><img src="'+src+
    '" alt="'+name+', '+city+'"><figcaption><strong>'+name+'</strong><span>FRAME '+frame+
    '</span></figcaption></figure>';
}).join('')).join('');
const nav = cities.map(([city], i) =>
  '<button aria-pressed="'+(i===0)+'">'+city+'</button>').join('');
const shots = frames.map((frame, j) =>
  '<button title="Frame '+frame+'" aria-pressed="'+(j===0)+'">0'+(j+1)+'</button>').join('');
const page = `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Grand Prix 2024 · ${cities.length} circuit studies</title><style>
*{box-sizing:border-box}body{margin:0;font:14px/1.4 var(--font-sans,system-ui);color:var(--foreground)}
${embedded ? '' : ':root{--foreground:#eef1f6;--secondary:#242932;--muted-foreground:#a3aab5;--background:#101317;--border:#363e48;--radius:8px}body{background:var(--background);max-width:1344px;padding:clamp(10px,3vw,32px);margin:auto}h1{font-weight:520;font-size:clamp(18px,2vw,24px);margin:0 0 22px}a{color:inherit}footer{color:var(--muted-foreground);margin:24px 0;font-size:13px}'}
figure{margin:12px 0}img{display:block;width:100%;aspect-ratio:16/9;border-radius:var(--radius)}
figcaption{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:10px}
strong{font-weight:580}span{font:12px var(--font-mono,monospace);color:var(--muted-foreground)}
nav{display:grid;gap:6px;grid-template-columns:repeat(${cities.length},1fr)}
#views{grid-template-columns:repeat(6,1fr)}button{border:1px solid var(--border);background:var(--secondary);
color:var(--foreground);padding:8px 2px;font:inherit;font-size:13px;border-radius:6px;cursor:pointer}
button:hover{border-color:var(--foreground)}button[aria-pressed=true]{background:var(--foreground);color:var(--background)}
@media(max-width:440px){button{font-size:12px}nav{gap:3px}#cities{grid-template-columns:repeat(3,1fr)}span{font-size:11px}}
</style></head><body><main>
${embedded ? '' : '<h1>Grand Prix 2024 &nbsp; / &nbsp; ' + cities.length + ' circuit studies</h1>'}
<nav aria-label="Circuit" id="cities">${nav}</nav>${gallery}
<nav aria-label="Camera" id="views">${shots}</nav>
${embedded ? '' : '<footer>Use ← and → to change cameras. Use ↑ and ↓ to change circuits. In Blender, the full lap starts at frame 145.<br>Original Blender reconstructions · OpenF1 · Map data © OpenStreetMap contributors via BBBike, OpenFreeMap and OpenMapTiles · Mapzen · Tomislav Bacinger. See the included guide and credits for sources and limitations.</footer>'}
</main><script>
let city=0,view=0;
const buttons=selector=>Array.from(document.querySelectorAll(selector+' button'));
const cities=buttons('#cities'),views=buttons('#views');
function show(c,v){
  city=(c+cities.length)%cities.length;view=(v+views.length)%views.length;
  for(const f of document.querySelectorAll('figure'))f.hidden=Number(f.dataset.city)!==city||Number(f.dataset.view)!==view;
  cities.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===city)));
  views.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===view)));
}
cities.forEach((b,i)=>b.onclick=()=>show(i,0));
views.forEach((b,i)=>b.onclick=()=>show(city,i));
document.addEventListener('keydown',e=>{
 const delta={ArrowLeft:[0,-1],ArrowRight:[0,1],ArrowUp:[-1,0],ArrowDown:[1,0]}[e.key];
 if(!delta||e.altKey||e.ctrlKey||e.metaKey)return;
 e.preventDefault();show(city+delta[0],view+delta[1]);
});
</script></body></html>`;
writeFileSync(out+(embedded ? 'thread.html' : 'Review.html'), page);
