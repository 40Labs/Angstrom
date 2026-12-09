export const modes = ['dashboard', 'ambient', 'assistant'] as const;
export const assistantStates = ['idle', 'listening', 'thinking', 'speaking', 'error'] as const;
export const powers = ['on', 'standby', 'off'] as const;
export type Mode = typeof modes[number];
export type AssistantState = typeof assistantStates[number];
export type Power = typeof powers[number];
export type Snapshot = {
  revision: number; room: string; display_mode: Mode;
  return_mode: 'dashboard' | 'ambient'; assistant_state: AssistantState;
  display_power: Power | 'unknown'; hardware: 'simulated';
};
export type Command =
  | { tool: 'display.set_mode'; arguments: { mode: Mode } }
  | { tool: 'display.set_power'; arguments: { power: Power } }
  | { tool: 'assistant.demo_transition'; arguments: { state: AssistantState } }
  | { tool: 'assistant.finish'; arguments: Record<string, never> };

export function isSnapshot(value: unknown): value is Snapshot {
  if (!value || typeof value !== 'object') return false;
  const s = value as Snapshot;
  return s.hardware === 'simulated' && typeof s.room === 'string'
    && Number.isInteger(s.revision) && s.revision >= 0
    && modes.includes(s.display_mode)
    && (s.return_mode === 'dashboard' || s.return_mode === 'ambient')
    && assistantStates.includes(s.assistant_state)
    && (powers.includes(s.display_power as Power) || s.display_power === 'unknown');
}

export const transitions: Record<AssistantState, readonly AssistantState[]> = {
  idle: ['listening'], listening: ['thinking', 'idle', 'error'],
  thinking: ['speaking', 'idle', 'error'], speaking: ['idle', 'listening', 'error'],
  error: ['idle', 'listening'],
};
