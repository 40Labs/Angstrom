(() => {
  const overlay = document.getElementById("voice-overlay");
  const label = document.getElementById("voice-label");
  const detail = document.getElementById("voice-detail");
  const descriptions = {listening:"Speak your request",processing:"Interpreting your request",speaking:"Responding",error:"Voice unavailable — check node"};
  function render(state) {
    if (!Object.hasOwn(descriptions,state)) { overlay.hidden = true; return; }
    overlay.dataset.state = state;
    label.textContent = state.toUpperCase();
    detail.textContent = descriptions[state];
    overlay.hidden = false;
  }
  async function poll() {
    try {
      const response = await fetch("/api/voice/state",{cache:"no-store",signal:AbortSignal.timeout(2000)});
      if (!response.ok) throw Error("offline");
      render((await response.json()).state);
    } catch (_) { render("standby"); }
    setTimeout(poll,250);
  }
  poll();
})();
