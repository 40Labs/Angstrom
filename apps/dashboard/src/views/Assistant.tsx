import { AssistantOrb, Panel } from '../components/Widgets';
import { transitions, type AssistantState, type Command } from '../contracts';
import { sample } from '../data/sample';

export function Assistant({ state, returnMode, send, disabled }: { state: AssistantState; returnMode: string; send: (c: Command) => void; disabled: boolean }) {
  return <div className="assistant-view">
    <AssistantOrb state={state}/>
    <section className="assistant-content">
      <Panel title="Conversation preview"><div className="item"><h3>You</h3><strong>{sample.conversation.prompt}</strong></div>
        <div className="item"><h3>Angstrom</h3><p>{sample.conversation.response}</p></div>
        <h3>Example next actions</h3><ul>{sample.conversation.actions.map(action=><li key={action}>{action}</li>)}</ul>
      </Panel>
      <p className="muted">Voice, text submission, document viewing and AI reasoning are not connected yet.</p>
      <div className="control-group" aria-label="Simulate assistant activity">{transitions[state].map(next=>
        <button key={next} disabled={disabled} onClick={()=>send({tool:'assistant.demo_transition',arguments:{state:next}})}>Simulate {next}</button>)}
        <button disabled={disabled} onClick={()=>send({tool:'assistant.finish',arguments:{}})}>Finish · return to {returnMode}</button>
      </div>
    </section>
  </div>;
}
