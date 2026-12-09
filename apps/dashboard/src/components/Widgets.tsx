import type { ReactNode } from 'react';
import type { AssistantState, Snapshot } from '../contracts';
import { sample } from '../data/sample';

export function Clock({ now }: { now: Date }) {
  const parts = new Intl.DateTimeFormat('en-US', { hour: 'numeric', minute: '2-digit', hour12: true }).formatToParts(now);
  return <section className="clock" aria-label="Local clock">
    <div className="clock-line"><time dateTime={now.toISOString()}>{parts.filter(p => p.type === 'hour' || p.type === 'minute' || p.type === 'literal').map(p => p.value).join('').trim()}</time>
      <span>{parts.find(p => p.type === 'dayPeriod')?.value}</span></div>
    <p>{now.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</p>
  </section>;
}

export function Panel({ title, children, fixture = true }: { title: string; children: ReactNode; fixture?: boolean }) {
  return <section className="panel"><div className="panel-heading"><h2>{title}</h2>{fixture && <span className="sample">SAMPLE</span>}</div>{children}</section>;
}

export function Weather() {
  return <Panel title={sample.weather.location}><div className="weather-main"><span className="weather-icon" aria-hidden="true">☾</span><strong>{sample.weather.temperature}°F</strong></div>
    <p>{sample.weather.condition}</p><p>H {sample.weather.high}° · L {sample.weather.low}°</p></Panel>;
}

export function Agenda() {
  return <Panel title="Upcoming">{sample.calendar.map(item => <div className="item" key={item.title}><strong>{item.title}</strong><p>{item.time}</p></div>)}</Panel>;
}

export function Project() {
  return <Panel title="Project status"><div className="item"><strong>{sample.project.title} · {sample.project.phase}</strong><p>{sample.project.status}</p></div><p>Project Master integration pending</p></Panel>;
}

export function Home() {
  return <Panel title="Room overview"><div className="item"><strong>{sample.home.temperature}°F</strong><p>Lights · {sample.home.lights}</p></div><div className="item"><strong>Next alarm · {sample.home.alarm}</strong><p>No physical device connected</p></div></Panel>;
}

export function CoreStatus({ state, online }: { state: Snapshot | null; online: boolean }) {
  return <span className="core-status" role="status"><i className={online ? 'connected' : ''}/>{online ? 'Core connected' : 'Core offline / connecting'} · rev {state?.revision ?? '—'}{!online && state ? ' · stale' : ''}</span>;
}

const bars = [12, 25, 17, 42, 29, 64, 39, 58, 27, 35, 15, 22, 10];
export function AssistantOrb({ state }: { state: AssistantState }) {
  return <div className={`orb-wrap activity-${state}`}><svg viewBox="0 0 240 240" role="img" aria-label={`Simulated assistant: ${state}`}>
    <circle cx="120" cy="120" r="108" className="orbit outer"/><circle cx="120" cy="120" r="91" className="orbit"/><circle cx="120" cy="120" r="75" className="orbit inner"/>
    {state === 'listening' || state === 'speaking' ? bars.map((h,i) => <rect key={i} x={72+i*8} y={120-h/2} width="3" height={h} rx="1.5" className="orb-accent"/>) :
      state === 'thinking' ? Array.from({length:6},(_,i)=><circle key={i} cx={120+32*Math.cos(i*Math.PI/3)} cy={120+32*Math.sin(i*Math.PI/3)} r="4" className="orb-accent" opacity={.25+i*.13}/>) :
      state === 'error' ? <><path d="M120 94V126" className="orb-error"/><circle cx="120" cy="140" r="3" className="orb-accent"/></> : <circle cx="120" cy="120" r="8" className="orb-accent" opacity=".45"/>}
    </svg><p className="activity-label">{state}</p><small>Simulated activity</small></div>;
}
