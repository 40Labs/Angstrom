import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { modes, powers, type Command } from './contracts';
import { useClock } from './hooks/useClock';
import { useCore } from './hooks/useCore';
import { CoreStatus } from './components/Widgets';
import { Dashboard } from './views/Dashboard';
import { Ambient } from './views/Ambient';
import { Assistant } from './views/Assistant';
import './styles.css';

function App() {
  const { state, online } = useCore();
  const now = useClock();
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const mode = state?.display_mode ?? 'dashboard';
  const power = state?.display_power ?? 'unknown';
  const disabled = !online || pending;
  async function send(command: Command) {
    if (disabled) return;
    setError('');
    setPending(true);
    try {
      const res = await fetch('/api/commands', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(command), signal: AbortSignal.timeout(5000),
      });
      if (!res.ok) throw new Error(`Core rejected request (${res.status})`);
    } catch (e) { setError(e instanceof Error ? e.message : 'Connection failed'); }
    finally { setPending(false); }
  }
  const blank = power === 'off' || power === 'standby';
  return <main className={`shell mode-${mode}${blank ? ' simulated-blank' : ''}`}>
    <header className="topbar"><div className="brand"><img src="./assets/40labs-emblem.png" alt="40Labs"/><span>ANGSTROM</span><span className="room">{state?.room ?? 'development'}</span></div>
      <div className="top-label"><span className="tag">DEVELOPMENT · SIMULATED</span><span>{mode}</span></div></header>
    <div className="display-content">
      {blank ? <div className="power-preview"><p>Simulated {power} state</p><small>TV remains physically on. Use development controls to restore preview.</small></div> :
        mode === 'ambient' ? <Ambient now={now}/> :
        mode === 'assistant' ? <Assistant state={state?.assistant_state ?? 'idle'} returnMode={state?.return_mode ?? 'dashboard'} send={c=>void send(c)} disabled={disabled}/> :
        <Dashboard now={now}/>}
    </div>
    <footer className="commissioning">
      <div className="status-line"><CoreStatus state={state} online={online}/><span>Activity: {state?.assistant_state ?? 'unknown'} · simulated power: {power}</span></div>
      <div className="control-group" aria-label="Display mode">{modes.map(m=><button key={m} disabled={disabled} aria-pressed={mode===m} onClick={()=>void send({tool:'display.set_mode',arguments:{mode:m}})}>{m}</button>)}</div>
      <div className="control-group" aria-label="Simulated power">{powers.map(p=><button key={p} disabled={disabled} aria-pressed={power===p} onClick={()=>void send({tool:'display.set_power',arguments:{power:p}})}>Sim {p}</button>)}</div>
      {error && <p role="alert">{error}</p>}
    </footer>
  </main>;
}
createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>);
