// Reduce the completed calendar to the distinct driver numbers per team and year.
// No personal details, raw API responses or session state are shipped.
import {HistoryService} from '../../services/history.mjs';
import {writeFile} from 'node:fs/promises';
const history = new HistoryService();
const entries = {};
for (let year = 2023; year <= 2026; year++) {
  const teams = (entries[year] = {});
  for (const race of (await history.races({year})).races) {
    const drivers = await history.load('drivers', {session_key: String(race.session_key)});
    if (!drivers.length) throw Error('Missing drivers for ' + race.session_key);
    for (const {driver_number: n, team_name: name} of drivers) {
      const numbers = (teams[name] ??= []);
      if (!numbers.includes(n)) numbers.push(n);
    }
  }
}
await writeFile(new URL('entries.json', import.meta.url), JSON.stringify(entries, null, 2) + '\n');
