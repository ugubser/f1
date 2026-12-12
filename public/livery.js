// Original 2024 Italian GP liveries. Rectangles are in atlas pixels, top left origin.
// Each side of the chassis reads independently, including the racing numbers.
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
    if (!ferrari) chrome(248, 248, 140);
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
