from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Mode = Literal["dashboard", "ambient", "assistant"]
BaseMode = Literal["dashboard", "ambient"]
AssistantState = Literal["idle", "listening", "thinking", "speaking", "error"]
DisplayPower = Literal["on", "standby", "off", "unknown"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class EmptyArgs(StrictModel):
    pass


class DisplayModeArgs(StrictModel):
    mode: Mode


class DisplayPowerArgs(StrictModel):
    power: Literal["on", "standby", "off"]


class AssistantStateArgs(StrictModel):
    state: AssistantState


class Command(StrictModel):
    tool: str = Field(min_length=1, max_length=80)
    arguments: dict[str, object] = Field(default_factory=dict)


class Snapshot(StrictModel):
    revision: int
    room: str
    display_mode: Mode
    return_mode: BaseMode = "dashboard"
    assistant_state: AssistantState = "idle"
    display_power: DisplayPower = "on"
    hardware: Literal["simulated"] = "simulated"
