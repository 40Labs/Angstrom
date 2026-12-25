import unittest
from agents.node.voice_display import VoiceState, wake_command
from agents.node.voice import voice_once
from agents.node.audio import MockBackend
from services.speech.local import MockSTT, MockTTS

class DisplayTests(unittest.TestCase):
    def test_wake(self):
        self.assertEqual(wake_command("Angstrom, what time is it?"), "what time is it")
        self.assertEqual(wake_command("Ångström"), "")
        self.assertIsNone(wake_command("angstroms"))
    def test_states(self):
        state = VoiceState()
        events = []
        voice_once(MockBackend(), MockSTT(), MockTTS(), .1, notify=events.append)
        self.assertEqual(events, ["listening", "processing", "speaking", "standby"])
        state.set("speaking")
        self.assertEqual(state.snapshot(), {"state":"speaking"})
