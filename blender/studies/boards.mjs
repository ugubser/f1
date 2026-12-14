// Original vector lettering and shapes. Never use pixels from race footage.
// Each entry occupies a padded 4:1 tile. The gutters isolate neighbouring mipmaps.
const study = process.argv[2] ?? 'Melbourne';
const editions = {
  Imola: [6, 'EMILIA-ROMAGNA', '#ImolaGP', 'IMOLA'],
  Jeddah: [149, 'SAUDI ARABIA', '#SaudiArabianGP', 'JEDDAH'],
  Bahrain: [63, 'BAHRAIN', '#BahrainGP', 'SAKHIR'],
  AbuDhabi: [70, 'ABU DHABI', '#AbuDhabiGP', 'YAS MARINA'],
  Lusail: [150, 'QATAR', '#QatarGP', 'LUSAIL'],
  LasVegas: [152, 'LAS VEGAS', '#LasVegasGP', 'LAS VEGAS STRIP'],
  Interlagos: [14, 'SÃO PAULO', '#BrazilGP', 'JOSÉ CARLOS PACE'],
  Mexico: [65, 'MEXICO CITY', '#MexicoGP', 'HERMANOS RODRÍGUEZ'],
  Austin: [9, 'UNITED STATES', '#USGP', 'AUSTIN'],
  Singapore: [61, 'SINGAPORE', '#SingaporeGP', 'MARINA BAY'],
  Sepang: [12, 'BAHRAIN IN MALAYSIA', '#BahrainGP', 'SEPANG'],
  Baku: [144, 'AZERBAIJAN', '#AzerbaijanGP', 'BAKU'],
  Madrid: [153, 'SPANISH', '#SpanishGP', 'MADRING'],
  Monza: [39, 'ITALIAN', '#ItalianGP', 'MONZA'],
  Zandvoort: [55, 'DUTCH', '#DutchGP', 'ZANDVOORT'],
  Hungaroring: [4, 'HUNGARIAN', '#HungarianGP', 'HUNGARORING'],
  Spa: [7, 'BELGIAN', '#BelgianGP', 'SPA-FRANCORCHAMPS'],
  Silverstone: [2, 'BRITISH', '#BritishGP', 'SILVERSTONE'],
  Spielberg: [19, 'AUSTRIAN', '#AustrianGP', 'RED BULL RING'],
  Barcelona: [15, 'SPANISH', '#SpanishGP', 'BARCELONA-CATALUNYA'],
  Monaco: [22, 'MONACO', '#MonacoGP', 'MONTE-CARLO'],
  Melbourne: [10, 'AUSTRALIAN', '#AusGP', 'ALBERT  PARK'],
  Montreal: [23, 'CANADIAN', '#CanadianGP', 'GILLES VILLENEUVE'],
  Miami: [151, 'MIAMI', '#MiamiGP', 'MIAMI GARDENS'],
  Shanghai: [49, 'CHINESE', '#ChineseGP', '上 海 国 际 赛 车 场'],
  Suzuka: [46, 'JAPANESE', '#JapaneseGP', '鈴 鹿 サ ー キ ッ ト'],
};
if (!Object.hasOwn(editions, study)) throw Error('Unknown event artwork');
const [id, event, hashtag, localName] = editions[study];
const {default: circuit} = await import('../../public/circuits/' + id + '.js');
const china = study === 'Shanghai';
const imola = study === 'Imola';
const sakhir = study === 'Bahrain';
const corniche = study === 'Jeddah';
const yas = study === 'AbuDhabi';
const lusail = study === 'Lusail';
const vegas = study === 'LasVegas';
const paulista = study === 'Interlagos';
const mexico = study === 'Mexico';
const texas = study === 'Austin';
const bay = study === 'Singapore';
const baku = study === 'Baku';
const madrid = study === 'Madrid';
const sepang = study === 'Sepang';
const season26 = madrid || sepang;
const italy = study === 'Monza';
const dutch = study === 'Zandvoort';
const hungary = study === 'Hungaroring';
const belgium = study === 'Spa';
const britain = study === 'Silverstone';
const austria = study === 'Spielberg';
const spain = study === 'Barcelona';
const japan = study === 'Suzuka';
const albert = study === 'Melbourne';
const florida = study === 'Miami';
const canada = study === 'Montreal';
const monaco = study === 'Monaco';
const title = canada ? 'MONTRÉAL' : vegas || yas ? event : study.toUpperCase();
import {createRequire} from 'node:module';
import {writeFileSync} from 'node:fs';
const {createCanvas} = createRequire(import.meta.url)('@napi-rs/canvas');
// Larger fields and venues with extra event art need more slots. Keep both
// dimensions under 4096 and preserve earlier studies' UV coordinates.
const [columns, rows] = imola ? [4, 10] : corniche || sakhir || yas || lusail || vegas || season26 || mexico || paulista ? [3, 13] : [2, 16];
const surface = createCanvas(1024 * columns, 256 * rows);
const c = surface.getContext('2d');
const slots = {};
const sans = 'Liberation Sans',
  serif = 'Liberation Serif';
const rect = (x, y, w, h, color) => {
  c.fillStyle = color;
  c.fillRect(x, y, w, h);
};
function tile(name, bg) {
  const i = Object.keys(slots).length;
  if (i >= columns * rows || slots[name]) throw new Error(name);
  const x = (i % columns) * 1024,
    y = Math.floor(i / columns) * 256;
  slots[name] = [
    (x + 16) / surface.width, (y + 12) / surface.height, 992 / surface.width, 232 / surface.height,
  ];
  c.setTransform(1, 0, 0, 1, x, y);
  rect(0, 0, 1024, 256, bg);
}
function text(label, x, y, height, width, color, face = sans, style = 'bold') {
  c.save();
  c.fillStyle = color;
  c.font = style + ' ' + height + 'px "' + face + '"';
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.translate(x, y);
  c.scale(width / c.measureText(label).width, 1);
  c.fillText(label, 0, 0);
  c.restore();
}
function polygon(points, color) {
  c.beginPath();
  for (const [x, y] of points) c.lineTo(x, y);
  c.closePath();
  c.fillStyle = color;
  c.fill();
}
function disk(x, y, r, color) {
  c.fillStyle = color;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.fill();
}
function star(x, y, r, color) {
  polygon(
    Array.from({length: 10}, (_, i) => {
      const t = Math.PI * (0.2 * i - 0.5),
        d = i % 2 ? r * 0.41 : r;
      return [x + d * Math.cos(t), y + d * Math.sin(t)];
    }),
    color,
  );
}
const watch = '#00603c',
  gold = '#ffdb31',
  red = '#da001c',
  yellow = '#ffdf00',
  snow = '#fffefd';
function oilBoard() {
  tile('oil', snow);
  for (const [word, y, color] of [['LIQUI', 12, '#0a3786'], ['MOLY', 128, '#d92329']]) {
    rect(279, y, 466, 115, color);
    text(word, 512, y + 55, 137, 445, snow);
  }
}
tile('time', watch);
for (let j = -2; j <= 2; j++) {
  const x = 512 + j * 44,
    y = 32 + j * j * 4;
  polygon(
    [
      [x, y],
      [515 + j * 24, 96],
      [508 + j * 24, 96],
    ],
    gold,
  );
  disk(x, y, 7, gold);
}
rect(464, 90, 96, 7, gold);
rect(470, 101, 84, 4, gold);
text('ROLEX', 512, 170, 137, 578, gold, serif);
tile('tyre', yellow);
rect(144, 55, 683, 25, red);
rect(144, 57, 47, 138, red);
rect(145, 97, 110, 21, red);
rect(205, 61, 48, 55, red);
text('IRELLI', 548, 145, 149, 565, red);
tile('energy', '#0089c6');
const band = c.createLinearGradient(0, 0, 1024, 0);
for (const [x, v] of [
  [0, '#009dda'],
  [0.45, '#0086cc'],
  [0.96, '#75c430'],
])
  band.addColorStop(x, v);
rect(0, 0, 1024, 256, band);
text('aramco', 512, 113, 226, 778, snow, sans, 'normal');
if (imola) {
  tile('city', '#171a22');
  const flag = ['#068052', snow, '#dc1a2a'];
  for (let i = 0; i < 3; i++) polygon([
    [71 + i * 52, 194], [117 + i * 52, 194], [188 + i * 52, 62], [141 + i * 52, 62],
  ], flag[i]);
  text('IMOLA', 642, 106, 161, 565, snow, sans, 'italic bold');
  text('AUTODROMO ENZO E DINO FERRARI', 626, 199, 34, 572, snow);
  tile('banner', '#15161e');
  text('Made in Italy is simply extraordinary', 503, 106, 92, 865, snow, serif, 'italic');
  for (let i = 0; i < 3; i++) rect(340 + i * 114, 187, 114, 9, flag[i]);
  tile('tower', '#12161b');
  text('madeinitaly.gov.it', 489, 119, 147, 761, snow, sans, 'normal');
  tile('ribbon', '#f8f8f5');
  text('MADE IN ITALY', 523, 104, 147, 845, '#143f36', sans, 'italic bold');
  for (let i = 0; i < 3; i++) rect(92 + i * 280, 185, 280, 21, flag[i]);
  tile('park', '#1c5642');
  text('ACQUE MINERALI', 512, 107, 135, 857, snow);
  text('P A R C O     •     I M O L A', 512, 200, 34, 512, snow);
  tile('pit', '#f8f7ed');
  text('BOX', 278, 116, 181, 323, '#1d222d', sans, 'italic bold');
  polygon([[520, 101], [734, 101], [687, 37], [762, 37], [871, 129],
           [729, 219], [654, 219], [732, 156], [499, 156]], red);
  tile('black', '#17171a');
  text('P ZERO', 512, 115, 185, 691, yellow, sans, 'italic bold');
  tile('senna', '#20311f');
  text('AYRTON SENNA', 512, 90, 119, 737, '#f0dc7c', serif);
  text('1 9 6 0     –     1 9 9 4', 512, 185, 52, 343, snow, serif);
  tile('race', '#151820');
  text('F1    24', 507, 125, 195, 587, snow, sans, 'italic bold');
} else if (corniche) {
  const purple = '#542294';
  tile('city', purple);
  text('stc', 512, 115, 237, 395, snow);
  rect(671, 141, 28, 29, '#ff5a6b');
  tile('banner', '#2f1357');
  text('stc', 152, 118, 181, 220, snow);
  text('SAUDI ARABIAN', 611, 86, 83, 534, snow, sans, 'italic bold');
  text('GRAND PRIX', 579, 171, 86, 468, snow, sans, 'italic bold');
  tile('black', '#17151c');
  text('P ZERO', 512, 116, 184, 642, yellow, sans, 'italic bold');
  tile('corniche', '#202331');
  // Infield identity on the escape road at the Corniche mosque.
  for (const [i, j] of [[0, 0], [1, 1], [2, 0], [3, 1], [4, 0]]) {
    rect(103 + i * 48, 39 + j * 42, i < 2 ? 48 : 38, 42, snow);
  }
  rect(151, 121, 48, 96, snow);
  text('JEDDAH', 459, 73, 70, 225, snow);
  text('CORNICHE CIRCUIT', 623, 135, 66, 555, snow);
  rect(349, 186, 454, 9, snow);
  rect(822, 186, 74, 9, snow);
  tile('seaair', '#084a47');
  text('S A U D I A', 477, 115, 174, 699, '#eee5c1', serif);
  tile('view', '#481a67');
  const ribbon = ['#f63888', '#f9ae47', '#358fee', '#41d7ca'];
  for (let j = 0; j < 4; j++) {
    c.beginPath();
    c.moveTo(-39, 260 - 31 * j);
    c.bezierCurveTo(329, 380 - 69 * j, 451, -120 + 64 * j, 1098, 183 - 57 * j);
    c.lineWidth = 27;
    c.strokeStyle = ribbon[j];
    c.stroke();
  }
  text('JEDDAH', 510, 124, 146, 736, snow, sans, 'italic bold');
  tile('lagoon', '#153238');
  text('S A U D I   A R A B I A', 511, 124, 116, 941, snow);
  tile('timing', '#15121f');
  for (let i = 0; i < 9; i++) {
    const x = 78 + 100 * i;
    rect(x, 24, 59, 196, '#2f293e');
    for (let j = 0; j < 5; j++)
      rect(x + 4, 30 + j * 38, 51, 21, ((j + i * 3) % 8) < 2 ? '#c367c9' : '#cde8ea');
  }
} else if (sakhir) {
  const midnight = '#191825';
  tile('city', midnight);
  for (let i = 0; i < 6; i++) {
    const y = 60 + 22 * i;
    polygon([[90, y], [230, y + 5], [215 - i * 5, y + 15], [85, y + 9]], '#d91b3d');
  }
  text('BAHRAIN', 592, 107, 117, 609, snow, sans, 'italic bold');
  text('INTERNATIONAL  CIRCUIT', 577, 190, 36, 612, '#dbdbde');
  tile('gulf', midnight);
  text('GULF AIR', 512, 121, 196, 738, snow, sans, 'normal');
  tile('years', midnight);
  text('GULF AIR', 406, 119, 182, 622, snow, sans, 'normal');
  text('20', 852, 92, 135, 150, '#dc2848', sans, 'italic');
  text('Y E A R S', 851, 185, 42, 143, snow);
  tile('black', '#131318');
  text('P ZERO', 512, 119, 180, 580, yellow, sans, 'italic bold');
  tile('beyon', '#1b1847');
  text('Beyon', 511, 112, 185, 618, snow, sans, 'normal');
  tile('timing', midnight);
  for (let j = 0; j < 8; j++) {
    const x = 67 + 114 * j;
    rect(x, 43, 53, 170, j % 2 ? '#e29134' : '#d6ebf7');
    rect(x, 43 + j % 3 * 56, 53, 48, midnight);
  }
} else if (yas) {
  tile('city', '#073642');
  const turquoise = '#15cdce';
  for (const [x, y, r] of [[104, 81, 91], [270, 100, 64], [170, 174, 44]]) {
    c.beginPath();
    c.moveTo(x, y + r * 0.55);
    c.quadraticCurveTo(x + r, y - r, x + 2 * r, y - r * 0.15);
    c.quadraticCurveTo(x + r * 0.86, y - 0.33 * r, x + r * 0.34, y + r * 0.82);
    c.closePath();
    c.fillStyle = turquoise;
    c.fill();
  }
  text('YAS MARINA', 642, 102, 118, 532, snow, sans, 'italic bold');
  text('C I R C U I T', 642, 195, 59, 480, turquoise);
  tile('etihad', '#212227');
  text('E T I H A D', 507, 110, 188, 815, snow, sans, 'normal');
  text('A I R W A Y S', 523, 204, 41, 351, '#ecbb6b');
  tile('visit', '#f5f2fc');
  text('Experience', 512, 76, 73, 453, '#24314b', serif, 'italic');
  text('ABU DHABI', 512, 161, 121, 705, '#25304b');
  tile('globe', '#191c21');
  text('Globant', 454, 119, 172, 603, snow, sans, 'normal');
  polygon([[776, 59], [850, 59], [902, 125], [850, 191], [776, 191], [830, 125]], '#c0d947');
  tile('aldar', '#f1f1f0');
  text('ΛLDAR', 516, 122, 186, 566, '#26252c', sans, 'normal');
  tile('aldarDark', '#232127');
  text('ΛLDAR', 516, 122, 186, 566, snow, sans, 'normal');
  tile('xrg', '#181833');
  text('XRG', 510, 116, 159, 572, '#ebdf1a', sans, 'italic');
  tile('black', '#131318');
  text('P ZERO', 512, 119, 180, 580, yellow, sans, 'italic bold');
} else if (lusail) {
  tile('city', '#611133');
  for (let i = 0; i < 6; i++) {
    const x = 78 + 30 * i;
    const y = i % 2 === 0 ? 83 : 120;
    polygon([[x, y], [x + 39, y - 39], [x + 78, y], [x + 39, y + 39]],
      ['#ec6d1c', '#c42845', '#de1563', '#53b8c0', '#0980b7', '#252c74'][i]);
  }
  text('L U S A I L', 638, 94, 150, 582, snow, sans, 'italic bold');
  text('INTERNATIONAL CIRCUIT', 624, 191, 41, 569, snow);
  tile('doha', '#761034');
  text('FLY TO DOHA', 508, 123, 170, 887, snow);
  tile('airline', '#151625');
  text("WORLD’S BEST AIRLINE", 519, 123, 165, 912, snow);
  tile('globe', '#191c21');
  text('Globant', 454, 119, 172, 603, snow, sans, 'normal');
  polygon([[776, 59], [850, 59], [902, 125], [850, 191], [776, 191], [830, 125]], '#c0d947');
  tile('auto24', '#141419');
  text('QatarGP', 550, 118, 188, 648, snow, sans, 'italic bold');
  rect(125, 58, 89, 34, '#e52e36');
  rect(104, 101, 89, 34, '#e52e36');
  rect(83, 144, 89, 34, '#e52e36');
  tile('visitqa', '#360452');
  text('VISIT', 342, 124, 145, 300, snow, sans, 'normal');
  text('QATAR', 690, 123, 164, 374, snow);
} else if (vegas) {
  // Draw the race-week graphics on a shared sheet. The narrow violet
  // direction arrows also mark the alternating changes of side at T7–9.
  tile('city', '#221c37');
  for (let i = 0; i < 6; ++i) {
    const x = 731 + 39 * i;
    polygon([[x - 114, 19], [x, 19], [x + 64, 128], [x, 237], [x - 114, 237], [x - 50, 128]],
      ['#34276b', '#722153', '#a93d88', '#e14b89', '#753f93', '#2496d1'][i]);
  }
  text('LAS VEGAS', 341, 91, 102, 548, snow, sans, 'italic bold');
  text('G R A N D   P R I X', 328, 177, 67, 546, '#f990d9');
  tile('mobile', '#cc0065');
  text('T', 189, 133, 207, 137, snow, serif);
  rect(94, 132, 27, 25, snow);
  rect(253, 132, 27, 25, snow);
  text('T-MOBILE', 556, 81, 87, 428, snow);
  text('FOR BUSINESS', 605, 169, 87, 531, snow);
  tile('globe', '#202027');
  text('Globant', 443, 118, 188, 561, snow, sans, 'normal');
  polygon([[744, 44], [841, 44], [910, 128], [841, 212], [744, 212], [817, 128]], '#b8cd3e');
  tile('battery', '#141418');
  const copper = c.createLinearGradient(0, 32, 0, 240);
  for (const [x, shade] of [[0, '#954326'], [.43, '#f4b985'], [.69, '#c87544'], [1, '#6d2d18']])
    copper.addColorStop(x, shade);
  rect(58, 86, 37, 88, copper);
  rect(88, 41, 210, 176, copper);
  text('DURACELL', 650, 124, 144, 571, snow);
  tile('bull', '#19203b');
  text('Red Bull', 325, 121, 141, 507, '#ed153d');
  disk(743, 125, 88, '#ffcf16');
  for (const side of [-1, 1]) {
    const animal = [[4, 163], [36, 123], [46, 78], [108, 64], [158, 93], [126, 99],
      [167, 158], [102, 117], [60, 142], [92, 165], [34, 157], [18, 172]];
    polygon(animal.map(([x, y]) => [743 + side * x, y]), '#e80831');
  }
  tile('volcan', '#141015');
  text('VOLCÁN', 335, 114, 155, 494, '#fa3326');
  text('TEQUILA', 765, 134, 76, 299, '#ff5030', serif);
  tile('club', '#171924');
  text('B E L L A G I O', 512, 88, 120, 672, '#e9c598', serif, 'normal');
  text('F O U N T A I N   C L U B', 512, 189, 43, 585, snow);
  tile('wing', '#101124');
  for (let i = 0; i < 2; i++) {
    polygon([[55 + i * 82, 189], [217 + i * 82, 46], [745 - i * 32, 46],
      [692 - i * 32, 88], [244 + i * 82, 88], [120 + i * 82, 189]], '#fd172f');
  }
  polygon([[521, 190], [682, 46], [878, 46], [742, 190]], '#fd172f');
  tile('neon', '#101128');
  for (let i = 0; i < 11; i++) {
    const x = 26 + 87 * i;
    polygon([[x, 15], [x + 53, 15], [x + 134, 128], [x + 53, 241], [x, 241], [x + 81, 128]],
      ['#34276b', '#a93d88', '#e14b89', '#2496d1', '#302c60', '#34276b'][i % 6]);
  }
} else if (paulista) {
  tile('city', '#111923');
  polygon([[32, 131], [190, 22], [347, 131], [190, 226]], '#ffdb24');
  disk(190, 128, 76, '#183c96');
  for (const [i, shade] of [snow, '#43ad72', '#ffdb24'].entries()) {
    c.beginPath();
    c.moveTo(60, 103 + 15 * i);
    c.bezierCurveTo(178, 63 + 15 * i, 150, 188 + 15 * i, 323, 127 + 15 * i);
    c.lineWidth = 14;
    c.strokeStyle = shade;
    c.stroke();
  }
  text('I N T E R L A G O S', 665, 84, 105, 582, snow, sans, 'italic bold');
  text('AUTÓDROMO JOSÉ CARLOS PACE', 664, 172, 50, 581, '#dfefdf');
  tile('senna', '#1c3a58');
  text('S', 165, 114, 253, 184, '#f9d500', sans, 'italic bold');
  text('SENNA', 579, 111, 194, 596, snow, sans, 'italic bold');
  rect(266, 201, 555, 9, '#f9d500');
  tile('village', '#108150');
  star(143, 122, 99, snow);
  star(143, 122, 88, red);
  text('Heineken', 588, 78, 118, 569, snow, serif);
  text('V I L L A G E', 585, 181, 63, 433, snow);
  tile('number', '#283042');
  for (let j = 0; j < 24; j++) text(String(j).padStart(2, '0'), 36.6 + j * 41.33, 124, 123, 34, snow);
  tile('ribbons', '#14408c');
  for (const [i, shade] of ['#087d4d', '#ffe900', '#f1f1ea', '#278549'].entries()) {
    const x = 260 * i;
    polygon([[x - 138, 0], [x + 13, 0], [x + 239, 256], [x + 88, 256]], shade);
  }
  tile('compute', '#393677');
  text('aws', 496, 91, 182, 372, snow, sans, 'normal');
  c.beginPath();
  c.moveTo(306, 166);
  c.quadraticCurveTo(510, 249, 720, 163);
  c.quadraticCurveTo(525, 286, 306, 166);
  c.fillStyle = '#ffa942';
  c.fill();
  polygon([[689, 163], [734, 151], [724, 187]], '#ffa942');
  tile('paulo', '#242326');
  text('SÃO PAULO', 511, 115, 174, 910, snow, sans, 'italic bold');
} else if (mexico) {
  tile('city', '#17191a');
  for (const [i, tint] of ['#00865d', snow, red].entries()) {
    polygon([[48 + i * 59, 181], [90 + i * 59, 64], [143 + i * 59, 64], [101 + i * 59, 181]], tint);
  }
  text('A U T Ó D R O M O', 608, 72, 58, 530, snow, sans, 'italic bold');
  text('HERMANOS RODRÍGUEZ', 610, 159, 95, 680, snow, sans, 'italic bold');
  tile('motor', '#141727');
  disk(159, 126, 101, snow);
  polygon([[87, 171], [125, 64], [160, 146], [194, 64], [232, 171],
           [204, 143], [185, 138], [160, 177], [136, 138], [110, 143]], '#141727');
  text('motorola', 607, 124, 170, 609, snow, sans, 'normal');
  tile('foro', '#253a66');
  text('ESTADIO', 178, 125, 91, 263, snow);
  for (const a of [-0.95, -0.33, 0.33, 0.95]) {
    polygon([[393, 202], [393 + 142 * Math.sin(a), 197 - 149 * Math.cos(a)],
             [414 + 142 * Math.sin(a), 195 - 132 * Math.cos(a)]], '#ef831d');
  }
  text('GNP', 711, 89, 149, 370, snow, serif);
  text('S E G U R O S', 716, 193, 51, 359, snow);
  tile('track', '#00783a');
  text('Heineken', 512, 121, 219, 904, snow, serif);
  tile('ribbon', '#181923');
  for (let i = 0; i < 5; i++) {
    const x = 121 + i * 197;
    const hues = ['#006f51', '#e13b49', '#ffb225', '#1493ad', '#a23479'];
    for (let j = 0; j < 12; j++) {
      const a = j * Math.PI / 6;
      const pt = (r, t) => [x + r * Math.cos(t), 128 + r * Math.sin(t)];
      polygon([pt(46, a), pt(78, a - .16), pt(100, a), pt(78, a + .16)], hues[(i + (j % 2)) % 5]);
    }
    disk(x, 128, 52, snow);
    disk(x - 24, 122, 16, '#171923');
    disk(x + 24, 122, 16, '#171923');
    for (let t = -2; t <= 2; t++) rect(x + t * 11, 161, 8, 25, snow);
    polygon([[x, 135], [x - 7, 151], [x + 7, 151]], '#171923');
  }
  tile('paddock', snow);
  text('PADDOCK CLUB', 508, 121, 119, 868, '#28262b', sans, 'italic bold');
  rect(33, 197, 958, 7, red);
  tile('tag', '#17171b');
  text(hashtag, 512, 122, 191, 707, snow, sans, 'italic bold');
  tile('number', '#272a30');
  for (let i = 0; i < 33; i++) text(i + 1, 31 + i * 30, 124, 120, 25, snow);
} else if (texas) {
  tile('city', '#f3efe8');
  // The red track ribbon over the grand plaza entrance.
  c.beginPath();
  c.moveTo(40, 146);
  c.bezierCurveTo(235, -28, 219, 77, 220, 91);
  c.bezierCurveTo(265, 93, 178, 161, 331, 173);
  c.bezierCurveTo(159, 210, 208, 134, 182, 118);
  c.bezierCurveTo(178, 62, 97, 129, 40, 146);
  c.fillStyle = '#d33226';
  c.fill();
  star(152, 160, 49, '#182136');
  text('CIRCUIT', 664, 86, 122, 557, '#182136', sans, 'italic bold');
  text('OF THE AMERICAS', 664, 176, 55, 552, '#182136');
} else if (sepang) {
  tile('city', '#008c80');
  text('S E P A N G', 512, 94, 145, 768, snow, sans, 'italic bold');
  text('INTERNATIONAL  CIRCUIT', 512, 192, 55, 772, snow);
  tile('gulf', '#14202b');
  text('GULF AIR', 510, 116, 183, 754, '#f7f4ed', serif, 'normal');
  tile('gp', '#151324');
  text('BAHRAIN GRAND PRIX', 512, 84, 103, 857, snow, sans, 'italic bold');
  text('IN MALAYSIA', 512, 180, 89, 655, snow, sans, 'italic bold');
  tile('fashion', '#231c35');
  text('LOUIS VUITTON', 512, 123, 139, 858, '#ffdec1');
  tile('computer', '#e20017');
  text('Lenovo', 512, 125, 194, 715, snow);
  tile('petronas', '#009b91');
  text('PETRONAS', 504, 120, 147, 807, snow);
} else if (baku) {
  tile('city', '#232055');
  for (const [i, color] of ['#2cbbd9', '#e82e56', '#30a676'].entries()) {
    c.strokeStyle = color;
    c.lineWidth = 19;
    c.beginPath();
    c.moveTo(54 + i * 53, 213);
    c.bezierCurveTo(145 + i * 53, 159, 50 + i * 53, 86, 154 + i * 53, 40);
    c.stroke();
  }
  text('B A K U', 614, 90, 125, 591, snow);
  text('CITY CIRCUIT', 616, 188, 66, 584, snow, sans, 'normal');
} else if (madrid) {
  tile('city', '#171322');
  text('MADRING', 525, 136, 172, 773, snow, sans, 'italic bold');
  polygon([[91, 71], [150, 40], [180, 40], [125, 73]], red);
  tile('ifema', '#1a506c');
  text('IFEMA', 280, 125, 166, 398, snow);
  text('MADRID', 731, 122, 129, 418, snow, sans, 'normal');
  tile('fashion', '#211932');
  text('LOUIS VUITTON', 512, 123, 139, 858, '#ffdcb2');
  tile('express', '#087dc1');
  text('AMERICAN EXPRESS', 512, 125, 126, 910, snow);
  tile('santander', '#da0922');
  disk(155, 155, 49, snow);
  polygon([[102, 157], [167, 37], [153, 109], [192, 75], [183, 168]], snow);
  text('Santander', 597, 119, 171, 702, snow, sans, 'normal');
  tile('computer', '#e20017');
  text('Lenovo', 512, 125, 194, 715, snow);
  tile('gp', '#0d1119');
  text('GRAN PREMIO DE ESPAÑA', 514, 118, 105, 856, snow, sans, 'italic bold');
} else if (bay) {
  tile('city', '#122653');
  for (let i = 0; i < 3; i++) {
    const x = 24 + 33 * i;
    polygon([[x, 49], [x + 27, 49], [x + 100, 165], [x + 78, 165]], '#fbb737');
  }
  polygon([[62, 177], [166, 177], [207, 135], [195, 176], [236, 179], [145, 207]], '#fbb737');
  text('SINGAPORE AIRLINES', 619, 124, 118, 717, snow, sans, 'normal');
} else if (italy) {
  tile('city', '#73c490');
  for (const [y, color] of [[121, '#008f56'], [140, snow], [159, '#d71d38']]) {
    c.strokeStyle = color;
    c.lineWidth = 15;
    c.beginPath();
    c.moveTo(28, y + 9);
    c.bezierCurveTo(78, y - 7, 82, y - 111, 183, y - 50);
    c.quadraticCurveTo(252, y, 297, y - 77);
    c.stroke();
  }
  text('A U T O D R O M O', 660, 81, 74, 546, snow, sans, 'italic bold');
  text('MONZA', 664, 174, 102, 550, snow, sans, 'italic bold');
} else if (dutch) {
  tile('city', '#16181c');
  for (let j = 0; j < 3; j++) {
    const x = 63 + j * 65;
    polygon([[x, 162], [x + 58, 74], [x + 102, 74], [x + 42, 162]], '#f77122');
  }
  text('CIRCUIT', 430, 72, 61, 262, snow, sans, 'italic bold');
  text('ZANDVOORT', 606, 161, 121, 633, snow, sans, 'italic bold');
} else if (hungary) {
  tile('city', '#f4f4f0');
  for (const [i, shade] of ['#cd1638', '#85858a', '#138244'].entries()) {
    const x = 95 + i * 53;
    polygon([[x, 69], [x + 43, 69], [x - 4, 185], [x - 47, 185]], shade);
  }
  text('HUNGARORING', 599, 121, 132, 711, '#272b35', sans, 'italic bold');
} else if (belgium) {
  tile('city', '#16191f');
  for (let j = 0; j < 4; j++)
    for (let i = 0; i < 5; i++)
      if ((i + j) % 2 === 0) {
        const x = 62 + i * 31 + (3 - j) * 12, y = 68 + j * 31;
        polygon([[x, y], [x + 31, y], [x + 19, y + 31], [x - 12, y + 31]], i === 0 ? red : snow);
      }
  text('CIRCUIT DE', 407, 69, 54, 240, snow, sans, 'italic bold');
  text('SPA-FRANCORCHAMPS', 607, 154, 106, 735, snow, sans, 'italic bold');
} else if (britain) {
  tile('city', '#1c202a');
  for (let i = 0; i < 3; i++) {
    const y = 118 + i * 35;
    polygon([[43, y], [110, y - 32], [258 - 21 * i, y - 74], [190, y - 35], [90, y]], i === 0 ? red : snow);
  }
  text('SILVERSTONE', 601, 128, 141, 695, snow, sans, 'italic bold');
} else if (austria) {
  tile('city', '#f8f8f8');
  polygon([[75, 121], [172, 66], [266, 39], [191, 76], [138, 121]], '#1b2f61');
  disk(182, 92, 29, yellow);
  text('Red Bull', 200, 137, 66, 254, '#dc153d');
  text('RING', 193, 186, 43, 176, '#1b2f61', sans, 'italic bold');
  text('SPIELBERG', 629, 145, 116, 550, '#1b2f61', sans, 'italic bold');
  polygon([[394, 88], [567, 63], [905, 42], [665, 72]], '#1b2f61');
} else if (spain) {
  tile('city', '#ce1925');
  polygon([[83, 192], [172, 51], [247, 51], [209, 108], [253, 108], [244, 127], [187, 127], [145, 192]], snow);
  text('Circuit de Barcelona', 613, 90, 79, 610, snow, sans, 'italic bold');
  text('CATALUNYA', 577, 162, 74, 535, snow, sans, 'italic bold');
} else if (monaco) {
  tile('city', '#ae202b');
  text('CASINO', 286, 124, 156, 398, snow, serif);
  text('MONTE-CARLO', 695, 127, 74, 383, snow, serif);
} else if (canada) {
  tile('city', '#222452');
  text('bonjour', 264, 126, 144, 389, snow, sans, 'normal');
  text('Québec', 706, 120, 180, 490, snow);
} else if (japan) {
  tile('city', '#faf9f4');
  disk(158, 128, 78, '#c21138');
  text('SUZUKA', 592, 118, 161, 590, '#143872', sans, 'italic bold');
} else if (florida) {
  tile('rock', '#18171c');
  disk(512, 128, 112, snow);
  disk(512, 128, 102, '#18171c');
  rect(346, 57, 331, 146, '#18171c');
  text('Hard Rock', 512, 119, 179, 615, snow, serif, 'italic bold');
  text('S T A D I U M', 512, 197, 28, 150, snow);
} else if (china) {
  tile('city', '#e11c38');
  text('安 亭', 232, 115, 182, 366, snow, 'Noto Sans CJK SC');
  text('ANTING', 678, 124, 145, 540, snow, sans, 'italic bold');
} else {
  tile('city', '#131641');
  for (const [x, y] of [
    [99, 62],
    [171, 62],
  ]) {
    polygon(
      [
        [x, y],
        [x + 72, y + 61],
        [x, y + 127],
      ],
      '#1c83db',
    );
    polygon(
      [
        [x, y],
        [x + 36, y + 30],
        [x, y + 70],
      ],
      '#24c9e6',
    );
  }
  polygon(
    [
      [242, 62],
      [172, 123],
      [242, 189],
    ],
    '#6355d7',
  );
  text('MELBOURNE', 591, 127, 133, 671, snow);
}
if (monaco || season26) {
  tile('watch', '#141519');
  polygon([[75, 32], [266, 32], [263, 151], [170, 224], [77, 151]], snow);
  polygon([[83, 41], [258, 41], [257, 104], [84, 104]], '#147045');
  polygon([[84, 105], [257, 105], [256, 149], [170, 213], [85, 149]], red);
  text('TAG', 171, 70, 66, 143, snow);
  text('HEUER', 171, 128, 43, 163, snow);
  text('TAG Heuer', 624, 124, 144, 623, snow, sans, 'normal');
} else if (florida) {
  tile('auto', '#bc0063');
  text('AutoNation', 512, 118, 165, 716, snow, sans, 'normal');
  rect(312, 194, 408, 6, snow);
} else {
  tile('computer', '#e20017');
  text('Lenovo', 512, 125, 194, 715, snow);
}
if (bay) {
  tile('bridge', '#ee1238');
  const wash = c.createLinearGradient(0, 0, 1024, 256);
  wash.addColorStop(0, '#f41549');
  wash.addColorStop(1, '#cc0028');
  rect(0, 0, 1024, 256, wash);
  disk(126, 125, 94, snow);
  disk(126, 125, 84, '#ed1343');
  text('SG', 126, 121, 92, 124, snow);
  text('Passion Made Possible', 606, 120, 139, 735, snow);
} else if (britain) {
  tile('bridge', '#152342');
  c.strokeStyle = snow;
  c.lineWidth = 7;
  c.beginPath();
  c.ellipse(153, 128, 91, 83, -0.4, 0, Math.PI * 2);
  c.stroke();
  text('H', 153, 131, 162, 140, snow, serif, 'italic bold');
  text('Hilton', 610, 125, 196, 561, snow, serif);
} else if (austria) {
  tile('bridge', '#121922');
  text('Red', 222, 128, 169, 285, '#f52449');
  text('Bull', 790, 128, 169, 276, '#f52449');
  disk(500, 124, 69, '#ffe624');
  for (const direction of [-1, 1]) {
    const bull = [[31, 108], [83, 82], [113, 96], [138, 82], [124, 99],
                  [117, 129], [144, 168], [124, 159], [97, 137], [53, 156],
                  [86, 178], [70, 187], [28, 161], [9, 151], [30, 140], [11, 121]];
    polygon(bull.map(([x, y]) => [500 + direction * x, y]), '#ef2143');
  }
} else if (florida || mexico) {
  tile('summit', '#055ccb');
  for (let j = -5; j <= 5; j++) {
    const a = j * 0.31;
    star(165 + 89 * Math.sin(a), 143 - 89 * Math.cos(a), 9, snow);
  }
  polygon([[61, 186], [125, 124], [144, 125], [171, 84], [224, 157], [269, 186]], snow);
  polygon([[181, 119], [209, 165], [189, 149]], '#055ccb');
  text('Paramount+', 622, 119, 169, 610, snow, serif, 'italic bold');
} else if (imola) {
  tile('bridge', '#0c542f');
  text('Heineken', 417, 116, 151, 613, snow, serif);
  star(834, 120, 96, red);
} else if (japan || belgium || hungary || dutch || italy || texas || paulista) {
  tile('bridge', '#1c1619');
  text('P ZERO', 512, 119, 180, 560, yellow, sans, 'italic bold');
} else if (china) {
  tile('bridge', '#253244');
  for (let x = 0; x < 1024; x += 25) rect(x, 0, 2, 256, '#344353');
  c.fillStyle = '#910820';
  c.beginPath();
  c.roundRect(38, 34, 948, 188, 88);
  c.fill();
  text('Lenovo', 331, 120, 151, 468, snow);
  rect(580, 70, 3, 109, '#ffa5a2');
  text('联想', 771, 116, 148, 296, snow, 'Noto Sans CJK SC');
} else if (baku) {
  oilBoard();
} else if (!season26 && !vegas && !imola) {
  tile('cloud', '#10276c');
  for (const [x, y, r] of [
    [370, 142, 75],
    [452, 104, 73],
    [548, 94, 78],
    [655, 136, 80],
    [575, 169, 65],
    [472, 170, 62],
  ])
    disk(x, y, r, '#00a8e5');
  text('salesforce', 516, 128, 91, 392, snow, sans, 'italic');
}
tile('zero', '#00783a');
if (dutch || italy || texas || mexico || paulista || vegas || yas) {
  rect(651, 0, 373, 256, '#113b7d');
  text('Heineken', 298, 122, 173, 533, snow, serif);
  text('0.0', 869, 123, 154, 208, snow);
  star(651, 125, 108, snow);
  star(651, 125, 98, red);
} else {
  star(155, 121, 104, snow);
  star(155, 121, 94, red);
  text('Heineken', 497, 120, 161, 514, snow, serif);
  rect(784, 54, 168, 145, '#004786');
  text('0.0', 868, 126, 116, 146, snow);
}
if (monaco) {
  tile('bank', snow);
  for (const a of [0, -1.05, 1.05]) {
    c.save();
    c.translate(255, 123);
    c.rotate(a);
    rect(-4, -57, 8, 137, '#111520');
    rect(0, 67, 22, 8, '#111520');
    disk(0, -64, 15, '#111520');
    disk(0, -64, 8, snow);
    c.restore();
  }
  text('UBS', 587, 116, 200, 460, '#c8001a', serif, 'normal');
} else if (canada || spain || italy || season26 || paulista) {
  tile('consulting', '#181a21');
  text('Globant', 447, 119, 173, 620, snow);
  polygon([[786, 74], [924, 74], [924, 201], [868, 201], [868, 130], [786, 130]], '#bce630');
  polygon([[806, 153], [849, 153], [849, 195], [806, 195]], '#bce630');
} else if (texas) {
  tile('stage', '#101722');
  text('GERMANIA', 512, 92, 139, 817, snow, sans, 'italic bold');
  text('I N S U R A N C E    A M P H I T H E A T E R', 512, 193, 36, 826, '#ebd9be');
} else if (bay) {
  tile('tourism', '#cf0f31');
  disk(126, 125, 94, snow);
  disk(126, 125, 84, '#ed1343');
  text('SG', 126, 121, 92, 124, snow);
  text('Singapore', 615, 117, 188, 730, snow);
} else {
  tile('drive', '#00783a');
  text('WHEN YOU DRIVE', 512, 76, 99, 799, snow);
  text('NEVER DRINK', 512, 179, 108, 639, snow);
}
if (britain || belgium || italy || mexico || paulista || vegas) {
  tile('strip', '#442681');
  text('Vegas', 211, 114, 140, 272, snow, serif, 'italic bold');
  text('LAS VEGAS', 653, 119, 127, 529, snow, sans, 'italic bold');
} else if (spain) {
  tile('phone', '#191921');
  disk(199, 128, 87, snow);
  polygon([[138, 170], [170, 70], [199, 150], [228, 70], [260, 170],
           [227, 132], [199, 171], [171, 132]], '#191921');
  text('motorola', 585, 128, 157, 556, snow, sans, 'normal');
} else if (florida) {
  tile('gainbridge', '#f3f072');
  text('gainbridge.io', 512, 114, 172, 852, '#191920');
} else if (texas) {
  oilBoard();
} else {
  tile('compute', canada ? '#252958' : '#151b27');
  text('aws', 501, 92, 191, 400, snow, sans, 'normal');
  c.beginPath();
  c.moveTo(293, 166);
  c.quadraticCurveTo(514, 249, 743, 163);
  c.quadraticCurveTo(525, 302, 293, 166);
  c.fillStyle = '#f9a41a';
  c.fill();
  polygon(
    [
      [693, 162],
      [746, 150],
      [744, 193],
    ],
    '#f9a41a',
  );
}
tile('sea', '#091631');
for (let i = 0; i < 8; i++) {
  c.save();
  c.translate(270, 128);
  c.rotate((i * Math.PI) / 4);
  polygon(
    [
      [-16, -43],
      [0, -104],
      [16, -43],
    ],
    snow,
  );
  c.restore();
}
disk(270, 128, 58, snow);
disk(270, 128, 50, '#091631');
text('MSC', 270, 125, 38, 89, snow, serif);
text('MSC', 578, 98, 176, 392, snow, serif);
text('C R U I S E S', 578, 196, 51, 390, snow, serif);
tile('air', '#610c35');
if (japan || monaco || austria || britain || belgium || hungary || dutch || italy || baku || bay || texas || mexico || paulista || vegas || lusail || yas) {
  text('QATAR', 305, 119, 164, 470, snow, serif);
  text('AIRWAYS', 754, 119, 110, 369, snow, serif, 'normal');
} else {
  text('QATAR', 512, 96, 166, 618, snow, serif);
  text('A I R W A Y S', 512, 195, 55, 380, snow);
}
tile('exchange', '#092552');
polygon(
  [
    [173, 32],
    [252, 79],
    [252, 173],
    [173, 220],
    [94, 173],
    [94, 79],
  ],
  snow,
);
polygon(
  [
    [173, 47],
    [240, 86],
    [240, 166],
    [173, 204],
    [106, 166],
    [106, 86],
  ],
  '#092552',
);
polygon(
  [
    [133, 104],
    [150, 80],
    [201, 80],
    [217, 104],
  ],
  snow,
);
polygon(
  [
    [145, 111],
    [205, 111],
    [192, 121],
    [187, 161],
    [174, 173],
    [160, 161],
    [158, 121],
  ],
  snow,
);
text('crypto.com', 582, 119, 156, 600, snow, sans, 'normal');
tile('event', '#15161c');
if (mexico) {
  const wash = c.createLinearGradient(0, 0, 1024, 66);
  for (const [x, tint] of [[0, '#77384e'], [.34, '#b22939'], [.7, '#4e234a'], [1, '#77384e']])
    wash.addColorStop(x, tint);
  rect(0, 0, 1024, 256, wash);
  for (let j = -1; j < 17; j++) {
    const x = j * 64;
    polygon([[x - 28, 209], [x + 13, 91], [x + 74, 36], [x + 56, 155]], '#ffeabc12');
  }
}
text(hashtag, 512, 122, 191, 660, snow, sans, 'italic bold');
if (italy || madrid || paulista) {
  tile('phone', '#191921');
  disk(199, 128, 87, snow);
  polygon([[138, 170], [170, 70], [199, 150], [228, 70], [260, 170],
           [227, 132], [199, 171], [171, 132]], '#191921');
  text('motorola', 585, 128, 157, 556, snow, sans, 'normal');
}
if (!italy) {
  tile('depot', '#ffcf00');
  text('DHL', 510, 127, 162, 450, red, sans, 'italic bold');
  for (let j = 0; j < 3; j++) for (const x of [99, 738]) rect(x, 127 + j * 18, 183, 9, red);
}
if (bay) {
  tile('sales', '#14244d');
  disk(157, 128, 91, '#1396dd');
  disk(148, 91, 53, '#1396dd');
  text('salesforce', 597, 121, 155, 680, snow, sans, 'normal');
} else if (dutch || italy || texas || mexico || season26 || paulista || vegas || yas) {
  tile('sales', mexico || paulista ? '#141822' : '#08316a');
  for (const [x, y, r] of [[244, 120, 67], [317, 94, 69], [354, 134, 62], [293, 147, 64]]) {
    disk(x, y, r, '#1396dd');
  }
  text('salesforce', 610, 116, 142, 603, snow, sans, 'normal');
} else if (hungary) {
  tile('mol', snow);
  polygon([[92, 209], [332, 52], [945, 52], [712, 209]], '#047a55');
  polygon([[177, 200], [396, 52], [945, 52], [818, 200]], '#db1231');
  text('M O L', 559, 121, 156, 433, snow, sans, 'italic bold');
} else if (belgium) {
  tile('ardenne', '#195798');
  text('WALLONIA', 505, 89, 101, 700, snow);
  text('BELGIUM', 511, 176, 66, 452, snow, sans, 'normal');
} else if (britain) {
  tile('sales', '#123485');
  for (const [x, y, r] of [[250, 132, 55], [297, 95, 62], [343, 137, 61], [274, 162, 55], [380, 92, 43]])
    disk(x, y, r, '#06a8e5');
  text('salesforce', 637, 118, 117, 509, snow, sans, 'italic bold');
} else if (austria || spain || baku) {
  tile('black', '#131318');
  text('P ZERO', 512, 119, 180, 580, yellow, sans, 'italic bold');
} else if (monaco) {
  tile('visit', '#f5f2f0');
  text('Visit', 251, 64, 86, 153, '#bc182f', serif, 'italic');
  text('MONACO', 512, 153, 162, 766, '#bc182f');
} else if (canada) {
  tile('travel', '#222445');
  for (let x = 55; x < 186; x += 33) {
    polygon([[x, 118], [x + 15, 99], [x + 15, 196], [x, 196]], snow);
  }
  polygon([[49, 100], [49, 83], [100, 83], [130, 49], [179, 49], [190, 62], [142, 62], [111, 100]], snow);
  text('Explora', 561, 108, 174, 621, snow, serif, 'normal');
  text('J O U R N E Y S', 564, 205, 30, 251, snow);
} else {
  tile('grandprix', '#131641');
  text(event, 512, 81, 109, 728, snow, sans, 'italic bold');
  text('GRAND PRIX', 512, 182, 106, 720, snow, sans, 'italic bold');
}
for (const [name, metres, width] of [
  ['fifty', '50', 571],
  ['hundred', '100', 692],
  ['distance', '150', 693],
]) {
  const white = imola || japan || spain || austria || britain || dutch || italy || sepang || texas || mexico || paulista;
  tile(name, white ? snow : '#17181a');
  text(metres, 512, 116, 245, width, white ? '#17181a' : snow);
}
tile('zone', '#ffffff');
text('DRS', 512, 119, 219, 801, '#14171a');
if (italy) {
  tile('work', '#123681');
  text('workday', 512, 156, 155, 608, snow, sans, 'normal');
  c.beginPath();
  c.strokeStyle = '#ff9d37';
  c.lineWidth = 14;
  c.arc(510, 189, 152, -2.76, -0.38);
  c.stroke();
} else {
  tile('speed', '#191e22');
  for (let i = 0; i < 31; i++) {
    const tint = i % 3 === 0 ? '#484f55' : '#282d36';
    rect(0, i * 8, 1024, 7, tint);
  }
  text(
    localName,
    512,
    129,
    149,
    851,
    '#cddcef',
    china ? 'Noto Sans CJK SC' : japan ? 'Noto Sans CJK JP' : sans,
    'italic bold',
  );
}
tile('circuit', '#111722');
text(title, 512, 84, 86, 760, snow);
text(season26 ? '2 0 2 6' : '2 0 2 4', 512, 181, 75, 386, '#40eab9');
if (italy) {
  rect(0, 0, 1024, 256, '#00783a');
  text('WHEN YOU DRIVE', 512, 76, 99, 799, snow);
  text('NEVER DRINK', 512, 179, 108, 639, snow);
} else if (canada) {
  rect(0, 0, 1024, 256, '#181525');
  polygon([
    [177, 26], [201, 79], [223, 65], [214, 120], [252, 91],
    [254, 115], [280, 111], [263, 139], [272, 149], [223, 177],
    [230, 191], [185, 186], [185, 226], [170, 226], [170, 186],
    [125, 191], [132, 177], [83, 149], [92, 139], [75, 111],
    [101, 115], [103, 91], [141, 120], [132, 65], [154, 79],
  ], red);
  text('GRAND PRIX', 604, 78, 85, 524, snow, sans, 'italic bold');
  text('DU CANADA', 604, 166, 91, 523, snow, sans, 'italic bold');
} else if (florida) {
  // Brush lettering on the painted apron of the marina.
  rect(0, 0, 1024, 256, '#05b9c1');
  c.save();
  c.transform(1, -0.045, -0.22, 1, 61, 38);
  c.lineWidth = 22;
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.strokeStyle = snow;
  c.beginPath();
  c.moveTo(77, 178);
  c.bezierCurveTo(176, 13, 209, 9, 187, 103);
  c.lineTo(167, 173);
  c.bezierCurveTo(272, 24, 327, -8, 284, 124);
  c.bezierCurveTo(217, 316, 396, 54, 388, 73);
  c.bezierCurveTo(312, 234, 395, 160, 468, 99);
  c.bezierCurveTo(546, 25, 539, 99, 460, 160);
  c.bezierCurveTo(368, 232, 461, 49, 529, 81);
  c.bezierCurveTo(555, 96, 431, 270, 618, 86);
  c.lineTo(584, 174);
  c.bezierCurveTo(778, -40, 660, 157, 679, 167);
  c.bezierCurveTo(905, -53, 672, 324, 880, 91);
  c.bezierCurveTo(809, 246, 923, 134, 930, 136);
  c.stroke();
  for (const x of [406, 900]) disk(x, 32, 16, snow);
  c.restore();
} else if (china) {
  // A hand-drawn race silhouette for the seat cover beyond the approach to T1.
  rect(0, 0, 1024, 256, '#221a30');
  for (let k = 0; k < 13; k++) {
    const u = k * 97;
    polygon(
      [
        [u, 16],
        [u + 50, 16],
        [u - 81, 200],
        [u - 134, 200],
      ],
      k % 2 ? '#5a1534' : '#391830',
    );
  }
  text('CHINA', 259, 96, 156, 421, '#fb4550', sans, 'italic bold');
  text('上 海 国 际 赛 车 场', 248, 200, 47, 373, snow, 'Noto Sans CJK SC');
  polygon(
    [
      [511, 135],
      [664, 114],
      [737, 53],
      [794, 58],
      [872, 95],
      [969, 93],
      [946, 177],
      [546, 181],
    ],
    red,
  );
  rect(874, 53, 106, 22, snow);
  rect(490, 168, 482, 17, '#efcdab');
  polygon(
    [
      [575, 144],
      [647, 120],
      [848, 88],
      [843, 123],
      [703, 162],
    ],
    '#ff6242',
  );
  for (const x of [608, 880]) {
    disk(x, 155, 61, '#0c0c17');
    disk(x, 155, 48, '#534349');
    disk(x, 155, 40, '#171625');
    disk(x, 155, 13, '#f4eabf');
  }
}
// Event artwork for the large LED screens. Pre-compress vertically for the
// 4:1 atlas slot. The panel itself restores the 16:9 aspect.
tile('video', '#101239');
c.save();
c.scale(1, 0.415);
const sky = c.createLinearGradient(22, 0, 925, 544);
sky.addColorStop(0, '#0b164e');
sky.addColorStop(0.6, '#162173');
sky.addColorStop(1, '#391469');
rect(0, 0, 1024, 634, sky);
for (let j = 0; j < 9; j++) {
  const v = 156 * j;
  polygon(
    [
      [v - 290, 22],
      [v - 211, 22],
      [v - 581, 598],
      [v - 660, 598],
    ],
    j % 2 ? '#1c398a' : '#202e75',
  );
}
const silhouette = circuit.route;
const pts = [];
for (let j = 0; j < silhouette.length; j += 2) {
  const x = silhouette[j],
    y = silhouette[j + 1];
  pts.push(!albert ? [x, y] : [x * 0.78 + y * 0.625, y * 0.78 - x * 0.625]);
}
const extent = pts.map((p) => p[0]);
const height = pts.map((p) => p[1]);
const objectX = (Math.max(...extent) + Math.min(...extent)) * 0.5;
const objectY = (Math.max(...height) + Math.min(...height)) * 0.5;
const zoom = Math.min(
  750 / (Math.max(...extent) - Math.min(...extent)),
  282 / (Math.max(...height) - Math.min(...height)),
);
c.beginPath();
for (const [x, y] of pts) c.lineTo(510 + (x - objectX) * zoom, 360 + (y - objectY) * zoom);
c.closePath();
c.lineJoin = 'round';
c.lineWidth = 33;
c.strokeStyle = '#121143';
c.stroke();
c.lineWidth = 16;
c.strokeStyle = '#46f7dc';
c.stroke();
text(title, 512, 126, 126, 852, snow, sans, 'italic bold');
text([...event].join(' ') + '   G R A N D   P R I X', 512, 549, 38, 815, snow);
c.restore();
for (let i = 0; i < (season26 ? 11 : 10); i++) {
  // Some pit buildings serve more than one season. Identify teams
  // without putting last year's drivers over replacement garage doors.
  const names = season26 ? [
    'RED BULL', 'MERCEDES', 'FERRARI', 'McLAREN', 'ASTON MARTIN',
    'ALPINE', 'WILLIAMS', 'RACING BULLS', 'AUDI', 'HAAS', 'CADILLAC',
  ] : imola || hungary || italy || baku || bay || texas || mexico || paulista || vegas || lusail || yas || sakhir || corniche ? [
    'RED BULL', 'MERCEDES', 'FERRARI', 'McLAREN', 'ASTON MARTIN',
    'ALPINE', 'WILLIAMS', 'RACING BULLS', 'SAUBER', 'HAAS',
  ] : [
    'VER   /   PER',
    'HAM   /   RUS',
    'LEC   /   SAI',
    'NOR   /   PIA',
    'ALO   /   STR',
    'GAS   /   OCO',
    albert ? 'ALB' : 'ALB   /   SAR',
    'TSU   /   RIC',
    'BOT   /   ZHO',
    'HUL   /   MAG',
  ];
  tile('team' + i, '#0d111a');
  const col = [
    '#3366dd',
    '#20cebf',
    '#eb1831',
    '#ff7705',
    '#169278',
    '#2195ff',
    '#2f75ef',
    '#667bff',
    season26 ? '#dd1c36' : '#4cdc48',
    '#ede8df',
    '#b9bcb6',
  ][i];
  rect(48, 46, 23, 164, col);
  text(names[i], 522, 124, 178, i === 6 && albert ? 122 : 486, '#fff', sans, 'italic bold');
}
const dir = new URL('../../godot/art/' + (albert ? 'trackside' : vegas ? 'vegas' : study.toLowerCase()) + '/', import.meta.url);
writeFileSync(new URL('boards.png', dir), surface.toBuffer('image/png'));
writeFileSync(new URL('boards.json', dir), JSON.stringify(slots, null, 2) + '\n');
