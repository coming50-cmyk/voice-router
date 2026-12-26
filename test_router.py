import unittest
from unittest.mock import patch

from router import route, speak


class VoiceTests(unittest.TestCase):
    def test_explicit(self):
        line = route("[Guide] Open the folder.", context="urgent")
        self.assertEqual((line.text, line.scene), ("Open the folder.", "guide"))

    def test_context(self):
        self.assertEqual(route("Open it.", context="meeting").scene, "briefing")

    def test_word_boundaries(self):
        self.assertEqual(route("It reopened.").scene, "chat")

    def test_tie_order(self):
        self.assertEqual(route("Warning, click here.").scene, "alert")

    def test_validation(self):
        for text in ("[guide] [chat] test", "[other] text", "[alert]", "..."):
            with self.assertRaises(ValueError):
                route(text)
        with self.assertRaises(ValueError):
            route("[alert] Hello.", "chat")

    @patch("router.subprocess.run")
    def test_only_spoken_text_reaches_adapter(self, run):
        speak(route("[chat] Hello!", context="meeting"))
        self.assertEqual(run.call_args.kwargs["input"], "Hello!")
        self.assertEqual(run.call_args.args[0], ["/usr/bin/say", "-r", "175"])
