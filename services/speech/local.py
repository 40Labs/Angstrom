"""Local command-line adapters. No shell, network calls or retained recordings."""
import subprocess
import tempfile
import wave
from pathlib import Path
from agents.node.audio import PCM, tone

def write_wav(path, audio):
    with wave.open(str(path), "wb") as w:
        w.setparams((audio.channels, 2, audio.rate, 0, "NONE", "not compressed"))
        w.writeframes(audio.data)

def read_wav(path):
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2:
            raise ValueError("Expected 16-bit PCM WAV")
        return PCM(w.readframes(w.getnframes()), w.getframerate(), w.getnchannels())

def run(args, text=None):
    subprocess.run(args, input=text, text=True, check=True,
                   timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

class WhisperCpp:
    def __init__(self, model, executable="whisper-cli", language="en"):
        self.model, self.executable, self.language = model, executable, language

    def transcribe(self, audio):
        if audio.rate != 16000 or audio.channels != 1:
            raise ValueError("Whisper input must be 16 kHz mono PCM")
        with tempfile.TemporaryDirectory(prefix="angstrom-stt-") as folder:
            source = Path(folder) / "input.wav"
            target = Path(folder) / "transcript"
            write_wav(source, audio)
            run([self.executable, "-m", self.model, "-f", str(source),
                 "-l", self.language, "-otxt", "-of", str(target)])
            return target.with_suffix(".txt").read_text(encoding="utf-8").strip()

class Piper:
    def __init__(self, model, executable="piper"):
        self.model, self.executable = model, executable

    def synthesize(self, text):
        if not text.strip() or len(text) > 2000:
            raise ValueError("Speech text must contain 1 to 2000 characters")
        with tempfile.TemporaryDirectory(prefix="angstrom-tts-") as folder:
            target = Path(folder) / "speech.wav"
            run([self.executable, "--model", self.model, "--output_file", str(target)],
                text=text + "\n")
            return read_wav(target)

class MockSTT:
    def transcribe(self, audio):
        return "What time is it?"

class MockTTS:
    def synthesize(self, text):
        return tone()
