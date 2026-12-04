"""Authoritative in-memory state and a narrow, deterministic tool registry."""
import asyncio
from collections.abc import Callable
from pydantic import BaseModel

from .contracts import DisplayModeArgs, Snapshot
from .devices import Display, SimulatedDisplay


class UnknownTool(ValueError):
    pass


class Core:
    def __init__(self, room: str = "development", display: Display | None = None):
        self.display = display if display is not None else SimulatedDisplay()
        self.state = Snapshot(revision=0, room=room, display_mode="dashboard")
        self.subscribers: set[asyncio.Queue[Snapshot]] = set()
        # Explicit allowlist. Only a simulated, nonprivileged operation is exposed.
        self.tools: dict[str, tuple[type[BaseModel], Callable]] = {
            "display.set_mode": (DisplayModeArgs, self._set_mode),
        }

    def execute(self, name: str, arguments: dict[str, object]) -> Snapshot:
        if name not in self.tools:
            raise UnknownTool(name)
        schema, handler = self.tools[name]
        return handler(schema.model_validate(arguments))

    def _set_mode(self, args: DisplayModeArgs) -> Snapshot:
        if args.mode == self.state.display_mode:
            return self.state
        self.display.set_mode(args.mode)
        self.state = self.state.model_copy(update={
            "display_mode": args.mode, "revision": self.state.revision + 1,
        })
        for q in tuple(self.subscribers):
            if q.full():
                q.get_nowait()
            q.put_nowait(self.state)
        return self.state

    def subscribe(self) -> asyncio.Queue[Snapshot]:
        q: asyncio.Queue[Snapshot] = asyncio.Queue(maxsize=1)
        q.put_nowait(self.state)
        self.subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[Snapshot]) -> None:
        self.subscribers.discard(q)
