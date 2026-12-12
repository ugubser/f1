// Original 2024 Italian GP liveries. Rectangles are in atlas pixels, top left origin.
// Each side of the chassis reads independently, including the racing numbers.
import {scheme} from './teams.js';
import {marks} from './marks.js';

export function monzaRace(state) {
  return state?.source === 'history' && state.session?.key === 9590 && state.session.circuit === 'Monza';
}
export function pilotTeam(car) {
  if (car.teamName === 'Ferrari' && [16, 55].includes(car.driverNumber)) return 'ferrari';
  if (car.teamName === 'McLaren' && [4, 81].includes(car.driverNumber)) return 'mclaren';
  return null;
}
export const panels = {
  pod: [8, 8, 506, 232],
  podLeft: [526, 8, 506, 232],
  cover: [8, 256, 506, 288],
  coverLeft: [526, 256, 506, 288],
  nose: [1056, 8, 256, 960],
  rear: [8, 560, 1024, 164],
  front: [8, 740, 1024, 128],
  flank: [8, 884, 334, 128],
  flankLeft: [354, 884, 334, 128],
  wheel: [1328, 8, 496, 496],
  end: [1328, 520, 416, 296],
  tip: [1328, 832, 416, 180],
  mirror: [1760, 664, 272, 112],
  floor: [1760, 792, 272, 104],
  halo: [1760, 912, 272, 96],
  fin: [704, 884, 328, 128],
};
const black = '#101219',
  red = '#dc0922',
  orange = '#ff8505',
  white = '#fff',
  yellow = '#ffdd23';
const tau = 2 * Math.PI;
export function paintLivery(c, team, number, compound) {
  const ferrari = team === 'ferrari',
    paint = ferrari ? red : orange;
  const rect = (x, y, w, h, color) => {
    c.fillStyle = color;
    c.fillRect(x, y, w, h);
  };
  const disc = (x, y, r, color) => {
    c.fillStyle = color;
    c.beginPath();
    c.arc(x, y, r, 0, tau);
    c.fill();
  };
  // Mirror the paint and sticker positions on the opposite side, keeping each logo readable.
  let facing = 1;
  const text = (str, x, y, size, width, color = white, style = 'bold') => {
    c.font = style + ' ' + size + 'px Arial, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.save();
    c.translate(x, y);
    c.scale(facing, 1);
    c.fillStyle = color;
    c.fillText(str, 0, 0, width);
    c.restore();
  };
  const mark = (name, x, y, size, color = white) => {
    c.save();
    c.translate(x, y);
    c.scale((facing * size) / 24, size / 24);
    c.translate(-12, -12);
    c.fillStyle = color;
    c.fill(new Path2D(marks[name]));
    c.restore();
  };
  const hp = (x, y, r) => {
    disc(x, y, r + 3, white);
    mark('hp', x, y, r * 2, '#007ccc');
  };
  const shell = (x, y, r) => {
    disc(x, y, r, white);
    disc(x, y, r * 0.94, yellow);
    mark('shell', x, y, 2 * r, '#dc111f');
  };
  const chrome = (x, y, r) => {
    for (const [i, col] of ['#ed3735', '#f9c42d', '#15ac61'].entries()) {
      const a = tau * (i / 3 - 0.42);
      c.beginPath();
      c.moveTo(x, y);
      c.arc(x, y, r, a, a + tau / 3 + 0.01);
      c.fillStyle = col;
      c.fill();
    }
    disc(x, y, 0.52 * r, white);
    disc(x, y, 0.45 * r, '#2787f5');
  };
  const raceNumber = (x, y, size) => {
    c.font = 'italic 1000 ' + size + 'px Arial, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.lineWidth = size * 0.06;
    c.strokeStyle = ferrari ? yellow : white;
    c.strokeText(number, x, y);
    c.fillStyle = black;
    c.fillText(number, x, y);
  };
  const panel = (key, color, draw) => {
    const [x, y, w, h] = panels[key];
    c.save();
    c.translate(x, y);
    rect(-4, -4, w + 8, h + 8, color);
    c.beginPath();
    c.rect(0, 0, w, h);
    c.clip();
    draw(w, h);
    c.restore();
  };
  const sides = (key, width, color, draw) => {
    for (const left of [false, true]) {
      panel(left ? key + 'Left' : key, color, (w) => {
        facing = left ? -1 : 1;
        if (left) c.translate(w, 0);
        c.scale((facing * w) / width, 1);
        draw();
      });
    }
    facing = 1;
  };
  rect(0, 0, 2048, 1024, white);
  const spec = team.includes('-') ? scheme(team) : null;
  if (spec) seasonal(c, spec, number, {panel, sides, mark, disc, text, rect, shell, hp, chrome});
  else {
    sides('pod', 1024, ferrari ? paint : black, () => {
      if (ferrari) {
        for (const [dy, col] of [
          [0, yellow],
          [14, white],
        ]) {
          c.beginPath();
          c.moveTo(0, dy + 6);
          c.bezierCurveTo(570, dy + 40, 830, dy - 80, 922, dy + 218);
          c.strokeStyle = col;
          c.lineWidth = 13;
          c.stroke();
        }
        c.save();
        c.translate(303, 129);
        c.rotate(-0.19);
        text('Ray-Ban', 0, 0, 100, 360, white, 'italic bold');
        c.restore();
        text('CEVA', 577, 85, 48, 172);
        text('LOGISTICS', 577, 114, 18, 160);
        text('PERONI', 577, 159, 35, 170);
        text('NASTRO AZZURRO', 577, 185, 15, 170);
        shell(779, 124, 86);
        mark('puma', 976, 94, 84);
      } else {
        c.fillStyle = orange;
        c.fill(new Path2D('M0 0H280L440 232H0ZM735 0H1024V153L870 183Z'));
        text('OKX', 570, 120, 166, 330);
        text('VELO', 896, 70, 69, 208, black, 'bold italic');
      }
    });
    sides('cover', 1024, ferrari ? red : black, () => {
      if (ferrari) {
        rect(0, 260, 1024, 12, yellow);
        rect(0, 272, 1024, 10, white);
        text('Santander', 337, 195, 65, 385);
        hp(699, 128, 110);
        text('ZCG', 923, 51, 39, 130);
        text('aws', 928, 179, 53, 130);
      } else {
        c.fillStyle = orange;
        c.fill(new Path2D('M0 0H70L500 288H0ZM638 0H1024V70H862Z'));
        text('Chrome', 605, 132, 117, 456, white, '500');
        chrome(605 + facing * 47, 140, 39);
        mark('cisco', 890, 191, 132);
        mark('dell', 274, 214, 115, black);
      }
    });
    panel('fin', paint, () => raceNumber(165, 71, 140));
    panel('rear', ferrari ? white : black, () => {
      if (ferrari) {
        rect(0, 0, 124, 164, black);
        rect(900, 0, 124, 164, black);
        hp(354, 82, 73);
        hp(670, 82, 73);
      } else {
        text('VELO.COM', 512, 82, 153, 905, white, 'bold italic');
        rect(4, 153, 1016, 6, orange);
      }
    });
    panel('front', ferrari ? white : orange, () => {
      for (const x of [264, 760])
        if (ferrari) hp(x, 64, 57);
        else text('OKX', x, 66, 120, 318, black);
    });
    panel('nose', paint, () => {
      raceNumber(128, 123, 149);
      if (ferrari) {
        rect(0, 226, 256, 14, white);
        rect(0, 242, 256, 12, yellow);
        shell(128, 360, 82);
        text('aws', 128, 502, 69, 168);
        text('Palantir', 128, 596, 46, 211);
        text('HCLSoftware', 128, 681, 43, 238);
        text('Santander', 128, 805, 53, 231);
        rect(96, 904, 64, 51, yellow);
        mark('ferrari', 128, 929, 44, black);
      } else {
        text('DP WORLD', 128, 256, 44, 205, black);
        text('DEWALT', 128, 343, 47, 208, black);
        text('OKX', 128, 457, 84, 201, black);
        text('VELO', 128, 577, 64, 200, black);
        rect(0, 682, 256, 278, black);
        chrome(128, 781, 79);
        mark('mclaren', 128, 900, 225, orange);
      }
    });
    sides('flank', 680, ferrari ? red : black, () => {
      if (ferrari) {
        c.fillStyle = yellow;
        c.fill(new Path2D('M25 8H126L120 77L75 118L30 77Z'));
        mark('ferrari', 75, 53, 79, black);
        text('RICHARD MILLE', 355, 72, 49, 401);
        rect(587, 0, 23, 128, white);
        rect(616, 0, 18, 128, yellow);
      } else {
        text('RICHARD MILLE', 318, 39, 50, 548);
        text('DP WORLD', 316, 97, 44, 427);
      }
    });
  }
  panel('wheel', black, () => {
    const colour = {HARD: white, MEDIUM: '#ffdc20', SOFT: '#f82739', INTERMEDIATE: '#2ada68', WET: '#2582ff'}[compound];
    for (const [r, col] of [
      [242, '#24242b'],
      [232, colour || black],
      [224, '#17181d'],
      [181, '#484952'],
      [174, black],
      [153, ferrari ? '#a7071a' : '#25272c'],
    ])
      disc(248, 248, r, col);
    if (!ferrari && (!spec || spec.id === 'mclaren')) chrome(248, 248, 140);
    else if (spec) {
      disc(248, 248, 145, spec.stripe);
      disc(248, 248, 134, spec.second);
    }
    for (const [r, col] of [
      [100, black],
      [65, ferrari ? yellow : '#c2ff3d'],
      [55, black],
      [34, '#737680'],
      [26, '#131419'],
    ])
      disc(248, 248, r, col);
    for (const [i, title] of ['P ZERO', 'PIRELLI'].entries()) {
      c.save();
      c.translate(248, 248);
      c.rotate(i * Math.PI);
      for (const [j, ch] of [...title].entries()) {
        c.save();
        c.rotate((j - (title.length - 1) / 2) * 0.14);
        text(ch, 0, -202, 34, 30, colour || '#787878', 'bold italic');
        c.restore();
      }
      c.restore();
    }
  });
  if (spec) return;
  panel('end', black, () => {
    rect(0, 0, 416, 132, paint);
    if (ferrari) {
      shell(56, 65, 43);
      text('V-Power', 255, 68, 77, 295);
      text('VGW PLAY', 202, 173, 51, 351);
      hp(104, 250, 38);
    } else {
      mark('dropbox', 62, 69, 74, black);
      text('Dropbox', 248, 65, 73, 266, black);
      text('Hilton', 169, 231, 59, 250);
    }
  });
  panel('tip', paint, () => text(ferrari ? 'Santander' : 'VELO', 208, 96, 92, 377, ferrari ? white : black, 'bold italic'));

  panel('mirror', ferrari ? red : black, () => (ferrari ? text('aws', 134, 48, 97, 245) : mark('mclaren', 132, 56, 239, orange)));
  panel('floor', black, () => text(ferrari ? 'VGW PLAY' : 'DEWALT', 136, 54, 62, 253, ferrari ? white : yellow));
  panel('halo', ferrari ? red : black, () => text(ferrari ? 'RICHARD MILLE' : 'McLaren', 136, 49, 51, 251));
}

// Keep the close-up pilot's UV layout, tyre artwork and mirrored lettering.
// Each constructor has a characteristic sweep, wing pattern and engine cover.
function seasonal(c, s, number, {panel, sides, mark, disc, text, rect, shell, hp, chrome}) {
  const {base, second, stripe, id, year} = s;
  const dark = '#10121b';
  const contrast = (col) =>
    parseInt(col.slice(1, 3), 16) * 0.3 + parseInt(col.slice(3, 5), 16) * 0.59 + parseInt(col.slice(5), 16) * 0.11 > 148
      ? dark
      : white;
  const path = (d, color) => {
    c.fillStyle = color;
    c.fill(new Path2D(d));
  };
  const accent = (label, x, y, w, h, col) => {
    const symbol = {
      VISA: 'visa',
      Ford: 'ford',
      HONDA: 'honda',
      adidas: 'adidas',
      AUDI: 'audi',
      'Cash App': 'cashapp',
      Revolut: 'revolut',
    }[label];
    if (label === 'hp') hp(x, y, h * 0.49);
    else if (label === 'Shell') shell(x, y, h * 0.44);
    else if (label === 'Mastercard') {
      disc(x - h * 0.31, y, h * 0.45, '#eb001b');
      disc(x + h * 0.31, y, h * 0.45, '#ff9900');
      mark('mastercard', x, y, h * 1.62, white);
    } else if (symbol)
      mark(symbol, x, y, Math.min(w, h * ({audi: 2.3, visa: 2.7, revolut: 2.7, ford: 2, honda: 1.3}[symbol] || 1.35)), col);
    else text(label, x, y, h, w, col, ['HAAS', 'ALPINE', 'Stake', 'KICK', 'AMG'].includes(label) ? 'italic 1000' : 'bold');
  };
  const bull = ['redbull', 'rb'].includes(id);
  const podColor = id === 'alpine' ? second : id === 'mclaren' ? dark : base;
  const coverColor = ['mclaren', 'audi'].includes(id) || (id === 'ferrari' && year === 2026) ? second : base;
  sides('pod', 1024, podColor, () => {
    if (id === 'cadillac' && c.getTransform().a < 0) rect(0, 0, 1024, 232, second);
    const panelColor = id === 'cadillac' && c.getTransform().a < 0 ? second : podColor;
    const angle = year === 2023 ? 125 : year === 2024 ? 93 : year === 2025 ? 50 : 24;
    path('M0 0H430L0 ' + angle + 'Z', stripe);
    if (id === 'haas') path('M0 0H201L71 232H0Z M787 232L1024 38V232Z', second);
    if (id === 'mercedes' || id === 'aston') path('M0 166 Q405 255 1024 124 L1024 161 Q550 268 0 185Z', stripe);
    if (id === 'mclaren' || id === 'williams') path('M0 201L815 189L1024 12V232H0Z', id === 'mclaren' ? base : second);
    if (id === 'alpine') path('M0 0H327L111 232H0Z M950 0H1024V232H770Z', base);
    if (id === 'sauber' || id === 'audi' || id === 'alpha' || id === 'rb')
      path('M0 0H184L54 218H0Z M680 232L1024 104V232Z', second);
    if (id === 'ferrari') shell(207, 118, 91);
    if (id === 'williams' && year >= 2025) mark('atlassian', 193, 119, 120);
    const shift = id === 'ferrari' || id === 'williams' ? 84 : 0;
    accent(
      s.pod,
      512 + shift,
      116,
      724 - shift,
      id === 'redbull' ? 126 : 144,
      id === 'alpine' ? '#1054a0' : contrast(panelColor)
    );
    if (id === 'redbull') text('Red Bull RACING', 534, 200, 28, 483);
    if (id === 'mercedes') rect(824, 60, 20, 84, stripe);
  });
  sides('cover', 1024, coverColor, () => {
    const ink = contrast(coverColor);
    path('M0 275L1024 206V288H0Z', stripe);
    if (bull) {
      disc(567, 158, 110, yellow);
      mark('redbull', 550, 156, 699, '#df1030');
      accent(s.partner, 858, 71, 220, 54, ink);
    } else if (id === 'mercedes') {
      for (let j = 1; j <= 4; j++) for (let i = 1; i < 11; i++) text('✦', 45 * i + j * 35, j * 43 + 31, 28, 27, '#8a929a');
      disc(713, 145, 94, ink);
      disc(713, 145, 86, coverColor);
      path('M713 55L725 139L792 188L713 159L634 188L701 139Z', ink);
      text('AMG', 385, 152, 90, 340, ink, 'italic 1000');
    } else if (id === 'alpine') {
      path('M0 288L629 205L1009 30L1024 62L680 260L412 288Z', second);
      text('A L P I N E', 535, 122, 93, 773, white, 'italic 1000');
    } else if (id === 'aston') {
      mark('astonmartin', 551, 108, 400);
      text(s.cover, 557, 193, 68, 680);
    } else if (id === 'mclaren' && year < 2026) {
      path('M0 0H1024L870 96L0 142Z', base);
      mark('mclaren', 519, 166, 465, base);
      chrome(818, 159, 65);
    } else {
      if (id === 'sauber') path('M0 0L1024 155V223L0 105Z', second);
      accent(s.cover, 594, 141, 722, 128, id === 'sauber' ? contrast(second) : ink);
      if (id === 'ferrari') mark('ferrari', 267, 143, 145, ink);
    }
    text(String(number), 112, 131, 118, 175, ink, 'italic 1000');
  });
  const wing = ['haas', 'aston', 'alpine', 'ferrari'].includes(id) ? base : dark;
  panel('rear', wing, () => {
    rect(0, 151, 1024, 13, stripe);
    accent(s.wing, 512, 81, 900, 132, contrast(wing));
  });
  panel('front', wing, () => {
    for (const x of [256, 768]) accent(s.end, x, 65, 397, 90, contrast(wing));
  });
  panel('nose', base, () => {
    const ink = contrast(base);
    path('M0 0H30L13 640L42 960H0Z M256 0H226L243 640L214 960H256Z', stripe);
    if (bull) rect(0, 673, 256, 287, yellow);
    if (id === 'rb') rect(0, 672, 256, 288, second);
    text(String(number), 128, 126, 161, 197, ink, 'italic 1000');
    rect(30, 229, 196, 8, stripe);
    accent(s.pod, 128, 336, 200, 60, ink);
    accent(s.partner, 128, 464, 196, 50, ink);
    accent(s.end, 128, 588, 189, 55, ink);
    if (s.badge) mark(s.badge, 128, 812, 194, bull ? '#ef152b' : ink);
    else accent(s.wing, 128, 810, 205, 57, ink);
  });
  sides('flank', 680, base, () => {
    rect(0, 108, 680, 16, stripe);
    accent(s.partner, 342, 59, 535, 68, contrast(base));
  });
  panel('end', base, () => {
    rect(0, 153, 416, 143, second);
    accent(s.end, 208, 72, 364, 84, contrast(base));
    accent(s.partner, 208, 218, 302, 59, contrast(second));
  });
  for (const [key, label, color] of [
    ['fin', String(number), base],
    ['mirror', s.partner, second],
    ['tip', s.end, base],
    ['floor', s.pod, dark],
    ['halo', s.halo, base],
  ])
    panel(key, color, (w, h) => {
      rect(0, 0, w, 5, stripe);
      accent(label, w / 2, h / 2, w * 0.9, h * 0.55, contrast(color));
    });
}
