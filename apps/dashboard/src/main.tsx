import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

const modes = ['dashboard', 'ambient', 'assistant'] as const;
type Mode = typeof modes[number];
type Snapshot = { revision: number; room: string; display_mode: Mode; hardware: 'simulated' };

function useCore() {
  const [state, setState] = useState<Snapshot | null>(null);
  const [online, setOnline] = useState(false);
  useEffect(() => {
    let stopped = false;
    let socket: WebSocket | undefined;
    let timer: number | undefined;
    const connect = () => {
      if (stopped) return;
      const scheme = location.protocol === 'https:' ? 'wss:' : 'ws:';
      socket = new WebSocket(`${scheme}//${location.host}/ws/state`);
      socket.onmessage = event => {
        if (stopped) return;
        try {
          const incoming = JSON.parse(event.data) as Snapshot;
          if (incoming.hardware === 'simulated' && modes.includes(incoming.display_mode)) {
            setState(incoming);
            setOnline(true);
          }
        } catch { setOnline(false); }
      };
      socket.onclose = () => {
        if (stopped) return;
        setOnline(false);
        timer = window.setTimeout(connect, 1500);
      };
      socket.onerror = () => socket?.close();
    };
    connect();
    return () => {
      stopped = true;
      if (timer !== undefined) clearTimeout(timer);
      socket?.close();
    };
  }, []);
  return { state, online };
}

function App() {
  const { state, online } = useCore();
  const [clock, setClock] = useState(new Date());
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  useEffect(() => {
    const interval = window.setInterval(() => setClock(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);
  async function changeMode(mode: Mode) {
    setError('');
    setPending(true);
    try {
      const res = await fetch('/api/commands', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tool: 'display.set_mode', arguments: { mode } }),
      });
      if (!res.ok) throw new Error(`Core rejected request (${res.status})`);
    } catch (e) { setError(e instanceof Error ? e.message : 'Connection failed'); }
    finally { setPending(false); }
  }
  return <main>
    <header><span>40LABS / ANGSTROM</span><span className="tag">DEVELOPMENT · SIMULATED</span></header>
    <section className="clock">
      <time>{clock.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true })}</time>
      <p>{clock.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</p>
    </section>
    <section className="cards">
      <article><h2>Core connection</h2><strong role="status">{online ? 'Connected' : 'Offline / connecting'}</strong><p>Revision {state?.revision ?? '—'} · {state?.room ?? '—'}</p></article>
      <article><h2>Display mode</h2><strong>{state?.display_mode ?? 'Unknown'}</strong><p>{online ? 'Live state via WebSocket' : 'State may be stale'}</p></article>
      <article><h2>Execution</h2><strong>Native Core</strong><p>No AI, credentials or physical devices connected.</p></article>
    </section>
    <nav aria-label="Simulated display modes">{modes.map(mode =>
      <button key={mode} disabled={!online || pending} aria-pressed={state?.display_mode === mode} onClick={() => void changeMode(mode)}>{mode}</button>
    )}</nav>
    {error && <p role="alert">{error}</p>}
    <footer>Live development foundation · real calendar, weather and hardware not connected</footer>
  </main>;
}
createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>);
