"""Explicit local audio diagnostics. No background recording or network calls."""
import argparse
import json
import sys
import wave
from pathlib import Path
from .audio import PortAudioBackend, MockBackend, PCM, tone, level

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path)
    p.add_argument("--mock", action="store_true")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("devices")
    rec = sub.add_parser("record")
    rec.add_argument("path", type=Path)
    rec.add_argument("--seconds", type=float, default=5)
    play = sub.add_parser("play")
    play.add_argument("path", type=Path)
    sub.add_parser("tone")
    args = p.parse_args()
    try:
        config = json.loads(args.config.read_text()) if args.config else {}
        backend = MockBackend() if args.mock else PortAudioBackend(**config)
        if args.command == "devices":
            print(json.dumps(list(enumerate(backend.devices())), indent=2))
        elif args.command == "record":
            audio = backend.capture(args.seconds)
            with args.path.open("xb") as f:
                with wave.open(f, "wb") as w:
                    w.setparams((audio.channels, 2, audio.rate, 0, "NONE", "not compressed"))
                    w.writeframes(audio.data)
            print(json.dumps(level(audio)))
        elif args.command == "play":
            with wave.open(str(args.path), "rb") as w:
                if w.getsampwidth() != 2:
                    raise ValueError("Expected 16-bit PCM WAV")
                backend.play(PCM(w.readframes(w.getnframes()), w.getframerate(), w.getnchannels()))
        else:
            backend.play(tone())
        return 0
    except Exception as exc:
        print(f"Audio diagnostic failed: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
