// Original close-up artwork. Team colour and lettering follow the outer shell
// catalogue. Each paint boundary follows a joint, lip or fold in cockpit.mjs.
const chalk = '#f7f9f9',
  carbon = '#11141b',
  silver = '#989fac';
const {PI: pi, cos, sin} = Math;
const ink = (c) => {
  const [r, g, b] = c
    .slice(1)
    .match(/../g)
    .map((x) => parseInt(x, 16));
  return r * 0.26 + g * 0.65 + b * 0.09 > 145 ? carbon : chalk;
};

function crown({g, fill, disc, text}, number, colour, accent, id) {
  const bright = ink(colour);
  g.translate(508, 508);
  g.rotate(-0.22);
  const stroke = (style, width) => {
    g.lineWidth = width;
    g.strokeStyle = style;
    g.stroke();
  };
  if (number === 16) {
    for (const side of [-1, 1]) {
      fill(128 * side - 12, -580, 24, 1160, chalk);
      fill(287 * side - 10, -580, 20, 1160, chalk);
    }
    fill(-560, -124, 1120, 32, chalk);
    fill(-122, -542, 244, 628, chalk);
    text('16', 0, -72, 203, 221, '#aa111e', 'italic bold');
    return;
  }
  if (id === 'mclaren' && number !== 81) {
    for (let row = -4; row < 5; row++)
      for (let col = -4; col < 5; col++) {
        const x = col * 187 + (row % 2) * 86,
          y = row * 164;
        g.beginPath();
        for (let i = 0; i <= 48; i++) {
          const a = (2 * pi * i) / 48,
            r = 74 + 13 * sin(3 * a + x) + 9 * cos(2 * a + y);
          g.lineTo(x + r * cos(a), y + r * sin(a));
        }
        stroke(carbon, 17);
      }
  } else {
    // Original, symmetric visor sweeps, crown starbursts and racing stripes.
    // The number stays legible through the tilt of the helmet.
    for (const side of [-1, 1]) {
      g.save();
      g.scale(side, 1);
      switch (number % 3) {
        case 0:
          for (let i = 0; i < 5; i++) {
            g.beginPath();
            g.moveTo(127 + i * 62, -646);
            g.bezierCurveTo(600 + i * 42, -245, 6 + i * 55, -257, 146 + i * 82, 630);
            stroke(bright, i % 2 ? 13 : 41);
            stroke(accent, i % 2 ? 4 : 26);
          }
          break;
        case 1:
          for (let i = 0; i < 5; i++) {
            g.beginPath();
            const a = i * 0.73 + 0.07;
            g.moveTo(60, 31);
            g.lineTo(775 * sin(a), 775 * cos(a));
            g.lineTo(295 * sin(a + 0.23), 295 * cos(a + 0.23));
            g.closePath();
            g.fillStyle = accent;
            g.fill();
            stroke(bright, 14);
          }
          break;
        default:
          for (let i = 0; i < 3; i++) {
            g.beginPath();
            g.moveTo(70 + i * 98, -611);
            g.lineTo(328 + i * 108, -10);
            g.lineTo(93 + i * 98, 611);
            stroke(bright, i === 1 ? 99 : 20);
            stroke(accent, i === 1 ? 58 : 6);
          }
      }
      g.restore();
    }
  }
  disc(0, -42, 202, chalk);
  disc(0, -42, 189, carbon);
  text(String(number), 0, -35, 259, 311, bright === carbon ? colour : chalk, 'italic bold');
}

export function drawTeam(p, s, numbers, colours) {
  const {id, year, base, second, stripe, pod, cover, wing, end, halo, partner} = s;
  const {g, area, fill, text, disc} = p;
  const red = id === 'ferrari',
    orange = id === 'mclaren';
  const centre = {
    redbull: stripe,
    mercedes: year < 2025 ? '#822338' : second,
    aston: base,
    alpine: second,
    williams: second,
    haas: stripe,
    alfa: base,
    alpha: second,
    rb: second,
    sauber: second,
    audi: stripe,
    cadillac: second,
    ferrari: year === 2024 ? chalk : base,
    mclaren: base,
  }[id];
  const paint = orange ? '#232a34' : base;
  const c = ink(paint);
  const wedge = (x, y, run, height, lean, color) => {
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + run, y);
    g.lineTo(x + run + lean, y + height);
    g.lineTo(x + lean, y + height);
    g.fillStyle = color;
    g.fill();
  };
  area('crown', carbon, (w, h) => {
    const a = orange ? 488 : red ? 851 : 689;
    for (const side of [-1, 1]) {
      g.save();
      if (side === 1) {
        g.translate(w, 0);
        g.scale(-1, 1);
      }
      wedge(0, 0, a - 40, h, 65, paint);
      wedge(a - 58, 0, 17, h, 53, stripe);
      wedge(a - 19, 0, 8, h, 53, second);
      g.restore();
    }
    fill(a, 0, w - a * 2, h, centre);
    if (orange) {
      text(halo, 762, 98, 40, 296, carbon);
      text(partner, 1270, 98, 39, 269, carbon);
    } else if (red) {
      text(cover, 1012, 91, 74, 260, year === 2024 ? '#1475bf' : chalk, 'italic bold');
      text(partner, 686, 98, 40, 210, c);
      text('SCUDERIA', 1332, 98, 33, 221, c);
    } else {
      text(halo, 1012, 91, 65, 509, ink(centre), 'italic bold');
    }
    const x = orange ? 303 : red ? 343 : 378;
    text(end, x, 99, 43, orange ? 233 : 276, c);
    text(red ? halo : orange ? 'McLaren' : partner, w - x, 99, 41, orange ? 251 : 347, c);
  });
  area('front', carbon, (w) => {
    text(red ? 'SCUDERIA FERRARI' : wing, w / 2, 60, 53, 469);
    text(pod, 541, 60, 40, 283);
    text(orange ? 'RICHARD MILLE' : cover, w - 541, 60, 41, 250);
    fill(0, 119, w, 4, stripe);
  });
  area('bridge', paint, (w) => {
    if (orange) {
      for (const x of [275, 705]) {
        text('Estrella', x, 175, 58, 255);
        text('Galicia', x, 228, 56, 227);
        text('0,0', x, 279, 39, 127);
        text(pod, x, 339, 36, 195);
      }
    } else {
      const line = red && year === 2024 ? 'PERONI' : pod;
      text(line, 490, 237, 127, 685, c, 'bold', red ? 'DejaVu Serif' : 'DejaVu Sans');
      text(line === 'PERONI' ? 'N A S T R O    A Z Z U R R O' : partner, 490, 330, 36, 500, c);
    }
    for (const side of [-1, 1]) {
      const x = side === 1 ? w - 112 : -116;
      wedge(x, 0, 228, 388, side * 85, second);
      wedge(x + (side === 1 ? -24 : 232), 0, 19, 388, side * 85, stripe);
    }
    fill(0, 391, w, 84, carbon);
    for (const x of [105, 330, 650, 875]) {
      disc(x, 404, 10, silver);
      disc(x, 404, 5, carbon);
    }
  });
  area('mirror', paint, () => {
    fill(0, 0, 640, 15, stripe);
    text(orange ? 'OKX' : red ? 'VGW PLAY' : end, 320, 108, 116, 488, c);
  });
  area('bib', paint, () => {
    text(orange ? 'FxPro' : red ? 'Ray-Ban' : halo, 305, 192, 66, 404, c, 'italic bold');
    fill(0, 307, 612, 4, '#0009');
  });
  area('shoulder', paint, () => {
    wedge(274, 0, 172, 680, 88, second);
    wedge(251, 0, 17, 680, 88, stripe);
    fill(81, 0, 4, 680, carbon);
    fill(85, 0, 2, 680, '#fff4');
    g.translate(184, 257);
    g.rotate(-pi * 0.5);
    text(orange ? 'SMART' : red ? 'CEVA' : partner, 0, -28, 38, 288, c);
    text(orange || red ? 'LOGISTICS' : cover, 0, 15, 30, 312, c);
  });
  area('rail', carbon, () => text(red ? 'SCUDERIA' : orange ? 'McLaren' : wing, 490, 93, 108, 733));
  area('dial', carbon, () => {
    disc(235, 235, 205, stripe);
    disc(235, 235, 165, '#0e1d2b');
    fill(206, 24, 58, 144, chalk);
  });
  numbers.forEach((n, slot) => {
    area(
      'wheel',
      '#081519',
      () => {
        text(String(n), 305, 166, 176, 215, '#ccf9eb');
        for (let i = 0; i < 7; i++) {
          fill(32, 53 + i * 37, 96 + (i % 3) * 19, 9, '#36837c');
          fill(447, 53 + i * 37, 91 - i * 8, 9, '#806646');
        }
      },
      slot
    );
    area('nose', paint, () => text(String(n), 244, 342, 327, 396, orange ? base : c, 'italic bold'), slot);
    const shell = '#' + colours[slot];
    area('helmet', shell, () => crown(p, n, shell, id === 'alpine' ? second : stripe, id), slot);
  });
}
