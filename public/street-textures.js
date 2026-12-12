// Procedural facades, signage and wrapping display artwork. No photo or network assets.
export const screen = [4, 4, 1016, 504],
  windows = [1028, 4, 504, 504],
  wall = [1540, 4, 504, 504];
export const boards = Array.from({length: 6}, (_, i) => [4 + (i % 2) * 768, 520 + 166 * Math.floor(i / 2), 760, 158]);
export const balloon = [1540, 520, 504, 456];

export function streetTexture(c, id) {
  let seed = id;
  const random = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296;
  const rect = (x, y, w, h, fill) => {
    c.fillStyle = fill;
    c.fillRect(x, y, w, h);
  };
  const text = (name, x, y, size, width, color, style = '900') => {
    c.font = style + ' ' + size + 'px Arial, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = color;
    c.fillText(name, x, y, width);
  };
  const patch = ([x, y, w, h], fn) => {
    c.save();
    c.translate(x, y);
    c.beginPath();
    c.rect(-2, -2, w + 4, h + 4);
    c.clip();
    fn(w, h);
    c.restore();
  };
  rect(0, 0, 2048, 1024, 'white');
  const signs = {
    22: [
      ['#101319', '#fff', '#MonacoGP'],
      ['#2b2824', '#faf6eb', 'Fairmont   MONTE CARLO'],
      ['#8d1220', '#fff', 'CASINO   MONTE-CARLO'],
      ['#721334', '#fff', 'QATAR AIRWAYS'],
      ['#9c1823', '#fff', 'MONTE-CARLO'],
      ['#262829', '#eedbbb', 'HÔTEL DE PARIS'],
    ],
    152: [
      ['#00a785', '#fff', 'aramco'],
      ['#081e59', '#87ecff', 'aramco'],
      ['#10112d', '#ff67ae', 'LAS   VEGAS'],
      ['#131226', '#ffbd43', 'BELLAGIO'],
      ['#281134', '#ff5590', 'PARIS'],
      ['#091729', '#57d7ff', 'GRAND  PRIX'],
    ],
    61: [
      ['#00452d', '#ffda67', 'ROLEX'],
      ['#16275d', '#fff', 'SINGAPORE AIRLINES'],
      ['#172251', '#fad57a', 'SINGAPORE'],
      ['#0e3431', '#e6c68a', 'THE FULLERTON HOTEL'],
      ['#1c2b48', '#fff', 'MARINA  BAY  SANDS'],
      ['#142146', '#fff', 'Singapore Flyer'],
    ],
  }[id];
  signs.forEach(([bg, fg, label], i) =>
    patch(boards[i], (w, h) => {
      rect(-2, -2, w + 4, h + 4, bg);
      if (id === 152) {
        c.shadowColor = fg;
        c.shadowBlur = 16;
      }
      text(label, w / 2, h * 0.55, i === 0 && id === 61 ? 112 : 99, w * 0.91, fg, i === 0 && id === 61 ? 'normal' : 'bold');
    })
  );
  patch(windows, (w, h) => {
    const day = id === 22;
    rect(-3, -3, w + 6, h + 6, day ? '#edded6' : '#081224');
    const nx = day ? 6 : 15,
      ny = day ? 5 : 14;
    for (let j = 0; j < ny; j++)
      for (let i = 0; i < nx; i++) {
        const a = w / nx,
          b = h / ny,
          x = a * i,
          y = b * j;
        if (day) {
          rect(x + 6, y + 6, a - 12, b - 8, '#333942');
          rect(x + 10, y + 8, a - 20, b - 13, random() < 0.4 ? '#7e99a5' : '#526778');
          rect(x + 12, y + 8, random() * 25, b - 13, '#eee6db');
          rect(x + 39, y + 5, 3, b - 12, '#dad8cc');
          rect(x, y + 3, a, 22, '#12182f77');
          rect(x, y + b - 32, a, 29, '#2c3854ac');
          for (let u = 0; u < 8; u++) rect(x + (u * a) / 8, y + b - 32, 2, 29, '#22222c');
          rect(x, y + b - 32, a, 4, '#11171c');
          rect(x, y + b - 3, a, 5, '#fff4ea');
        } else {
          const lit = random() < 0.43;
          rect(
            x + 1,
            y + 2,
            a - 2,
            b - 5,
            lit ? ['#ffdf90', '#ffd5a3', '#cfecff', '#a1bad5'][Math.floor(4 * random())] : '#1a2942'
          );
          rect(x + 2, y + 8, a * 0.9, b * 0.7, '#0409258c');
          rect(x + a * 0.49, y, 2, b, '#151f31');
          rect(x, y + b - 3, a, 2, id === 152 ? '#b16432' : '#536686');
        }
      }
  });
  if (id === 22) {
    patch(screen, (w, h) => {
      rect(-2, -2, w + 4, h + 4, '#343944');
      for (let i = 0; i < 8; i++)
        for (let j = 0; j < 4; j++) {
          const x = i * 127,
            y = j * 126;
          rect(x + 2, y, 122, 119, '#151c22');
          rect(x + 11, y + 19, 103, 83, '#394854');
          rect(x + 14, y + 20, random() * 39, 84, '#c2c3b7');
          rect(x + 17, y + 21, 98, 18, '#06071073');
          rect(x + 72, y + 18, 4, 87, '#172327');
          const people = 2 + Math.floor(random() * 8);
          for (let k = 0; k < people; k++) {
            const u = x + 11 + random() * 104,
              v = y + 44 + random() * 16;
            const shirt = ['#fdf5dc', '#c11a2d', '#131529', '#adbfcf', '#37638d'][Math.floor(5 * random())];
            rect(u - 2, v + 2, 12, 29, shirt);
            rect(u - 1, v + 25, 10, 22, '#222432');
            rect(u - 3, v + 5, 3, 19, '#ba8f6e');
            rect(u + 9, v + 5, 3, 19, '#da9981');
            c.fillStyle = '#d19c7f';
            c.beginPath();
            c.ellipse(u + 4, v - 3, 4.7, 6.5, 0, 0, 2 * Math.PI);
            c.fill();
            rect(u - 1, v - 10, 10, 4, random() < 0.7 ? '#2c2424' : shirt);
          }
          rect(x, y + 68, 127, 48, '#2435477d');
          for (let r = 1; r < 6; r++) rect(x + 21 * r, y + 69, 1.5, 48, '#b3c3c17d');
          rect(x, y + 68, 127, 2, '#e3ece4');
          rect(x, y + 82, 127, 34, '#324857aa');
          rect(x, y + 82, 127, 3, '#c0c4ad');
          rect(x + 4, y, 7, 126, '#f7ecd5');
          rect(x, y + 116, 127, 10, '#f0e7da');
        }
    });
    patch(wall, (w, h) => {
      const glow = c.createRadialGradient(w * 0.5, 10, 5, w * 0.5, 50, 460);
      glow.addColorStop(0, '#ffeab9');
      glow.addColorStop(0.45, '#916744');
      glow.addColorStop(1, '#252730');
      rect(-3, -3, w + 6, h + 6, glow);
      for (let y = 0; y <= h; y += 63) rect(0, y, w, 2, '#100e11ac');
      for (let x = 0; x <= w; x += 84) rect(x, 0, 2, h, '#100e11ad');
      for (let j = 0; j < 3000; j++) rect(random() * w, random() * h, 2, 4, '#22171623');
      rect(0, 0, 23, h, '#1b1a1b');
      rect(23, 0, 8, h, '#463630');
    });
  }
  if (id === 152) {
    patch(screen, (w, h) => {
      rect(-3, -3, w + 6, h + 6, '#080324');
      c.translate(w / 2, h / 2);
      for (let i = 0; i < 10; i++) {
        c.strokeStyle = ['#fb3765', '#14eaff', '#ffb149', '#8937f8'][i % 4];
        c.shadowColor = c.strokeStyle;
        c.shadowBlur = 14;
        c.lineWidth = i % 2 ? 4 : 8;
        c.beginPath();
        const a = 283 + i * 41,
          b = 95 + i * 29;
        c.moveTo(0, -b);
        c.lineTo(a, 0);
        c.lineTo(0, b);
        c.lineTo(-a, 0);
        c.closePath();
        c.stroke();
      }
      c.shadowBlur = 12;
      c.shadowColor = '#ff1686';
      text('LAS VEGAS', 0, 3, 86, 464, '#fff4dc', 'italic 900');
      c.shadowBlur = 0;
      for (let i = -500; i < 510; i += 14)
        for (let j = -240; j < 250; j += 14) {
          if (Math.abs(i) < 240 && Math.abs(j) < 60) continue;
          rect(i, j, 3, 3, random() < 0.4 ? '#fdf7d6' : '#4952e7');
        }
      for (let i = -508; i < 510; i += 4) rect(i, -252, 1, 504, '#07031566');
    });
    patch(balloon, (w, h) => {
      rect(-2, -2, w + 4, h + 4, '#153d8d');
      for (let i = 0; i < 7; i++) {
        const x = (i * w) / 7;
        rect(x, 0, 6, h, '#ffb643');
        rect(x + 5, 0, 3, h, '#fff8cc');
        for (let y = 0; y < h; y += 13) rect(x + 12, y, 4, 6, '#2bbafa');
      }
      rect(0, 145, w, 163, '#201038b9');
      c.shadowBlur = 15;
      c.shadowColor = '#ff3311';
      text('Paris', w * 0.5, h * 0.52, 162, 442, '#fff8c4', 'italic bold');
    });
  }
}
