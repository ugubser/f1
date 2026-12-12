// Standard race liveries. Calendar specials are separate from the baseline.
const names = {
  'Red Bull Racing': 'redbull',
  Mercedes: 'mercedes',
  Ferrari: 'ferrari',
  McLaren: 'mclaren',
  'Aston Martin': 'aston',
  Alpine: 'alpine',
  Williams: 'williams',
  'Haas F1 Team': 'haas',
  'Alfa Romeo': 'alfa',
  AlphaTauri: 'alpha',
  RB: 'rb',
  'Racing Bulls': 'rb',
  'Kick Sauber': 'sauber',
  Audi: 'audi',
  Cadillac: 'cadillac',
};
// Base, secondary, stripe, pod lettering, cover, rear wing, wing endplate,
// cockpit surround, secondary partner, badge, sidepod shoulder profile.
const specs = {
  redbull: ['141e39', 'eb1940', 'ffcb00', 'ORACLE', 'Red Bull', 'ORACLE', 'Mobil 1', 'BYBIT', 'HONDA', 'redbull', 0.93],
  mercedes: ['15181f', 'bec6ca', '00d2bc', 'PETRONAS', 'AMG', 'PETRONAS', 'INEOS', 'IWC', 'TeamViewer', '', 0.84],
  aston: ['006e60', '01443e', 'caff36', 'aramco', 'cognizant', 'aramco', 'BOSS', 'Aston Martin', 'JCB', 'astonmartin', 1.07],
  alpine: ['17202d', 'ff9dc7', '1686fc', 'BWT', 'ALPINE', 'ALPINE', 'Castrol', 'BWT', 'Microsoft', '', 1.05],
  williams: ['0843aa', '0c1737', '25b9ff', 'KOMATSU', 'DURACELL', 'WILLIAMS', 'Gulf', 'kraken', 'Stephens', '', 1.03],
  haas: ['f7f7fa', '11131a', 'ee1a31', 'HAAS', 'MoneyGram', 'HAAS', 'MoneyGram', 'HaasTooling', 'Palm Angels', '', 1.1],
  alfa: ['a81c29', '17181d', 'ffffff', 'Stake', 'Alfa Romeo', 'Stake', 'SINGHA', 'Alfa Romeo', 'KICK', '', 1.1],
  alpha: ['14233e', 'ffffff', 'ee233c', 'ALPHATAURI', 'AlphaTauri', 'HONDA', 'ORLEN', 'FLEXBOX', 'HONDA', 'honda', 0.9],
  rb: ['234bd5', 'ffffff', 'f1253c', 'VISA', 'Red Bull', 'VISA', 'ORLEN', 'Cash App', 'HONDA', 'redbull', 0.98],
  sauber: ['15191c', '28f74d', '1fe548', 'Stake', 'KICK', 'Stake', 'KICK', 'Stake', 'Claro', '', 1.12],
  audi: ['bfc3c9', '191d21', 'ff402a', 'Revolut', 'AUDI', 'AUDI', 'adidas', 'Revolut', 'BWT', 'audi', 0.91],
  cadillac: ['15161a', 'eeeef1', '9ba4b2', 'Cadillac', 'CADILLAC', 'CADILLAC', 'TWG', 'Cadillac', 'VISTAJET', 'cadillac', 1.02],
  ferrari: ['dc0922', '17191f', 'ffdc29', 'Santander', 'Ferrari', 'FERRARI', 'Shell', 'RICHARD MILLE', 'aws', 'ferrari', 0.98],
  mclaren: ['ff8505', '101219', '48bfee', 'OKX', 'McLaren', 'McLAREN', 'Hilton', 'DP WORLD', 'DEWALT', 'mclaren', 1],
};
export function teamKey(car, year, monza = false) {
  const id = names[car.teamName];
  if (typeof id !== 'string' || !Number.isInteger(year) || year < 2023 || year > 2026) return null;
  if (
    (['alfa', 'alpha'].includes(id) && year !== 2023) ||
    (['audi', 'cadillac'].includes(id) && year !== 2026) ||
    (id === 'sauber' && ![2024, 2025].includes(year)) ||
    (id === 'rb' && year === 2023)
  )
    return null;
  if (year === 2024 && (id === 'mclaren' || (monza && id === 'ferrari'))) return id;
  return id + '-' + year;
}
export function scheme(key) {
  const [id, season] = key.split('-'),
    year = Number(season) || 2024;
  const [a, b, c, pod, cover, wing, end, halo, partner, badge, shoulder] = specs[id];
  const s = {id, year, base: '#' + a, second: '#' + b, stripe: '#' + c, pod, cover, wing, end, halo, partner, badge, shoulder};
  const update = (fields) => Object.assign(s, fields);
  switch (id) {
    case 'redbull':
      if (year === 2023) update({base: '#121931', partner: 'HONDA RBPT'});
      if (year >= 2025) update({halo: '1Password', end: 'Mobil 1', second: '#e81934'});
      if (year === 2026) update({base: '#113990', stripe: '#ffda34', partner: 'Ford', wing: 'Red Bull'});
      break;
    case 'mercedes':
      if (year === 2023) update({second: '#292c32', partner: 'TeamViewer'});
      if (year >= 2025) update({base: '#aab1bb', second: '#101318', partner: 'adidas'});
      if (year === 2026) update({base: '#afb8bc', stripe: '#00f0cb', halo: 'Microsoft'});
      break;
    case 'ferrari':
      if (year === 2024) update({cover: 'hp', stripe: '#faf9f5', wing: 'hp'});
      if (year >= 2025) update({base: '#b60921', stripe: '#ffffff', pod: 'UniCredit', cover: 'hp', wing: 'hp'});
      if (year === 2026) update({second: '#ffffff', base: '#e10a1d', partner: 'IBM'});
      break;
    case 'mclaren':
      if (year === 2025) update({stripe: '#fafafa', wing: 'VELO.COM', partner: 'Google Chrome'});
      if (year === 2026) update({stripe: '#ffffff', cover: 'Mastercard', pod: 'Mastercard', wing: 'McLAREN'});
      break;
    case 'aston':
      if (year >= 2024) update({cover: 'aramco', halo: 'Cognizant', base: '#006a58'});
      if (year >= 2025) update({second: '#111e21', partner: 'Valvoline'});
      if (year === 2026) update({base: '#00594d', halo: 'HONDA', partner: 'HONDA'});
      break;
    case 'alpine':
      if (year === 2023) update({base: '#186af1', stripe: '#121729'});
      if (year >= 2025) update({base: '#0479ea', stripe: '#171a23', partner: 'eni'});
      if (year === 2026) update({base: '#0055df', second: '#ffaacb', end: 'MSC'});
      break;
    case 'williams':
      if (year === 2023) update({pod: 'WILLIAMS', end: 'Gulf', stripe: '#e14444'});
      if (year >= 2025) update({base: '#113ed5', pod: 'Atlassian', wing: 'Atlassian', stripe: '#ffffff', badge: 'atlassian'});
      if (year === 2026) update({second: '#0e1c47', cover: 'Barclays', partner: 'DURACELL'});
      break;
    case 'haas':
      if (year === 2023) update({base: '#1a1b22', second: '#f5f5f7'});
      if (year === 2025) update({partner: 'TOYOTA GAZOO Racing', second: '#292d37'});
      if (year === 2026) update({second: '#e31b27', stripe: '#14181d', cover: 'TOYOTA', halo: 'TGR', wing: 'TOYOTA', end: 'GR'});
      break;
    case 'rb':
      if (year >= 2025) update({base: '#f6f6f9', second: '#1731ab', stripe: '#ffda31', wing: 'VISA'});
      if (year === 2026) update({second: '#1441c7', partner: 'Ford', end: 'Ford'});
      break;
    case 'sauber':
      if (year === 2025) update({base: '#2bff44', second: '#101519', stripe: '#f1f2f2'});
  }
  return s;
}
