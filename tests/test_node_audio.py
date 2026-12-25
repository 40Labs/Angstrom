import unittest
from agents.node.audio import MockBackend, PCM, select_device, level

class AudioTests(unittest.TestCase):
    def test_mock(self):
        backend = MockBackend()
        audio = backend.capture(0.1)
        self.assertEqual(len(audio.data), 3200)
        self.assertGreater(level(audio)["rms"], 0)
        backend.play(audio)
        self.assertEqual(backend.last_played, audio)

    def test_selection(self):
        devices = [{"name": "USB mic", "max_input_channels": 1, "max_output_channels": 0},
                   {"name": "USB speaker", "max_input_channels": 0, "max_output_channels": 2}]
        self.assertEqual(select_device(devices, "USB", "input"), 0)
        self.assertEqual(select_device(devices, "USB", "output"), 1)
        with self.assertRaises(ValueError):
            select_device(devices, "missing", "input")
        with self.assertRaises(ValueError):
            select_device(devices + devices, "USB", "input")

    def test_invalid(self):
        for seconds in (0, -1, 31, float("nan")):
            with self.assertRaises(ValueError):
                MockBackend().capture(seconds)
        with self.assertRaises(ValueError):
            PCM(b"x", 16000, 1)
