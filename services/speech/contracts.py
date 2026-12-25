"""Speech engines accept and return the existing PCM contract."""
from typing import Protocol
from agents.node.audio import PCM

class SpeechToText(Protocol):
    def transcribe(self, audio: PCM) -> str: ...

class TextToSpeech(Protocol):
    def synthesize(self, text: str) -> PCM: ...
