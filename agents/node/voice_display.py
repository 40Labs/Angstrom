"""Local-only display server and experimental Whisper wake phrase loop."""
import argparse
import json
import re
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from agents.node.audio import PortAudioBackend, convert_pcm, level
from agents.node.voice import voice_once
from services.speech.local import WhisperCpp, Piper

class VoiceState:
    def __init__(self):
        self.lock = threading.Lock()
        self.set("standby")

    def set(self, state):
        with self.lock:
            self.state = state

    def snapshot(self):
        with self.lock:
            return {"state": self.state}

def wake_command(text):
    match = re.search(r"\b(?:angstrom|ångström)\b", text, re.IGNORECASE)
    return text[match.end():].strip(" ,.!?") if match else None

def listen(audio, stt, tts, state, stop):
    while not stop.is_set():
        try:
            state.set("standby")
            sample = audio.capture(2)
            if level(sample)["rms"] < .001:
                continue
            command = wake_command(stt.transcribe(convert_pcm(sample, 16000, 1)))
            if command is None:
                continue
            voice_once(audio, stt, tts, notify=state.set, initial_text=command or None)
        except Exception:
            state.set("error")
            stop.wait(3)
        finally:
            if state.snapshot()["state"] != "error":
                state.set("standby")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    audio = PortAudioBackend(**config["audio"])
    stt, tts = WhisperCpp(**config["stt"]), Piper(**config["tts"])
    state, stop = VoiceState(), threading.Event()
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/api/voice/state":
                data = json.dumps(state.snapshot()).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                super().do_GET()
    root = Path(__file__).resolve().parents[2] / "apps/display/public"
    with ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(root))) as server:
        threading.Thread(target=listen, args=(audio, stt, tts, state, stop), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()

if __name__ == "__main__":
    main()
