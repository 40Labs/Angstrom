import { Agenda, Clock, Home, Project, Weather } from '../components/Widgets';

export function Dashboard({ now }: { now: Date }) {
  return <div className="dashboard-view"><div className="dashboard-top"><Clock now={now}/><Weather/></div>
    <div className="dashboard-grid"><Agenda/><Project/><Home/></div></div>;
}
