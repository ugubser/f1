// Times for comparing public footage with a reconstructed track, independent of replay timing.
export async function onboardReference(history, pole, local, name) {
  const key = {session_key: pole.qualifying};
  const laps = await history.load('laps', key);
  const ref = laps.find((l) => l.driver_number === pole.car && l.lap_number === pole.lap);
  if (!ref?.lap_duration) throw new Error('Missing qualifying reference lap for ' + name);
  const locations = await history.load('location', {...key, driver_number: String(pole.car)});
  const timed = (entry, samples) => {
    const start = Date.parse(entry.date_start);
    return samples
      .filter(([t]) => t >= start - 1000 && t <= start + 1000 * (entry.lap_duration + 1))
      .map(([t, e, north]) => [(t - start) / 1000, ...local([e * 0.1, 0, -north * 0.1]).slice(0, 2)]);
  };
  return {onboard: timed(ref, locations), duration: ref.lap_duration, videoStart: pole.videoStart};
}
