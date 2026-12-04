from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class DisplayModeArgs(StrictModel):
    mode: Literal["dashboard", "ambient", "assistant"]


class Command(StrictModel):
    tool: str = Field(min_length=1, max_length=80)
    arguments: dict[str, object] = Field(default_factory=dict)


class Snapshot(StrictModel):
    revision: int
    room: str
    display_mode: Literal["dashboard", "ambient", "assistant"]
    hardware: Literal["simulated"] = "simulated"
