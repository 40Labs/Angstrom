"""Provider-independent text inference; no hardware or network dependency."""
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Request:
    text: str
    purpose: str = "routine"
    cloud_approved: bool = False

@dataclass(frozen=True)
class Result:
    text: str
    input_tokens: int | None = None
    output_tokens: int | None = None

class Provider(Protocol):
    def generate(self, text: str) -> Result: ...

class MockProvider:
    def generate(self, text: str) -> Result:
        return Result("Mock response: " + text)

class Router:
    """Cloud calls require explicit approval of the exact text payload."""
    def __init__(self, local: Provider | None = None,
                 cloud: Provider | None = None, allow_cloud: bool = False):
        self.local = local
        self.cloud = cloud
        self.allow_cloud = allow_cloud
        self.usage = []

    def generate(self, request: Request) -> Result:
        if request.purpose not in ("routine", "validation", "advanced"):
            raise ValueError("Unknown request purpose")
        if request.purpose != "routine" or self.local is None:
            if not (self.allow_cloud and request.cloud_approved and self.cloud):
                raise PermissionError("Cloud inference unavailable or not approved")
            provider, route = self.cloud, "cloud"
        else:
            provider, route = self.local, "local"
        result = provider.generate(request.text)
        self.usage.append({"route": route, "purpose": request.purpose,
                           "input_tokens": result.input_tokens,
                           "output_tokens": result.output_tokens})
        return result
