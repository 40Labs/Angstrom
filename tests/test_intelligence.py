import unittest
from services.intelligence.router import Router, Request, MockProvider, Result

class IntelligenceTests(unittest.TestCase):
    def test_local_default(self):
        router = Router(MockProvider(), MockProvider(), True)
        router.generate(Request("hello"))
        self.assertEqual(router.usage[0]["route"], "local")
        self.assertIsNone(router.usage[0]["input_tokens"])

    def test_cloud_requires_approval(self):
        router = Router(cloud=MockProvider(), allow_cloud=True)
        with self.assertRaises(PermissionError):
            router.generate(Request("private"))
        self.assertEqual(router.usage, [])

    def test_validation(self):
        router = Router(MockProvider(), MockProvider(), True)
        router.generate(Request("review this", "validation", True))
        self.assertEqual(router.usage[0]["route"], "cloud")

    def test_cloud_disabled(self):
        with self.assertRaises(PermissionError):
            Router(cloud=MockProvider()).generate(Request("hello", cloud_approved=True))

    def test_no_silent_fallback(self):
        class Broken:
            def generate(self, text):
                raise RuntimeError("offline")
        router = Router(Broken(), MockProvider(), True)
        with self.assertRaises(RuntimeError):
            router.generate(Request("hello", cloud_approved=True))
        self.assertEqual(router.usage, [])
