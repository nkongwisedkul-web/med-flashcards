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
        self.root = root
        fc.SUBJECTS_DIR, fc.DIST_ROOT = root / "subjects", root / "dist"
        fc.SUBJECTS_FILE = root / "subjects.json"
        fc.use_subject({"id": "endocrine", "name": "Endocrine System"})

    def tearDown(self):
        self.tmp.cleanup()

    def test_group_of_lecture(self):
        groups = [{"name": "Summative 1", "lectures": ["l1"]}, {"name": "Summative 2", "lectures": ["l16"]}]
        self.assertEqual(fc.group_of("l1", groups), "Summative 1")
        self.assertEqual(fc.group_of("l16", groups), "Summative 2")
        self.assertEqual(fc.group_of("l99", groups), "Summative 2")  # unlisted -> newest exam
        self.assertEqual(fc.group_of("l1", []), "")

    def test_markup_is_escaped_then_formatted(self):
        self.assertEqual(fc.to_html("<b> **x**\ny"), "&lt;b&gt; <b>x</b><br>y")

    def test_add_skips_duplicates(self):
        fc.append_cards("memorize/demo", [{"front": "Q", "back": "A"}])
        fc.append_cards("memorize/demo", [{"front": "q", "back": "other"}])
        self.assertEqual(len(fc.read_deck(fc.deck_path("memorize/demo"))), 1)

    def test_build_writes_site_and_anki(self):
        fc.append_cards("clinical/demo", [{"front": "Q", "back": "A, with comma", "tags": "t"}])
        fc.build_subject()
        page = (fc.DIST / "index.html").read_text(encoding="utf-8")
        self.assertIn("A, with comma", page)
        self.assertIn('"section": "clinical"', page)
        text = (fc.DIST / "anki" / "clinical__demo.txt").read_text(encoding="utf-8")
        self.assertIn("#deck:clinical::demo", text)
        self.assertEqual(text.splitlines()[-1].split("\t"), ["Q", "A, with comma", "t clinical demo"])

    def test_build_writes_lecture_viewer(self):
        import json
        (fc.LECTURES / "l9").mkdir(parents=True)
        (fc.LECTURES / "l9" / "slide_001.jpg").write_bytes(b"jpg")
        (fc.LECTURES / "l9" / "print.pdf").write_bytes(b"pdf")
        fc.LECTURE_INDEX.write_text(json.dumps([{"id": "l9", "code": "L9", "title": "Thyroid",
            "by": "x", "slides": 1, "w": 1400, "h": 788, "pdf": True, "text": ["TSH receptor"]}]), encoding="utf-8")
        fc.append_cards("clinical/l9_demo", [{"front": "Q", "back": "A"}])
        fc.build_subject()
        self.assertTrue((fc.DIST / "lectures" / "l9" / "slide_001.jpg").is_file())
        self.assertTrue((fc.DIST / "lectures" / "l9" / "print.pdf").is_file())   # for the print button
        self.assertIn("TSH receptor", (fc.DIST / "lectures.html").read_text(encoding="utf-8"))
        self.assertIn('{"l9": {"code": "L9", "title": "Thyroid", "slides": 1}}', (fc.DIST / "index.html").read_text(encoding="utf-8"))

    def test_card_links_to_matching_slide(self):
        m = fc.SlideMatcher(["Title slide", "Outline: insulin glucagon thyroid adrenal",
                             "Thyroid gland follicles colloid thyroglobulin TSH",
                             "Adrenal cortex zona glomerulosa aldosterone"])
        self.assertEqual(m.best("Hormone of zona glomerulosa?", "**Aldosterone**"), 4)
        self.assertEqual(m.best("Colloid is made of", "Thyroglobulin"), 3)
        mm = {"l3": m}
        self.assertEqual(fc.card_slide({"front": "x", "back": "y", "image": "images/l3/slide_07.jpg"},
                                       "mcq/l3_anat", mm), ("l3", 7))
        self.assertEqual(fc.card_slide({"front": "x", "back": "y", "image": "", "slide": "2"},
                                       "mcq/l3_anat", mm), ("l3", 2))
        self.assertEqual(fc.card_slide({"front": "x", "back": "y", "image": ""}, "mcq/l9_x", mm), ("", 0))
        # mixed-lecture deck (mock exam): "l3/2" = that slide, "l3" = best-matching slide
        self.assertEqual(fc.card_slide({"front": "x", "back": "y", "image": "", "slide": "l3/2"},
                                       "mock/sum2_mock", mm), ("l3", 2))
        self.assertEqual(fc.card_slide({"front": "Hormone of zona glomerulosa?", "back": "Aldosterone",
                                        "image": "", "slide": "l3"}, "mock/sum2_mock", mm), ("l3", 4))

    def test_lab_deck_maps_to_lab_lecture(self):
        lecs = {"lab-sum2": None, "l12": None}
        self.assertEqual(fc.deck_lecture("mcq/lab_sum2_endocrine_labs", lecs), "lab-sum2")
        self.assertEqual(fc.deck_lecture("mcq/lab_sum9_x", lecs), "")
        m = fc.SlideMatcher(["a", "b"])
        self.assertEqual(fc.card_slide({"front": "x", "back": "y", "image": "lectures/lab-sum2/slide_002.jpg"},
                                       "mcq/lab_sum2_x", {"lab-sum2": m}), ("lab-sum2", 2))

    def test_words_keep_text_between_lt_and_gt(self):
        self.assertIn("inject", fc._words("<10% free; digested → must inject; >99% bound"))
        self.assertNotIn("span", fc._words('<span class="x">TSH</span>'))

    def test_mcq_is_parsed(self):
        m = fc.parse_mcq("Stem line\n\n**Q?**\nA. one\nB. two\nC. three", "**B. two**\nwhy")
        self.assertEqual(m["stem"], "Stem line\n\n**Q?**")
        self.assertEqual([k for k, _ in m["choices"]], ["A", "B", "C"])
        self.assertEqual(m["answer"], "B")
        self.assertIsNone(fc.parse_mcq("No options here", "**A. x**"))

    def test_mcq_build_payload(self):
        fc.append_cards("mcq/demo", [{"front": "S\nA. x\nB. y", "back": "**A. x**"}])
        fc.build_subject()
        page = (fc.DIST / "index.html").read_text(encoding="utf-8")
        self.assertIn('"answer": "A"', page)
        self.assertIn('"choices"', page)

    def test_deck_path_rejects_bad_names(self):
        with self.assertRaises(SystemExit):
            fc.deck_path("../evil")

    def test_home_lists_subjects_and_keeps_old_links(self):
        import json
        fc.SUBJECTS_FILE.write_text(json.dumps([{"id": "endocrine", "name": "Endocrine System"},
                                                {"id": "hematology", "name": "Hematology"}]), encoding="utf-8")
        fc.append_cards("clinical/demo", [{"front": "Q", "back": "A"}])   # endocrine only
        fc.build()
        home = (fc.DIST_ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('"name": "Hematology"', home)
        self.assertIn('"id": "endocrine", "name": "Endocrine System", "cards": 1', home)
        self.assertTrue((fc.DIST_ROOT / "endocrine" / "index.html").is_file())
        self.assertFalse((fc.DIST_ROOT / "hematology").exists())   # nothing yet -> coming soon
        self.assertIn("endocrine/lectures.html", (fc.DIST_ROOT / "lectures.html").read_text(encoding="utf-8"))

    def test_dashboard_indexes_every_card(self):
        import json
        fc.SUBJECTS_FILE.write_text(json.dumps([{"id": "endocrine", "name": "Endocrine System"},
                                                {"id": "hematology", "name": "Hematology"}]), encoding="utf-8")
        fc.append_cards("mcq/demo", [{"front": "Q </script>\nA. x\nB. y", "back": "**B. y**", "tags": "iron"}])
        fc.build()
        page = (fc.DIST_ROOT / "dashboard.html").read_text(encoding="utf-8")
        data = json.loads(page.split("const SUBJECTS = ")[1].split(";\n")[0])
        self.assertEqual([s["id"] for s in data], ["endocrine"])   # nothing to score in the empty subject
        deck = data[0]["decks"]["mcq/demo"]
        self.assertEqual((deck["s"], deck["c"][0][1:]), ("mcq", ["", -1, "B", "iron"]))
        # same card id as the flashcard page, which saves the scores
        self.assertIn(f'"id": "mcq/demo:{deck["c"][0][0]}"', (fc.DIST_ROOT / "endocrine" / "index.html").read_text(encoding="utf-8"))
        self.assertIn("window.CARDS = [", (fc.DIST_ROOT / "endocrine" / "cards.js").read_text(encoding="utf-8"))

    def test_progress_is_kept_per_subject(self):
        fc.append_cards("clinical/demo", [{"front": "Q", "back": "A"}])
        fc.build_subject()
        self.assertIn('const NS = "";', (fc.DIST / "index.html").read_text(encoding="utf-8"))
        fc.use_subject({"id": "hematology", "name": "Hematology"})
        fc.append_cards("clinical/demo", [{"front": "Q", "back": "A"}])
        fc.build_subject()
        page = (fc.DIST / "index.html").read_text(encoding="utf-8")
        self.assertIn('const NS = "hematology:";', page)
        self.assertIn("Hematology", page)
        self.assertTrue(str(fc.DIST).endswith("hematology"))

    def test_new_lecture_goes_in_number_order(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        import add_lecture
        items = [{"id": "l1", "code": "L1"}, {"id": "l2", "code": "L2"}, {"id": "lab", "code": "Lab SUM2"},
                 {"id": "l5", "code": "L5"}]
        add_lecture.place(items, {"id": "l3", "code": "L3"})
        add_lecture.place(items, {"id": "l1-2", "code": "L1.2"})
        add_lecture.place(items, {"id": "l2", "code": "L2", "title": "new"})   # same id -> replaced in place
        self.assertEqual([m["id"] for m in items], ["l1", "l1-2", "l2", "lab", "l3", "l5"])
        self.assertEqual(items[2].get("title"), "new")

    def test_upload_sets_exam_group(self):
        import json
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        import process_inbox
        (fc.SUBJECTS_DIR / "hematology").mkdir(parents=True)
        process_inbox.set_group("hematology", "l1", "Summative 1")
        process_inbox.set_group("hematology", "l2", "Summative 1")
        process_inbox.set_group("hematology", "l1", "Summative 2")   # moved
        groups = json.loads((fc.SUBJECTS_DIR / "hematology" / "summatives.json").read_text(encoding="utf-8"))
        self.assertEqual(groups, [{"name": "Summative 1", "lectures": ["l2"]}, {"name": "Summative 2", "lectures": ["l1"]}])

    def test_real_decks_are_valid(self):
        real = Path(__file__).resolve().parents[1] / "subjects"
        self.assertTrue(list(real.glob("*/decks/**/*.csv")))
        for path in real.glob("*/decks/**/*.csv"):
            with path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertTrue(rows, path.name)
            for r in rows:
                self.assertTrue(r["front"].strip() and r["back"].strip(), path.name)


if __name__ == "__main__":
    unittest.main()
