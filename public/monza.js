// Italian GP 2024. Distances are approximate metres along the recorded lap,
// measured from the timing line, positive offsets to the driver's right.
// Reference drawings and limits are in docs/ARTWORK.md.
import {MeshBatch} from './mesh-batch.js';

const white = 0xffffff,
  concrete = 0xb6bab9,
  dark = 0x242c35,
  rail = 0x808b91,
  cream = 0xeae9e2;
export const atlas = {
  water: [1028, 788, 496, 218],
  facade: [788, 220, 224, 141],
  lit: [788, 368, 224, 141],
  ground: [1550, 786, 224, 224],
  sponsor: [1830, 913, 210, 96],
  glass: [8, 8, 512, 194],
  crowd: [8, 218, 768, 300],
  pit: [536, 8, 368, 194],
  banner: [8, 538, 512, 132],
  club: [8, 686, 976, 108],
  fence: [8, 810, 504, 200],
  tricolore: [536, 538, 223, 132],
  clock: [786, 528, 198, 143],
  brake: [528, 810, 448, 200],
  tree: [1024, 0, 512, 768],
  oak: [1536, 0, 512, 768],
  gravel: [1024, 784, 512, 232],
};
function random(seed) {
  return () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

export function sceneryTexture(c, venue) {
  const rand = random(39);
  const rect = (x, y, w, h, col) => {
    c.fillStyle = col;
    c.fillRect(x, y, w, h);
  };
  const draw = (id, paint) => {
    const [x, y, w, h] = atlas[id];
    c.save();
    c.translate(x, y);
    c.beginPath();
    c.rect(0, 0, w, h);
    c.clip();
    paint(w, h);
    c.restore();
  };
  const text = (s, x, y, size, w, color, style = 'bold') => {
    c.fillStyle = color;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = style + ' ' + size + 'px Arial, sans-serif';
    c.fillText(s, x, y, w);
  };
  rect(0, 0, 2048, 1024, 'white');
  for (const name of ['facade', 'lit'])
    draw(name, (w, h) => {
      const night = name === 'lit';
      rect(0, 0, w, h, night ? '#303445' : '#e5e0d9');
      for (let y = 0; y < 6; y++)
        for (let x = 0; x < 9; x++) {
          const i = x * 25,
            j = y * 24;
          rect(i + 3, j + 4, 19, 16, night ? (rand() < 0.32 ? '#ffe5a8' : '#202c47') : rand() < 0.3 ? '#48637c' : '#688195');
          rect(i + 3, j + 4, 19, 3, '#17233088');
          rect(i + 11, j + 5, 1, 16, '#c3ccd0');
          rect(i, j + 20, 25, 2, night ? '#484e61' : '#9fa6ad');
        }
    });
  draw('ground', (w, h) => {
    rect(0, 0, w, h, '#efefef');
    for (let j = 0; j < 14000; j++) rect(rand() * w, rand() * h, 2, 2, 'rgba(36,30,20,' + rand() * 0.18 + ')');
  });
  draw('sponsor', (w, h) => {
    const [bg, logo, fg] = {
      2: ['#162234', 'workday', '#fff'],
      7: ['#015638', 'ROLEX', '#ffdf72'],
      9: ['#c32229', 'Lenovo', '#fff'],
      10: ['#103661', 'QANTAS', '#fff'],
      14: ['#125a30', 'ROLEX', '#ffd332'],
      19: ['#16224b', 'Red Bull', '#ffe742'],
      22: ['#d00a23', 'MONACO', '#fff'],
      23: ['#043965', 'MSC', '#fff'],
      46: ['#eee', 'HONDA', '#ec1631'],
      49: ['#711036', 'QATAR AIRWAYS', '#fff'],
      55: ['#ff6500', 'ZANDVOORT', '#fff'],
      61: ['#172e5e', 'SINGAPORE', '#f7c46c'],
      65: ['#066037', 'Heineken', '#fff'],
      70: ['#0b2438', 'ETIHAD', '#e2bc75'],
      144: ['#2b487b', 'BAKU', '#fff'],
      150: ['#750736', 'QATAR AIRWAYS', '#fff'],
      151: ['#0e2d5f', 'MIAMI', '#46f6c9'],
      152: ['#170f3d', 'LAS VEGAS', '#ee469c'],
      153: ['#102450', 'MADRING', '#fff'],
    }[venue?.id] || ['#006f59', 'aramco', '#fff'];
    rect(0, 0, w, h, bg);
    text(logo, w / 2, 51, 49, 195, fg);
  });
  if (venue)
    draw('club', (w, h) => {
      rect(0, 0, w, h, '#11182a');
      rect(0, 0, 38, h, '#' + venue.accent.toString(16).padStart(6, '0'));
      text(venue.name.toUpperCase(), w / 2, 79, 74, w - 120, '#fff', 'italic 900');
    });
  draw('glass', (w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#152537');
    g.addColorStop(0.4, '#496880');
    g.addColorStop(0.67, '#829ba6');
    g.addColorStop(1, '#263e4c');
    rect(0, 0, w, h, g);
    for (let x = 0; x < w; x += 64) {
      rect(x, 0, 6, h, '#afb5bc');
      rect(x + 6, 0, 3, h, '#1a2934');
      rect(x + 9, 0, 55, h, 'rgba(12,23,36,' + rand() * 0.5 + ')');
      rect(x + 15, 31, 31, 3, '#b6beb5');
    }
    for (const y of [0, 47, 153, 187]) rect(0, y, w, 6, '#c3c9cb');
  });
  draw('pit', (w, h) => {
    rect(0, 0, w, h, '#d3d4d7');
    rect(11, 32, w - 22, h, '#111721');
    rect(14, 4, w - 26, 25, '#282e38');
    for (let i = 0; i < 8; i++) rect(12, 34 + 6 * i, w - 24, 3, '#50525a');
    for (let i = 0; i < 3; i++) rect(49 + 120 * i, 86, 42, 6, '#f1eee5');
    for (let i = 0; i < 14; i++) rect(18 + rand() * 320, 118 + rand() * 35, 18, 52, rand() < 0.3 ? '#8f1d20' : '#333840');
  });
  draw('crowd', (w, h) => {
    rect(0, 0, w, h, '#393536');
    const colours = ['#c32025', '#951c18', '#f3321b', '#d43c2a', '#fbf3e3', '#e1dacf', '#ff980c', '#283142', '#30374b'];
    for (let y = 0; y < h; y += 15)
      for (let x = 0; x < w; x += 11) {
        if (Math.abs(x - w * 0.5) < 11) {
          rect(x, y, 11, 13, '#aaaaa4');
          continue;
        }
        const k = x + rand() * 4,
          l = y + rand() * 4;
        rect(k, l + 5, 10, 13, colours[Math.floor(rand() * colours.length)]);
        rect(k + 2, l, 6, 7, rand() < 0.7 ? '#d4a189' : '#775148');
        rect(k + 1, l - 1, 8, 3, rand() < 0.6 ? '#251c20' : '#ff2615');
      }
    const shade = c.createLinearGradient(0, 0, 0, h);
    shade.addColorStop(0, '#171b28b8');
    shade.addColorStop(0.78, '#171b283a');
    shade.addColorStop(1, '#171b2811');
    rect(0, 0, w, h, shade);
    rect(0, h - 8, w, 8, '#686e72');
  });
  draw('banner', (w, h) => {
    rect(0, 0, w, h, '#ffe500');
    rect(71, 26, 370, 14, '#dc0c1d');
    rect(71, 30, 29, 78, '#dc0c1d');
    rect(80, 45, 52, 12, '#dc0c1d');
    rect(119, 30, 13, 23, '#dc0c1d');
    text('I R E L L I', 290, 82, 73, 301, '#dc0c1d', '1000');
  });
  if (!venue)
    draw('club', (w, h) => {
      rect(0, 0, w, h, '#193846');
      text('AUTODROMO NAZIONALE  MONZA', w / 2, 55, 66, w - 52, 'white', 'italic bold');
      for (const [i, col] of ['#008756', 'white', '#eb2331'].entries()) rect((i * w) / 3, h - 9, w / 3, 9, col);
    });
  draw('clock', (w, h) => {
    rect(0, 0, w, h, '#004933');
    text('ROLEX', w / 2, 96, 45, 176, '#ffd448', 'bold');
    c.fillStyle = '#ffd448';
    c.fill(new Path2D('M68 14L84 39L81 10L95 36L100 6L106 36L118 10L117 39L133 14L120 58H80Z'));
  });
  draw('tricolore', (w, h) => {
    rect(0, 0, w / 3, h, '#00965d');
    rect((2 * w) / 3, 0, w / 3, h, '#e3172d');
  });
  draw('fence', (w, h) => {
    c.clearRect(0, 0, w, h);
    c.beginPath();
    for (let x = -h; x < w + h; x += 13) {
      c.moveTo(x, 0);
      c.lineTo(x + h, h);
      c.moveTo(x, 0);
      c.lineTo(x - h, h);
    }
    c.strokeStyle = '#454d54';
    c.lineWidth = 1.35;
    c.stroke();
    for (let x = 0; x < w; x += w / 3) rect(x, 0, 5, h, '#78858c');
    for (const y of [1, 63, 151]) rect(0, y, w, 3, '#81898b');
  });
  draw('brake', (w, h) => {
    for (let i = 0; i < 4; i++) text(String(200 - 50 * i), w / 8 + (i * w) / 4, 100, 113, 105, '#151821');
  });
  draw('gravel', (w, h) => {
    rect(0, 0, w, h, '#c7bca9');
    for (let i = 0; i < 32000; i++) rect(rand() * w, rand() * h, 2, 2, rand() < 0.5 ? '#ae9f8d' : '#dfd2be');
  });
  // Original cut-outs. Layer dark boughs under sunlit foliage to give the
  // park a broken silhouette viewed from both low and overhead cameras.
  for (const name of ['tree', 'oak'])
    draw(name, (w, h) => {
      c.clearRect(0, 0, w, h);
      rect(244, 290, 24, h, '#534332');
      const oval = (x, y, r, col) => {
        c.beginPath();
        c.arc(x, y, r, 0, Math.PI * 2);
        c.fillStyle = col;
        c.fill();
      };
      for (let i = 0; i < 60; i++) {
        const a = rand() * Math.PI * 2,
          r = Math.sqrt(rand()),
          x = 256 + Math.cos(a) * 164 * r,
          y = (name === 'oak' ? 236 : 305) + Math.sin(a) * (name === 'oak' ? 133 : 214) * r;
        c.lineWidth = 6;
        c.strokeStyle = '#443827';
        c.beginPath();
        c.moveTo(257, 591);
        c.lineTo(x, y);
        c.stroke();
        oval(x, y, 58, '#20351e');
        for (let j = 0; j < 160; j++) {
          const t = rand() * Math.PI * 2,
            d = rand() * 61;
          const light = rand() * 37 + Math.max(0, -Math.sin(t) * 28) + (name === 'oak' ? 18 : 0);
          oval(
            x + Math.cos(t) * d,
            y + Math.sin(t) * d,
            3 + rand() * 14,
            'rgb(' + (22 + light * 0.81) + ',' + (47 + light) + ',' + (20 + light * 0.39) + ')'
          );
        }
      }
    });
  // The city circuits use this part of the atlas for water instead of gravel.
  if ([22, 61, 152].includes(venue?.id))
    draw('water', (w, h) => {
      const noise = random(872);
      rect(0, 0, w, h, '#c6d3e6');
      for (let i = 0; i < 6500; i++) {
        const x = noise() * w,
          y = noise() * h;
        rect(x, y, 2 + noise() * 22, noise() * 2, noise() < 0.5 ? '#52698544' : '#ffffff66');
      }
    });
}

// The same arc used for the road drives each structure. Negative distances
// wrap onto the approach to the line. Interpolate across the closing segment.
export function station(track, distance, offset = 0, height = 0) {
  const n = track.center.length;
  const u = ((((distance / track.length) % 1) + 1) % 1) * n,
    i = Math.floor(u) % n,
    j = (i + 1) % n;
  const at = (k) => {
    const [x, y, z] = track.center[k],
      [tx, tz] = track.ribbon.tangents[k];
    return [x - tz * offset, y + height, z + tx * offset];
  };
  const a = at(i),
    b = at(j);
  return a.map((v, k) => v + (b[k] - v) * (u - Math.floor(u)));
}

export function monzaGeometry(T, track) {
  const batch = new MeshBatch(T, 2048, 1024, [1812, 882]),
    rand = random(9590);
  const at = (...args) => station(track, ...args);
  const box = (d, z, y, length, width, height, color) => {
    const p = at(d),
      q = at(d + 1),
      angle = Math.atan2(p[2] - q[2], q[0] - p[0]);
    batch.box(at(d, z, y), [length, height, width], color, [0, angle, 0]);
  };
  const wall = (a, b, z, base, top, col, region) =>
    batch.surface(Math.ceil((b - a) / 4), 1, (u, v) => at(a + (b - a) * u, z, top + (base - top) * v), col, region, z > 0);
  const strip = (a, b, z0, z1, y0, y1, col, region) =>
    batch.surface(Math.ceil((b - a) / 2), 1, (u, v) => at(a + (b - a) * u, z0 + (z1 - z0) * v, y0 + (y1 - y0) * v), col, region);
  const sign = (d, z, w, y, h, region) => batch.surface(1, 1, (u, v) => at(d, z + w * (u - 0.5), y + h * (1 - v)), white, region);
  const repeat = (a, b, span, draw) => {
    const count = Math.ceil((b - a) / span),
      step = (b - a) / count;
    for (let i = 0; i < count; i++) draw(a + i * step, a + (i + 1) * step, i);
  };
  // Main straight, open grid boxes, pit wall and yellow advertising band.
  strip(-103, 345, 6.02, 10, 0.004, 0.004, 0x595858);
  strip(-95, 333, 6.34, 6.55, 0.02, 0.02, white);
  // Grid centres in metres along this session's lap, projected from the
  // stationary field at lights out. Leave room to the nose of each car.
  const grid = [
    268.7, 259.7, 252.4, 245.4, 237, 227, 216.9, 211.8, 203.9, 198.4, 189.3, 182, 171.6, 161.2, 155.1, 145.9, 141.9, 133.3, 125,
    121.4,
  ];
  for (const [i, centre] of grid.entries()) {
    const d = centre + 3.1,
      z = i % 2 ? 2.75 : -2.75;
    strip(d, d + 0.145, z - 1.52, z + 1.52, 0.023, 0.023, white);
    for (const side of [-1, 1]) strip(d - 1.1, d, z + side * 1.52, z + side * 1.52 + 0.113, 0.022, 0.022, white);
    strip(d - 1.37, d - 1.27, z - 1.2, z + 1.2, 0.026, 0.026, 0xf6c446);
  }
  strip(274, 274.35, -6, 6, 0.02, 0.02, white);
  // Keep the barrier clear of the recorded pit entry and exit.
  function barrier(start, end, z, ads = false, fence = true) {
    wall(start, end, z, -1.8, 1.06, concrete);
    strip(start, end, z, z + Math.sign(z) * 0.38, 1.06, 1.06, cream);
    if (ads) repeat(start, end, 6, (a, b) => wall(a, b, z * 0.999, 0.04, 1.04, white, atlas.banner));
    else for (const y of [0.31, 0.65, 0.96]) wall(start, end, z * 0.996, y - 0.14, y, rail);
    if (fence) repeat(start, end, 10, (a, b) => wall(a, b, z, 1, 4.7, white, atlas.fence));
  }
  barrier(-108, 304, 9.28, true, false);
  barrier(-238, 505, -10.7, true);
  barrier(505, 822, -12);
  barrier(520, 796, 13);
  // Multi-storey pit building. Garage colours follow the FIA pit allocation.
  const teams = [0x162347, 0x00bcac, 0xe00b20, 0xff8810, 0x087667, 0x1685dd, 0x145cff, 0x405ad0, 0x57d339, 0xe6e6e6];
  // The garage apron follows the pit trace's height, below the main straight.
  // Box centres are rounded from stationary samples, one per team.
  const boxes = [-2, 17, 40.8, 60, 81, 102, 123, 145, 166, 186];
  if (track.pit) {
    const pitY = track.pit.center[Math.floor(track.pit.center.length / 2)][1];
    const pitAt = (d, z, h) => {
      const [x, , w] = at(d, z);
      return [x, pitY + h, w];
    };
    const paint = (d, e, z, w, h, col) =>
      batch.surface(Math.ceil((e - d) / 2), 1, (u, v) => pitAt(d + (e - d) * u, z + (w - z) * v, h), col);
    paint(-50, 278, 9.4, 25.1, -0.05, 0x636569);
    for (const [i, d] of boxes.entries()) {
      const z = 18.1 + i * 0.4;
      paint(d - 4.1, d + 4.1, z - 1.65, 24.9, -0.012, 0x5c6065);
      for (const k of [-1.58, 1.58]) paint(d - 3.7, d + 3.7, z + k, z + k + 0.09, 0, white);
      for (const k of [-3.6, 3.5]) paint(d + k, d + k + 0.1, z - 1.58, z + 1.65, 0, teams[i]);
      paint(d - 4, d + 4, 24.2, 24.9, 0, teams[i]);
    }
  }
  repeat(-52, 298, 7, (a, b) => {
    wall(a, b, 25, -4, 4.4, white, atlas.pit);
    const team = boxes.findIndex((d) => Math.abs((a + b) / 2 - d) < 10.5);
    wall(a, b, 24.83, 4, 4.43, teams[team] ?? rail);
    wall(a, b, 25, 4.4, 8.42, white, atlas.glass);
    wall(a, b, 26, 8.42, 11.72, white, atlas.glass);
    box(a, 24.8, 5, 0.23, 0.42, 13, cream);
    if (team < 0) box(a, 22.8, 6, 0.27, 0.26, 6.6, rail);
  });
  for (const [y, z, w] of [
    [4.55, 23.8, 4],
    [8.49, 24.3, 4],
    [11.76, 32, 21],
  ])
    strip(-52, 298, z - w / 2, z + w / 2, y, y, cream);
  wall(-52, 298, 21.5, 11.43, 11.96, cream);
  wall(-52, 298, 41, -10, 11.7, concrete);
  for (const d of [-52, 298]) box(d, 33, 4, 0.45, 16, 15, cream);
  wall(-52, 298, 22, 8.44, 9.32, dark);
  for (const d of [-15, 79, 181, 253]) wall(d, d + 34, 21.95, 8.51, 10.74, white, atlas.club);
  // Projecting circular podium on the pit side at the finish.
  const podium = at(0, 9.6, 6.3);
  batch.append(new T.CylinderGeometry(5.3, 4.8, 1.3, 40).translate(...podium), cream);
  batch.append(new T.CylinderGeometry(5.32, 5.32, 0.74, 40).translate(podium[0], podium[1] + 0.43, podium[2]), 0x144536);
  box(0, 17.2, 6.26, 6.1, 17, 0.89, concrete);
  box(0, 10.6, 2.5, 2.8, 2.3, 7.3, rail);
  for (let i = 0; i < 24; i++) {
    const a = (i * Math.PI) / 12,
      x = podium[0] + 5 * Math.sin(a),
      z = podium[2] + 5 * Math.cos(a);
    batch.rod([x, podium[1] + 0.52, z], [x, podium[1] + 1.97, z], 0.045, rail);
  }
  // Main, lateral, chicane, Lesmo, Ascari and Parabolica spectator areas.
  function stand(a, b, z, roof = false, high = 10) {
    const side = Math.sign(z),
      back = z + side * 14;
    repeat(a, b, 28, (p, q, i) => {
      strip(p, q, z, back, 1.82, high, white, atlas.crowd);
      wall(p, q, z, -9, 1.83, concrete);
      wall(p, q, back, -10, high, rail);
      wall(p, q, z - side * 0.04, 1.87, 2.83, white, atlas.fence);
      wall(p + 2, p + 6, z - side * 0.18, 1.04, 2.93, white, atlas.tricolore);
      if (i % 2) wall(p + 9, p + 14, z - side * 0.16, 1.15, 2.83, 0xca1026);
      if (roof) {
        strip(p, q, z - side * 2, back + side * 1.1, high + 4.6, high + 2.1, cream);
        wall(p, q, z - side * 2, high + 3.7, high + 4.65, cream);
        box(p, back, high / 2, 0.29, 0.32, high + 4.7, rail);
        batch.rod(at(p, back, high - 0.68), at(p, z - side * 1.9, high + 4.3), 0.117, rail);
        batch.rod(at(p, z + side * 1.5, 0.5), at(p, z + side * 1.5, high + 4), 0.122, rail);
      }
    });
  }
  stand(-152, -23, -18);
  stand(-15, 202, -15, true);
  stand(218, 323, -16, true, 13);
  stand(338, 427, -17);
  stand(467, 531, -18);
  stand(576, 655, -21);
  stand(710, 824, -29);
  stand(660, 778, 25);
  stand(1968, 2059, 26);
  stand(2110, 2160, 28);
  stand(2780, 2830, 32);
  stand(3760, 3840, 27);
  stand(3970, 4040, -39);
  stand(4120, 4280, -26);
  stand(4760, 5034, -31);
  stand(5050, 5125, 35);
  stand(5410, 5513, 35);
  // Glass timing tower and the Pirelli bridge beyond the starting lights.
  box(419, -19, 6, 11, 11, 24, concrete);
  for (let i = 0; i < 5; i++) {
    sign(413.35, -19, 10.6, 1 + i * 3.4, 3.18, atlas.glass);
    wall(413.5, 424.5, -13.4, 1 + i * 3.4, 4.18 + i * 3.4, white, atlas.glass);
  }
  box(419, -19, 18.4, 13, 13, 0.85, cream);
  box(419, -19, 20.1, 8, 9, 3.1, rail);
  sign(414.8, -19, 8.75, 18.9, 2.63, atlas.glass);
  box(419, -19, 21.94, 10, 11, 0.61, cream);
  for (const d of [432, 1910, 3720, 4830]) {
    for (const z of [-12, d === 432 ? 18 : 12]) box(d, z, 3, 2, 1.15, 11, rail);
    box(d, d === 432 ? 3 : 0, 8.67, 2, d === 432 ? 32 : 26, 4.45, dark);
    sign(d - 1.05, 0, 20.4, 6.53, 4.36, atlas.banner);
    strip(d + 2, d + 4, -6, 6, 0.013, 0.013, 0x434447);
  }
  for (const d of [149, 206, 289]) {
    box(d, -10.52, 3, 0.29, 0.29, 8.6, dark);
    box(d, -5, 6.88, 0.31, 11.58, 0.3, dark);
    box(d, -0.5, 6.42, 0.53, 4.1, 1.28, 0x12151a);
    for (let i = -2; i <= 2; i++)
      for (const y of [6.14, 6.61])
        batch.rod(at(d - 0.33, i * 0.68 - 0.5, y), at(d - 0.24, i * 0.68 - 0.5, y), 0.196, 0x363236, 12);
  }
  box(270.21, 8.88, 3.3, 0.32, 0.32, 7, rail);
  sign(270, 8.88, 3.3, 5, 1.86, atlas.clock);
  for (const d of [874, 2092, 3892, 5172])
    for (let i = 0; i < 4; i++) {
      const [x, y, w, h] = atlas.brake;
      sign(d - 200 + i * 50, d === 2092 ? 7.63 : -7.63, 1.53, 0.21, 1.02, [x + (w * i) / 4, y, w / 4, h]);
    }
  // Outside runoff and barrier runs are split around the tight chicanes.
  for (const [a, b, s, w] of [
    [735, 863, -1, 19],
    [978, 1160, -1, 16],
    [1360, 1550, -1, 19],
    [2020, 2080, 1, 17],
    [2440, 2570, -1, 32],
    [2760, 2870, -1, 26],
    [3830, 3885, 1, 22],
    [3920, 3990, -1, 25],
    [4050, 4140, 1, 25],
    [5060, 5360, -1, 38],
  ]) {
    repeat(a, b, 24, (p, q) => strip(p, q, 7 * s, w * s, -0.036, -0.24, white, atlas.gravel));
    barrier(a, b, s * (w + 0.42));
  }
  for (const [a, b, z] of [
    [1110, 1880, 12],
    [1550, 2023, -13],
    [2180, 2420, -13],
    [2240, 2460, 12],
    [2575, 2735, -14],
    [2900, 3760, 13],
    [2910, 3810, -13],
    [4170, 5010, 13],
    [4170, 4980, -15],
    [5380, 5520, -17],
    [5420, 5580, 19],
  ])
    barrier(a, b, z);
  // Painted green aprons at the eleven aligned kerb runs.
  for (const index of track.kerbs.placed) {
    const d = (index * track.length) / track.center.length;
    for (const side of [-1, 1]) strip(d - 14, d + 14, 6.9 * side, 7.72 * side, 0.015, -0.02, 0x008456);
  }
  // Park trees. Reject placements near another section of track or the pit lane.
  const occupied = new Set(),
    cell = (x, z) => Math.floor(x / 10) + ',' + Math.floor(z / 10);
  for (const [x, , z] of [...track.center, ...(track.pit?.center || [])])
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) occupied.add(cell(x + a * 10, z + b * 10));
  for (const side of [-1, 1])
    for (let d = -243; d < track.length - 243; d += 4 + rand() * 5) {
      const verge = d < 473 ? 54 : d < 1050 || d > 4750 || (d > 3760 && d < 4290) ? 58 : 36;
      for (let j = 0; j < 2; j++) {
        const [x, y, z] = at(d, side * (verge + rand() * 19 + j * 19));
        if (occupied.has(cell(x, z))) continue;
        const h = 14 + rand() * 15,
          w = h * (0.58 + rand() * 0.28),
          col = rand() < 0.5 ? 0xedf2d7 : 0xbecbb9;
        const tex = rand() < 0.5 ? atlas.tree : atlas.oak;
        // A horizontal crown keeps trees legible in the bird’s-eye tile.
        batch.surface(1, 1, (u, v) => [x + w * 0.74 * (u - 0.5), y + h * 0.61, z + w * 0.74 * (v - 0.5)], col, [
          tex[0],
          tex[1],
          512,
          520,
        ]);
        for (const angle of [0, Math.PI / 2]) {
          batch.surface(
            1,
            1,
            (u, v) => [
              x + w * (u - 0.5) * Math.cos(angle),
              y + h - v * (h + y - track.groundY),
              z + w * (u - 0.5) * Math.sin(angle),
            ],
            col,
            tex
          );
        }
      }
    }
  return batch.geometry();
}

export function monzaScenery(T, track) {
  const canvas = document.createElement('canvas');
  canvas.width = 2048;
  canvas.height = 1024;
  sceneryTexture(canvas.getContext('2d'));
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  // Alpha-to-coverage can discard solid panels with a constant atlas UV.
  return new T.Mesh(
    monzaGeometry(T, track),
    new T.MeshLambertMaterial({map, vertexColors: true, side: T.DoubleSide, alphaTest: 0.46})
  );
}
