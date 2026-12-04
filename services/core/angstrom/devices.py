"""Hardware boundary. No real device access in this foundation."""
from typing import Literal, Protocol

Mode = Literal["dashboard", "ambient", "assistant"]


class Display(Protocol):
    def set_mode(self, mode: Mode) -> None: ...


class SimulatedDisplay:
    def __init__(self) -> None:
        self.mode: Mode = "dashboard"

    def set_mode(self, mode: Mode) -> None:
        self.mode = mode
