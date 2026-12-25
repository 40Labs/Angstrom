"""Manually triggered half-duplex local voice interaction."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from agents.node.audio import PortAudioBackend, MockBackend, level, convert_pcm
from services.speech.local import WhisperCpp, Piper, MockSTT, MockTTS

def respond(text):
    normalized = re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()
    if normalized in ("what time is it", "tell me the time", "time"):
        return "It is " + datetime.now().strftime("%I:%M %p").lstrip("0") + "."
    if normalized in ("hello", "hi", "hello angstrom"):
        return "Hello. Angstrom is ready."
    return "I heard: " + text[:500]

def voice_once(audio, stt, tts, seconds=5, handler=respond,
               notify=lambda state: None, initial_text=None):
    try:
        notify("listening")
        if initial_text is None:
            recording = audio.capture(seconds)
            if level(recording)["rms"] < 0.001:
                return "", ""
            notify("processing")
            transcript = stt.transcribe(convert_pcm(recording, 16000, 1)).strip()
        else:
            notify("processing")
            transcript = initial_text.strip()
        if not transcript:
            return "", ""
        response = handler(transcript)
        speech = tts.synthesize(response)
        notify("speaking")
        audio.play(speech)
        return transcript, response
    finally:
        notify("standby")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--mock", action="store_true")
    parser.add_argument("--seconds", type=float, default=5)
    args = parser.parse_args()
    if args.mock:
        audio, stt, tts = MockBackend(), MockSTT(), MockTTS()
    else:
        if not args.config:
            parser.error("--config is required for real hardware")
        config = json.loads(args.config.read_text())
        audio = PortAudioBackend(**config["audio"])
        stt = WhisperCpp(**config["stt"])
        tts = Piper(**config["tts"])
    print("Listening...")
    transcript, response = voice_once(audio, stt, tts, args.seconds)
    print("Heard:", transcript or "(no speech)")
    print("Response:", response)

if __name__ == "__main__":
    main()
