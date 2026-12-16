"""Ücretsiz testler: gerçek ElevenLabs API'si ÇAĞRILMAZ."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.voiceover import __main__ as cli
from src.voiceover.client import TTSResult
from src.voiceover.ledger import Ledger, apply_pronunciations, content_hash, count_characters

SCRIPT = Path(__file__).resolve().parents[1] / "CONTENT/scripts/ornek_test.txt"


class FakeClient:
    calls = 0

    def __init__(self, api_key):
        pass

    def text_to_speech(self, *a, **k):
        FakeClient.calls += 1
        return TTSResult(audio=b"ID3fake", chars_api=118, request_id="req-1")


class VoiceoverTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        FakeClient.calls = 0
        self.patches = [
            mock.patch.object(cli, "LEDGER_FILE", self.tmp / "usage.jsonl"),
            mock.patch.object(cli, "VOICEOVER_DIR", self.tmp / "vo"),
            mock.patch.object(cli, "PROJECT_ROOT", self.tmp),
            mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "test-key-xyz",
                                         "ELEVENLABS_VOICE_ID": "voice123",
                                         "FORMLAB_USER": "A"}),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def run_gen(self, answer="EVET", user=None):
        args = SimpleNamespace(file=str(SCRIPT), user=user)
        return cli.cmd_generate(args, input_fn=lambda _: answer, client_factory=FakeClient)

    def test_character_count_includes_spaces(self):
        self.assertEqual(count_characters("  ab c \n"), 4)

    def test_pronunciation(self):
        rules = {"FORM LABX": "Form Lab Ekis"}
        self.assertEqual(apply_pronunciations("Bu FORM LABX. form labx!", rules),
                         "Bu Form Lab Ekis. Form Lab Ekis!")

    def test_hash_changes_with_voice(self):
        a = content_hash("x", "v1", "m", {}, "tr", "mp3")
        b = content_hash("x", "v2", "m", {}, "tr", "mp3")
        self.assertNotEqual(a, b)

    def test_cancel_without_confirmation(self):
        self.assertEqual(self.run_gen(answer="hayir"), 0)
        self.assertEqual(FakeClient.calls, 0)

    def test_generate_then_dedupe(self):
        self.assertEqual(self.run_gen(), 0)
        self.assertEqual(self.run_gen(), 0)
        self.assertEqual(FakeClient.calls, 1, "aynı metin ikinci kez üretilmemeli")
        e = Ledger(self.tmp / "usage.jsonl").entries()
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["chars_api"], 118)
        self.assertEqual(e[0]["user"], "A")

    def test_budget_thresholds(self):
        led = Ledger(self.tmp / "usage.jsonl")
        led.append({"month": cli.current_month(), "status": "success",
                    "user": "B", "chars_local": 5000})
        st = led.status(8000, 70, 90)
        self.assertEqual(st.check(100)[0], "ok")      # 5100
        self.assertEqual(st.check(700)[0], "warn")    # 5700 >= 5600
        self.assertEqual(st.check(2300)[0], "stop")   # 7300 > 7200
        self.assertEqual(st.used_by_user["B"], 5000)

    def test_stop_blocks_api_call(self):
        s = cli.load_settings()
        stop_limit = int(s.monthly_budget * s.stop_pct / 100)
        Ledger(self.tmp / "usage.jsonl").append(
            {"month": cli.current_month(), "status": "success", "user": "A",
             "chars_local": stop_limit})
        self.assertEqual(self.run_gen(), 2)
        self.assertEqual(FakeClient.calls, 0)

    def test_missing_key_blocks(self):
        with mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": ""}):
            self.assertEqual(self.run_gen(), 1)
        self.assertEqual(FakeClient.calls, 0)

    def test_key_not_in_repr(self):
        s = cli.load_settings()
        self.assertNotIn("test-key-xyz", repr(s))


if __name__ == "__main__":
    unittest.main()
