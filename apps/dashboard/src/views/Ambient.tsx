import { Clock } from '../components/Widgets';
import { sample } from '../data/sample';

export function Ambient({ now }: { now: Date }) {
  return <div className="ambient-view"><div className="ambient-clock"><Clock now={now}/></div>
    <p className="ambient-weather"><span aria-hidden="true">☾</span> {sample.weather.temperature}°F <span className="sample">SAMPLE</span></p>
    <p className="ambient-alarm">Next alarm · {sample.home.alarm} <span className="sample">SAMPLE</span></p>
    <small>Visual dimming only · TV backlight unchanged</small>
  </div>;
}
