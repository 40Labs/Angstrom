"""Local, hardware-independent PCM audio interface."""
from dataclasses import dataclass
from typing import Protocol
import math
import struct

@dataclass(frozen=True)
class PCM:
    data: bytes
    rate: int
    channels: int

    def __post_init__(self):
        if self.rate <= 0 or self.channels <= 0 or len(self.data) % (2 * self.channels):
            raise ValueError("Invalid signed 16-bit PCM")

class AudioBackend(Protocol):
    def devices(self) -> list[dict]: ...
    def capture(self, seconds: float) -> PCM: ...
    def play(self, audio: PCM) -> None: ...

def select_device(devices, selector, direction):
    key = "max_input_channels" if direction == "input" else "max_output_channels"
    if selector is None:
        return None
    matches = [i for i, d in enumerate(devices)
               if d[key] > 0 and (i == selector if isinstance(selector, int)
                                  else selector.casefold() in d["name"].casefold())]
    if len(matches) != 1:
        raise ValueError(f"{direction} selector {selector!r}: expected one match, got {matches}")
    return matches[0]

def validate_duration(seconds):
    if not math.isfinite(seconds) or not 0 < seconds <= 30:
        raise ValueError("Duration must be greater than zero and at most 30 seconds")

class PortAudioBackend:
    def __init__(self, input_device=None, output_device=None, rate=16000, channels=1):
        import sounddevice as sd
        self.sd = sd
        self.input_device = input_device
        self.output_device = output_device
        self.rate = rate
        self.channels = channels

    def devices(self):
        return [dict(d) for d in self.sd.query_devices()]

    def capture(self, seconds):
        validate_duration(seconds)
        device = select_device(self.devices(), self.input_device, "input")
        self.sd.check_input_settings(device=device, channels=self.channels,
                                     dtype="int16", samplerate=self.rate)
        frames = max(1, round(seconds * self.rate))
        with self.sd.RawInputStream(device=device, channels=self.channels,
                                    dtype="int16", samplerate=self.rate) as stream:
            data, overflow = stream.read(frames)
            if overflow:
                raise RuntimeError("Audio capture overflow; retry recording")
        return PCM(bytes(data), self.rate, self.channels)

    def play(self, audio):
        device = select_device(self.devices(), self.output_device, "output")
        self.sd.check_output_settings(device=device, channels=audio.channels,
                                      dtype="int16", samplerate=audio.rate)
        with self.sd.RawOutputStream(device=device, channels=audio.channels,
                                     dtype="int16", samplerate=audio.rate) as stream:
            if stream.write(audio.data):
                raise RuntimeError("Audio playback underflow")

class MockBackend:
    """Deterministic synthetic audio; never accesses hardware."""
    def devices(self):
        return [{"name": "Mock", "max_input_channels": 1, "max_output_channels": 1}]

    def capture(self, seconds):
        validate_duration(seconds)
        return tone(seconds, 16000)

    def play(self, audio):
        self.last_played = audio

def tone(seconds=1, rate=16000):
    validate_duration(seconds)
    return PCM(b"".join(struct.pack("<h", int(2000 * math.sin(2 * math.pi * 440 * i / rate)))
                        for i in range(round(seconds * rate))), rate, 1)

def level(audio):
    samples = [s[0] for s in struct.iter_unpack("<h", audio.data)]
    return {"peak": max(map(abs, samples), default=0) / 32768,
            "rms": math.sqrt(sum(s*s for s in samples) / max(1, len(samples))) / 32768}
