"""Hardware boundary: only a simulator is provided."""
from typing import Protocol
from .contracts import DisplayPower, Mode


class Display(Protocol):
    def set_mode(self, mode: Mode) -> None: ...
    def set_power(self, power: DisplayPower) -> None: ...


class SimulatedDisplay:
    def __init__(self) -> None:
        self.mode: Mode = "dashboard"
        self.power: DisplayPower = "on"

    def set_mode(self, mode: Mode) -> None:
        self.mode = mode

    def set_power(self, power: DisplayPower) -> None:
        self.power = power
