// Keep credentials out of the command queue so a pending login can be cancelled.
export function createLiveControls({ui, getClient, command, patch, status, fail}) {
  let signingIn = false,
    delayMs = 0;
  // TV delay: live timing is shown liveDelayMs behind real time so it lines up with a delayed TV picture. The value is a
  // view setting written through REST; the browser only remembers this viewer's last choice (not a credential).
  const DELAY_KEY = 'f1-replay.liveDelayMs';
  let delayTimer = null;
  const savedDelay = () => {
    try {
      const v = Number(localStorage.getItem(DELAY_KEY));
      return Number.isInteger(v) && v > 0 && v <= 300000 ? v : 0;
    } catch {
      return 0;
    }
  };
  function setDelay(seconds) {
    const ms = Math.round(Math.min(300, Math.max(0, Number.isFinite(seconds) ? seconds : 0)) * 10) * 100;
    ui['live-delay'].value = String(ms / 1000);
    clearTimeout(delayTimer);
    delayTimer = setTimeout(() => {
      delayTimer = null;
      try {
        localStorage.setItem(DELAY_KEY, String(ms));
      } catch {}
      if (ms !== delayMs) patch({liveDelayMs: ms});
    }, 350);
  }
  ui['live-delay'].onchange = () => setDelay(parseFloat(ui['live-delay'].value));
  ui['live-delay'].onkeydown = (event) => {
    if (event.key === 'Enter') setDelay(parseFloat(ui['live-delay'].value));
  };
  for (const button of document.querySelectorAll('.delay-step'))
    button.onclick = () => setDelay((parseFloat(ui['live-delay'].value) || 0) + Number(button.dataset.step));
  function authStatus(auth) {
    if (!auth) return;
    ui['live-auth'].textContent = auth.signedIn
      ? `Signed in · expires ${new Date(auth.expiresAt).toLocaleString('en-GB', {timeZone: 'Europe/Zurich'})} Zurich time`
      : auth.message || 'Sign in with your F1 account below.';
    ui['f1-logout'].disabled = !auth.signedIn && !auth.signingIn && !signingIn;
    ui['f1-login'].disabled = Boolean(auth.signingIn || signingIn);
    ui['f1-login'].textContent = auth.signingIn || signingIn ? 'Signing in…' : 'Sign in to F1';
  }
  ui['f1-form'].onsubmit = async (event) => {
    event.preventDefault();
    if (!getClient() || signingIn) return;
    signingIn = true;
    const client = getClient(),
      body = {email: ui['f1-email'].value, password: ui['f1-password'].value};
    ui['f1-password'].value = '';
    ui['f1-login'].disabled = true;
    ui['f1-login'].textContent = 'Signing in…';
    ui['f1-logout'].disabled = false;
    try {
      const auth = await client.request('/f1/auth/login', {method: 'POST', body});
      if (client === getClient()) {
        authStatus(auth);
        status('Signed in to F1. Click Connect to F1 when you want live timing.');
      }
    } catch (error) {
      if (client === getClient()) fail(error);
    } finally {
      body.password = '';
      if (client === getClient()) {
        signingIn = false;
        ui['f1-login'].disabled = false;
        ui['f1-login'].textContent = 'Sign in to F1';
      }
    }
  };
  ui['f1-logout'].onclick = () =>
    command('/f1/auth/logout', {})
      .then((auth) => {
        if (auth) authStatus(auth);
      })
      .catch(() => {});
  for (const action of ['connect', 'disconnect'])
    ui['live-' + action].onclick = () =>
      command('/live/' + action, {})
        .then((s) => {
          if (s) {
            authStatus(s.auth);
            ui['live-status'].textContent = s.connection.message;
          }
        })
        .catch(() => {});

  function reset() {
    signingIn = false;
    ui['f1-password'].value = '';
    clearTimeout(delayTimer);
    delayTimer = null;
    delayMs = 0;
  }
  function render(state) {
    const live = state.source === 'live',
      settings = state.settings;
    delayMs = settings.liveDelayMs;
    if (live) {
      authStatus(state.auth);
      ui['live-status'].textContent = state.message;
      const active = ['streaming', 'waiting', 'connecting', 'reconnecting', 'stale'].includes(state.status);
      ui['live-connect'].disabled = active || !state.auth?.signedIn;
      ui['live-disconnect'].disabled = !active;
      ui['live-track-status'].textContent = [state.liveStatus?.session, state.liveStatus?.track].filter(Boolean).join(' · ');
    }
    if (!delayTimer && document.activeElement !== ui['live-delay']) ui['live-delay'].value = String(settings.liveDelayMs / 1000);
  }
  return {render, reset, authStatus, savedDelay};
}
