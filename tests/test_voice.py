import unittest
from agents.node.audio import MockBackend, PCM
from agents.node.voice import voice_once, respond
from services.speech.local import MockSTT, MockTTS, write_wav, read_wav
from pathlib import Path
import tempfile

class VoiceTests(unittest.TestCase):
    def test_loop(self):
        audio = MockBackend()
        heard, response = voice_once(audio, MockSTT(), MockTTS(), .1)
        self.assertEqual(heard, "What time is it?")
        self.assertTrue(response.startswith("It is "))
        self.assertTrue(audio.last_played.data)

    def test_silence(self):
        class Silent(MockBackend):
            def capture(self, seconds):
                return PCM(bytes(3200), 16000, 1)
        audio = Silent()
        self.assertEqual(voice_once(audio, MockSTT(), MockTTS()), ("", ""))
        self.assertFalse(hasattr(audio, "last_played"))

    def test_wav_roundtrip(self):
        audio = MockBackend().capture(.1)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "audio.wav"
            write_wav(path, audio)
            self.assertEqual(read_wav(path), audio)

    def test_unknown_command(self):
        self.assertEqual(respond("test"), "I heard: test")
