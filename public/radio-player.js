import {duration} from './format.js';

// The server owns the selected clip and transport controls. The browser owns
// one in-flight media request and the lifetime of its object URL.
export function createRadioPlayer({ui, command, fetchAudio, timeLabel}) {
  const audio = ui['radio-audio'],
    title = ui['radio-title'],
    toggle = ui['radio-toggle'];
  let current = null,
    request = null,
    url = null,
    failed = false;
  const send = (body) => command('/views/{view}/radio', body);
  ui['close-radio'].onclick = () => send({action: 'stop'});
  toggle.onclick = () => {
    if (failed && current) return select(current.clipId);
    return send({action: current?.playing ? 'pause' : 'play'});
  };
  ui['radio-seek'].onchange = () => send({action: 'seek', time: +ui['radio-seek'].value});
  audio.onended = () => send({action: 'stop'});
  audio.ontimeupdate = () => {
    ui['radio-seek'].value = audio.currentTime;
    ui['radio-position'].textContent = duration(audio.currentTime * 1000);
  };
  audio.onloadedmetadata = () => {
    ui['radio-seek'].max = Number.isFinite(audio.duration) ? audio.duration : 0;
  };
  audio.onerror = () => {
    if (current && url) unavailable();
  };

  function unavailable() {
    failed = true;
    title.textContent = 'This radio clip is unavailable.';
    toggle.textContent = 'Retry clip';
  }
  function stop() {
    request?.abort();
    request = null;
    current = null;
    failed = false;
    audio.pause();
    audio.removeAttribute('src');
    audio.load();
    if (url) URL.revokeObjectURL(url);
    url = null;
    ui['radio-player'].hidden = true;
  }
  function select(clipId) {
    if (failed && current?.clipId === clipId) stop();
    return send({action: 'play', clipId});
  }
  async function render(radio) {
    if (!radio) {
      if (current) stop();
      return;
    }
    const changed = radio.clipId !== current?.clipId;
    if (changed) stop();
    const seek = changed || radio.time !== current.time;
    current = radio;
    if (failed) return;
    ui['radio-player'].hidden = false;
    title.textContent = 'Team radio · ' + timeLabel(radio.eventTime);
    toggle.textContent = radio.playing ? 'Pause clip' : 'Play clip';
    if (changed) {
      request = new AbortController();
      const {signal} = request;
      try {
        const blob = await fetchAudio(radio.clipId, signal);
        if (signal.aborted) return;
        url = URL.createObjectURL(blob);
        audio.src = url;
      } catch {
        if (!signal.aborted) unavailable();
        return;
      }
    }
    // A pause or seek can arrive while media is still downloading.
    if (!url) return;
    if (seek) audio.currentTime = current.time;
    if (!current.playing) audio.pause();
    else if (audio.paused) {
      const active = request;
      try {
        await audio.play();
      } catch (error) {
        if (active === request && error.name !== 'AbortError') unavailable();
      }
    }
  }
  return {render, stop, select};
}
