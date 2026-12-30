import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from savememoir.demo_gen import make_save
from savememoir.parsers import parse_save
from savememoir.narrator import narrate, enhance, verify_grounded_prose, STYLES


class Writer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "save"
        self.file.write_bytes(make_save())
        self.book = parse_save(self.file)
        narrate(self.book)
        self.draft = dict(
            preface="林屿 青溪农场 Leah",
            chapters={c.id: "Wind" for c in self.book.chapters},
            epilogue="Home",
        )

    def test_editions(self):
        editions = set()
        for lang in ("zh", "en"):
            for style in STYLES:
                b = parse_save(self.file, lang)
                narrate(b, style)
                self.assertTrue(
                    b.epilogue and b.badges and all(c.prose for c in b.chapters)
                )
                editions.add(b.preface)
        self.assertEqual(len(editions), 6)

    def test_guard(self):
        for bad in [
            "第5年",
            "Year 6",
            "999 G",
            "配偶是Abigail",
            "第2年秋15日结婚",
            "第五年",
        ]:
            self.assertFalse(
                verify_grounded_prose(
                    dict(self.draft, epilogue=bad), self.book.fact_ledger
                ),
                bad,
            )
        for missing in ["林屿", "Leah", "青溪农场"]:
            self.assertFalse(
                verify_grounded_prose(
                    dict(
                        self.draft, preface=self.draft["preface"].replace(missing, "")
                    ),
                    self.book.fact_ledger,
                )
            )

    @patch("urllib.request.urlopen")
    def test_both_providers(self, send):
        for provider in ("openai", "gemini"):
            raw = json.dumps(self.draft)
            payload = (
                {"choices": [{"message": {"content": raw}}]}
                if provider == "openai"
                else {"candidates": [{"content": {"parts": [{"text": raw}]}}]}
            )
            send.return_value.__enter__.return_value.read.return_value = json.dumps(
                payload
            ).encode()
            self.book.meta.ai_enhanced = False
            enhance(self.book, provider, "fake-key")
            self.assertTrue(self.book.meta.ai_enhanced)
            self.assertEqual(self.book.epilogue, "Home")
            self.assertNotIn("fake-key", send.call_args.args[0].full_url)

    @patch("urllib.request.urlopen")
    def test_fallback(self, send):
        old = self.book.preface
        raw = json.dumps(dict(self.draft, epilogue="Year 5"))
        send.return_value.__enter__.return_value.read.return_value = json.dumps(
            {"choices": [{"message": {"content": raw}}]}
        ).encode()
        enhance(self.book, "openai", "secret")
        send.side_effect = TimeoutError("secret")
        enhance(self.book, "gemini", "secret")
        self.assertEqual(self.book.preface, old)
        self.assertEqual(len(self.book.meta.ai_warnings), 2)
        self.assertNotIn("secret", str(self.book.meta.ai_warnings))
