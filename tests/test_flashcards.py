import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import flashcards as fc  # noqa: E402


class FlashcardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        fc.DECKS, fc.DIST = root / "decks", root / "dist"

    def tearDown(self):
        self.tmp.cleanup()

    def test_markup_is_escaped_then_formatted(self):
        self.assertEqual(fc.to_html("<b> **x**\ny"), "&lt;b&gt; <b>x</b><br>y")

    def test_add_skips_duplicates(self):
        fc.append_cards("demo", [{"front": "Q", "back": "A"}])
        fc.append_cards("demo", [{"front": "q", "back": "other"}])
        self.assertEqual(len(fc.read_deck(fc.deck_path("demo"))), 1)

    def test_build_writes_site_and_anki(self):
        fc.append_cards("demo", [{"front": "Q", "back": "A, with comma", "tags": "t"}])
        fc.build()
        page = (fc.DIST / "index.html").read_text(encoding="utf-8")
        self.assertIn("A, with comma", page)
        lines = (fc.DIST / "anki" / "demo.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[-1].split("\t"), ["Q", "A, with comma", "t demo"])

    def test_real_decks_are_valid(self):
        real = Path(__file__).resolve().parents[1] / "decks"
        for path in real.glob("*.csv"):
            with path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertTrue(rows, path.name)
            for r in rows:
                self.assertTrue(r["front"].strip() and r["back"].strip(), path.name)


if __name__ == "__main__":
    unittest.main()
