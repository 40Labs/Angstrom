"""Authoritative, single-room development state and deterministic tools."""
import asyncio
from collections.abc import Callable
from pydantic import BaseModel
from .contracts import (
    AssistantStateArgs, DisplayModeArgs, DisplayPowerArgs, EmptyArgs, Snapshot,
)
from .devices import Display, SimulatedDisplay


class UnknownTool(ValueError):
    pass


class InvalidTransition(ValueError):
    pass


# Simulated assistant lifecycle; no microphone or model is connected.
TRANSITIONS = {
    "idle": {"listening"},
    "listening": {"thinking", "idle", "error"},
    "thinking": {"speaking", "idle", "error"},
    "speaking": {"idle", "listening", "error"},
    "error": {"idle", "listening"},
}


class Core:
    def __init__(self, room: str = "development", display: Display | None = None):
        self.display = display if display is not None else SimulatedDisplay()
        self.state = Snapshot(revision=0, room=room, display_mode="dashboard")
        self.subscribers: set[asyncio.Queue[Snapshot]] = set()
        # Explicit allowlist of simulated development commands only.
        self.tools: dict[str, tuple[type[BaseModel], Callable]] = {
            "display.set_mode": (DisplayModeArgs, self._set_mode),
            "display.set_power": (DisplayPowerArgs, self._set_power),
            "assistant.demo_transition": (AssistantStateArgs, self._assistant_transition),
            "assistant.finish": (EmptyArgs, self._finish),
        }

    def execute(self, name: str, arguments: dict[str, object]) -> Snapshot:
        if name not in self.tools:
            raise UnknownTool(name)
        schema, handler = self.tools[name]
        return handler(schema.model_validate(arguments))

    def _publish(self, **changes: object) -> Snapshot:
        if all(getattr(self.state, k) == v for k, v in changes.items()):
            return self.state
        # Validate whole state before publication.
        self.state = Snapshot.model_validate({
            **self.state.model_dump(), **changes, "revision": self.state.revision + 1,
        })
        for q in tuple(self.subscribers):
            if q.full():
                q.get_nowait()
            q.put_nowait(self.state)
        return self.state

    def _set_mode(self, args: DisplayModeArgs) -> Snapshot:
        if args.mode == self.state.display_mode:
            return self.state
        self.display.set_mode(args.mode)
        # Remember the most recent non-assistant layout.
        return self._publish(
            display_mode=args.mode,
            return_mode=self.state.return_mode if args.mode == "assistant" else args.mode,
        )

    def _set_power(self, args: DisplayPowerArgs) -> Snapshot:
        if args.power == self.state.display_power:
            return self.state
        self.display.set_power(args.power)
        return self._publish(display_power=args.power)

    def _assistant_transition(self, args: AssistantStateArgs) -> Snapshot:
        current = self.state.assistant_state
        if args.state == current:
            return self.state
        if args.state not in TRANSITIONS[current]:
            raise InvalidTransition("Invalid assistant activity transition")
        return self._publish(assistant_state=args.state)

    def _finish(self, args: EmptyArgs) -> Snapshot:
        changes: dict[str, object] = {"assistant_state": "idle"}
        if self.state.display_mode == "assistant":
            self.display.set_mode(self.state.return_mode)
            changes["display_mode"] = self.state.return_mode
        return self._publish(**changes)

    def subscribe(self) -> asyncio.Queue[Snapshot]:
        q: asyncio.Queue[Snapshot] = asyncio.Queue(maxsize=1)
        q.put_nowait(self.state)
        self.subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[Snapshot]) -> None:
        self.subscribers.discard(q)
