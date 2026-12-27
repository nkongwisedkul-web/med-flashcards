#!/usr/bin/env python3
"""Flashcard builder — standard library only (Python 3.9+).

The site has a Home page listing subjects (subjects.json), e.g. Endocrine System,
Hematology. Each subject keeps its own material in subjects/<id>/:
    decks/  lectures/  notes/  images/  summatives.json
and is built to dist/<id>/ (index.html = flashcards, lectures.html, notes.html).

Cards live in CSV files under subjects/<id>/decks/<section>/ (one file = one deck).
Sections (folders) shown as tabs in the app, e.g.
    decks/memorize/   keyword → answer cards ("if you see X, think Y")
    decks/clinical/   USMLE-style vignettes
    decks/mcq/        multiple choice: options "A. ..." on the front, back starts "**C. ...**"
Any new folder you create becomes a new section. Columns:
    front, back, tags, image
  * front / back : text. **bold** and line breaks are supported.
  * tags         : space-separated, e.g. "thyroid high-yield"
  * image        : optional path relative to the repo (e.g. images/hpa.png)
                   or an https:// URL (e.g. a Wikimedia Commons file)

Commands
    python flashcards.py build              # -> dist/index.html (Home) + dist/<subject>/…
    python flashcards.py add SECTION/DECK   # add cards interactively (-s SUBJECT, default endocrine)
    python flashcards.py add memorize/l4_endocrine --front "..." --back "..." --tags "a b"
    python flashcards.py new clinical/l5_adrenal   # create an empty deck file
    python flashcards.py list               # decks, card counts, tags (all subjects)
    python flashcards.py validate           # check for empty fields, duplicates, missing images (all subjects)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template.html"
LECTURE_TEMPLATE = ROOT / "lectures_template.html"
HOME_TEMPLATE = ROOT / "home_template.html"
DASHBOARD_TEMPLATE = ROOT / "dashboard_template.html"   # "📊 My scores": reads the scores saved in the browser
UPLOAD_TEMPLATE = ROOT / "upload_template.html"   # "➕ เพิ่มเอกสาร": sends files to inbox/ via the GitHub API
REPO = os.environ.get("GITHUB_REPOSITORY") or "nkongwisedkul-web/med-flashcards"
BRANCH = "main"
# flashcard sections offered on the upload page (folders that exist in a subject are added too)
SECTIONS = {"memorize": "🔑 Memorization", "clinical": "🩺 Clinically applied", "lab": "🔬 Lab (spot exam)", "mcq": "✅ MCQ", "calc": "🧮 คำนวณ",
            "exam": "🎓 Exam-style MCQ", "mock": "📝 Mock exam", "review": "📚 ทบทวน"}
SUBJECTS_FILE = ROOT / "subjects.json"   # the subjects shown on the Home page, in order
SUBJECTS_DIR = ROOT / "subjects"
DIST_ROOT = ROOT / "dist"
DEFAULT_SUBJECT = "endocrine"

# Paths of the subject being built; use_subject() points them at subjects/<id>/.
SRC = SUBJECTS_DIR / DEFAULT_SUBJECT   # card image paths are relative to this folder
DECKS = SRC / "decks"
DIST = DIST_ROOT / DEFAULT_SUBJECT
LECTURES = SRC / "lectures"
LECTURE_INDEX = LECTURES / "lectures.json"
NOTES = SRC / "notes"            # summary notes: notes/<id>/page_001.jpg … + notes/notes.json
NOTES_INDEX = NOTES / "notes.json"
# Exam groups ("Summative 1", "Summative 2", …): which lectures belong to which exam.
# A lecture not listed goes into the last group, so new lectures land in the newest exam.
GROUPS_FILE = SRC / "summatives.json"
SUBJECT: dict = {"id": DEFAULT_SUBJECT, "name": "Endocrine System"}
# The lectures page design is reused for the notes page; this tells it which one it is.
VIEWERS = {
    "lectures": {"kind": "lec", "dir": "lectures", "file": "slide", "unit": "Slide", "unitTh": "สไลด์",
                 "title": "📖 Lectures", "other": ["notes.html", "📝 Notes"],
                 "search": "ค้นหาคำในสไลด์ทุกบท เช่น ADH, Sheehan, POCT"},
    "notes": {"kind": "notes", "dir": "notes", "file": "page", "unit": "Page", "unitTh": "หน้า",
              "title": "📝 Summary notes", "other": ["lectures.html", "📖 Lectures"],
              "search": "ค้นหาคำในสรุปทุกบท เช่น cortisol, feedback, IGF-1"},
}
FIELDS = ["front", "back", "tags", "image"]


# ---------------------------------------------------------------- subjects
def load_subjects() -> list[dict]:
    """[{id, name, th, icon, color, desc, …}] from subjects.json."""
    if not SUBJECTS_FILE.is_file():
        return [{"id": DEFAULT_SUBJECT, "name": "Endocrine System"}]
    return json.loads(SUBJECTS_FILE.read_text(encoding="utf-8"))


def find_subject(sid: str) -> dict:
    for s in load_subjects():
        if s["id"] == sid:
            return s
    sys.exit(f"Unknown subject '{sid}'. Subjects: {', '.join(s['id'] for s in load_subjects())}")


def use_subject(subject: dict) -> None:
    """Point every path at subjects/<id>/ (source) and dist/<id>/ (output)."""
    global SRC, DECKS, DIST, LECTURES, LECTURE_INDEX, NOTES, NOTES_INDEX, GROUPS_FILE, SUBJECT
    SUBJECT = subject
    SRC = SUBJECTS_DIR / subject["id"]
    DECKS, DIST = SRC / "decks", DIST_ROOT / subject["id"]
    LECTURES, NOTES = SRC / "lectures", SRC / "notes"
    LECTURE_INDEX, NOTES_INDEX = LECTURES / "lectures.json", NOTES / "notes.json"
    GROUPS_FILE = SRC / "summatives.json"


def storage_ns(subject: dict) -> str:
    """Prefix for the browser's saved progress. Endocrine keeps the original keys (no prefix)
    so progress saved before subjects existed is kept."""
    return "" if subject["id"] == DEFAULT_SUBJECT else subject["id"] + ":"


# ---------------------------------------------------------------- loading
def deck_path(name: str) -> Path:
    """'memorize/l4_endocrine' -> decks/memorize/l4_endocrine.csv"""
    name = name[:-4] if name.endswith(".csv") else name
    name = name.replace("\\", "/").removeprefix("decks/")
    parts = name.split("/")
    if len(parts) > 2 or not all(re.fullmatch(r"[A-Za-z0-9_\-]+", p) for p in parts):
        sys.exit(f"Deck '{name}' must look like SECTION/DECK using letters, digits, _ and -")
    return DECKS.joinpath(*parts[:-1], f"{parts[-1]}.csv")


def deck_id(path: Path) -> str:
    return path.relative_to(DECKS).with_suffix("").as_posix()


def section_of(deck: str) -> str:
    return deck.split("/")[0] if "/" in deck else "general"


def read_deck(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = {"front", "back"} - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"{path.name}: missing column(s) {', '.join(sorted(missing))}")
        cards = []
        for line, row in enumerate(reader, start=2):
            card = {k: (row.get(k) or "").strip() for k in FIELDS}
            card["slide"] = (row.get("slide") or "").strip()  # optional manual slide number
            card["note"] = (row.get("note") or "").strip()  # optional summary-notes picture, e.g. "l2/7"
            # optional: "front" = show the picture with the question (e.g. "identify this histology")
            card["show"] = (row.get("show") or "").strip().lower()
            # optional: why each wrong option is wrong, one "A. reason" per line (printed answer key)
            card["why"] = (row.get("why") or "").strip()
            if not card["front"] and not card["back"]:
                continue  # skip blank rows
            card["line"] = line
            cards.append(card)
    return cards


def load_all() -> dict[str, list[dict]]:
    if not DECKS.exists():
        return {}
    files = sorted(DECKS.glob("*.csv")) + sorted(DECKS.glob("*/*.csv"))
    return {deck_id(p): read_deck(p) for p in files}


def load_groups() -> list[dict]:
    """[{name, lectures: [ids]}] from summatives.json ([] when the file is missing)."""
    if not GROUPS_FILE.is_file():
        return []
    return json.loads(GROUPS_FILE.read_text(encoding="utf-8"))


def group_of(lec: str, groups: list[dict]) -> str:
    """Exam group of a lecture id; unlisted (or no lecture) -> the last group."""
    if not groups:
        return ""
    for g in groups:
        if lec in g["lectures"]:
            return g["name"]
    return groups[-1]["name"]


# ---------------------------------------------------------------- rendering
def to_html(text: str) -> str:
    """Escape, then allow **bold**, *italic* and line breaks."""
    s = html.escape(text)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return s.replace("\n", "<br>")


OPTION = re.compile(r"^([A-H])[.)]\s+(.+)$")
ANSWER = re.compile(r"^\**\s*(?:Answer:\s*)?([A-H])[.)]")


def parse_mcq(front: str, back: str) -> dict | None:
    """Split a multiple-choice card into stem, choices and answer letter.

    Options are lines like "A. text" (or "A) text") at the end of the front;
    the back starts with the correct letter, e.g. "**C. Answer text**".
    Returns None when the card has no options.
    """
    lines = front.strip().split("\n")
    choices = []
    while lines and (m := OPTION.match(lines[-1].strip())):
        choices.insert(0, (m.group(1), m.group(2)))
        lines.pop()
    if not choices:
        return None
    m = ANSWER.match(back.strip())
    return {"stem": "\n".join(lines).strip(), "choices": choices,
            "answer": m.group(1) if m else ""}


def is_url(rel: str) -> bool:
    return rel.startswith(("https://", "http://"))


def embed_image(rel: str) -> str:
    if not rel:
        return ""
    if is_url(rel):
        return rel  # remote image (e.g. Wikimedia Commons), loaded by the browser
    p = (SRC / rel).resolve()
    if not p.is_file():
        print(f"  ! image not found: {rel}", file=sys.stderr)
        return ""
    # Copy the picture next to index.html and link to it, so a picture used
    # by several cards is downloaded once and the page itself stays small.
    rel_posix = p.relative_to(SRC.resolve()).as_posix()
    out = DIST / rel_posix
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.stat().st_mtime < p.stat().st_mtime:
        shutil.copy2(p, out)
    return rel_posix


def build() -> None:
    """Build every subject into dist/<id>/, then the Home page dist/index.html."""
    DIST_ROOT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "vendor", DIST_ROOT / "vendor", dirs_exist_ok=True)   # pdf-lib (print button)
    stats, uploads, scores = [], [], []
    for subject in load_subjects():
        use_subject(subject)
        print(f"[{subject['id']}] {subject['name']}")
        stats.append(build_subject())
        if stats[-1]["cards"]:
            scores.append(score_info())
        uploads.append(upload_info())
    build_home(stats)
    build_upload(uploads)
    build_dashboard(scores)


def build_subject() -> dict:
    """Build the current subject; returns counts for its Home page card (all 0 = coming soon)."""
    decks = load_all()
    stat = {**SUBJECT, "cards": 0, "lectures": 0, "slides": 0, "notes": 0, "pages": 0}
    if not decks and not load_index(LECTURE_INDEX) and not load_index(NOTES_INDEX):
        print("  (no material yet — shown as coming soon)")
        return stat
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "anki").mkdir(exist_ok=True)

    groups = load_groups()
    lectures = build_lectures()
    lec_all = {L["id"] for L in lectures}
    matchers = {L["id"]: SlideMatcher(L["text"]) for L in lectures}
    notes = build_viewer("notes", NOTES, NOTES_INDEX)
    note_matchers = {N["id"]: SlideMatcher(N["text"], bm25=True) for N in notes}
    payload = []
    for deck, cards in decks.items():
        for c in cards:
            mcq = parse_mcq(c["front"], c["back"])
            lec, slide = card_slide(dict(c, front=mcq["stem"]) if mcq else c, deck, matchers)
            extra = {"lec": lec, "slide": slide} if lec else {}
            nid = deck_lecture(deck, note_matchers)
            if not nid:  # mixed-lecture deck, or one set of notes for several lectures
                nid = notes_of(lec or deck_lecture(deck, lec_all), notes)
            if nid:  # summary-notes page that best matches this card
                q = dict(c, front=mcq["stem"]) if mcq else c
                extra["npage"] = note_matchers[nid].best(q["front"], q["back"]) or 1
                extra["nid"] = nid
            m = re.fullmatch(r"([\w-]+)/(\d+)", c.get("note", ""))  # manual notes page (Thai text can't be matched)
            if m and m.group(1) in note_matchers:
                extra |= {"nid": m.group(1), "npage": int(m.group(2))}
            if mcq:
                extra |= {"choices": [[k, to_html(v)] for k, v in mcq["choices"]],
                         "answer": mcq["answer"]}
                why = dict(re.findall(r"(?m)^\s*([A-H])[.)]\s*(.+?)\s*$", c.get("why", "")))
                if why:
                    extra["why"] = {k: to_html(v) for k, v in why.items()}
            payload.append({
                "id": deck + ":" + hashlib.sha1(c["front"].encode()).hexdigest()[:10],
                "deck": deck.split("/")[-1],
                "section": section_of(deck),
                "group": group_of(lec or deck_lecture(deck, lec_all), groups),
                "front": to_html(mcq["stem"] if mcq else c["front"]),
                **extra,
                "back": to_html(c["back"]),
                "tags": c["tags"].split(),
                "image": embed_image(c["image"]),
                **({"fimg": 1} if c.get("show") == "front" and c["image"] else {}),
            })
        write_anki(deck, cards)

    lec_ids = {L["id"]: {"code": L["code"], "title": L["title"], "slides": L["slides"]} for L in lectures}
    page = subject_page(TEMPLATE.read_text(encoding="utf-8")).replace(
        "/*__CARDS__*/[]", json.dumps(payload, ensure_ascii=False)).replace(
        "/*__LECTURES__*/{}", json.dumps(lec_ids, ensure_ascii=False)).replace(
        "/*__NOTES__*/{}", json.dumps({N["id"]: {k: N[k] for k in ("code", "slides", "w", "h", "spread", "pdfPages")
                                                  if k in N} for N in notes})).replace(
        "/*__GROUPS__*/[]", json.dumps([g["name"] for g in groups], ensure_ascii=False)).replace(
        "/*__SECTION_INFO__*/{}", json.dumps(SUBJECT.get("section_info", {}), ensure_ascii=False))
    (DIST / "index.html").write_text(page, encoding="utf-8")
    # the same cards for the dashboard, which loads them only when a review is opened
    (DIST / "cards.js").write_text(f"window.CARDS = {json.dumps(payload, ensure_ascii=False)};\n", encoding="utf-8")
    total = sum(len(c) for c in decks.values())
    print(f"Built {total} cards from {len(decks)} deck(s)")
    print(f"  -> {DIST / 'index.html'}  (open in any browser)")
    if lectures:
        print(f"  -> {DIST / 'lectures.html'}  ({len(lectures)} lecture(s), "
              f"{sum(L['slides'] for L in lectures)} slides)")
    if notes:
        print(f"  -> {DIST / 'notes.html'}  ({len(notes)} lecture(s), {sum(N['slides'] for N in notes)} pages)")
    print(f"  -> {DIST / 'anki'}/*.txt   (Anki: File > Import)")
    return stat | {"cards": total, "decks": len(decks), "lectures": len(lectures),
                   "slides": sum(L["slides"] for L in lectures), "notes": len(notes),
                   "pages": sum(N.get("pdfPages", N["slides"]) for N in notes)}


def subject_page(page: str) -> str:
    """Fill the subject placeholders shared by every page of a subject."""
    return (page.replace("/*__SUBJECT__*/", html.escape(SUBJECT["name"]))
                .replace('"/*__NS__*/"', json.dumps(storage_ns(SUBJECT)))
                .replace('"/*__SUBJECT_ID__*/"', json.dumps(SUBJECT["id"])))


def score_info() -> dict:
    """What the dashboard needs to score the subject just built: a small index of its cards
    ({deck: {s: section, c: [[id hash, lecture, group number, answer, first tag]]}}) without their text."""
    source = (DIST / "cards.js").read_text(encoding="utf-8")
    groups = [g["name"] for g in load_groups()]
    decks: dict[str, dict] = {}
    for c in json.loads(source[source.index("["):source.rindex("]") + 1]):
        deck, digest = c["id"].rsplit(":", 1)
        group = groups.index(c["group"]) if c["group"] in groups else -1
        decks.setdefault(deck, {"s": c["section"], "c": []})["c"].append(
            [digest, c.get("lec", ""), group, c.get("answer", ""), "" if c.get("lec") else (c["tags"] or [""])[0]])
    return {"id": SUBJECT["id"], "name": SUBJECT["name"], "icon": SUBJECT.get("icon", ""),
            "color": SUBJECT.get("color", "#7e1a9b"), "ns": storage_ns(SUBJECT), "groups": groups,
            "v": hashlib.sha1(source.encode()).hexdigest()[:10],   # so browsers don't keep an old cards.js
            "lectures": {L["id"]: [L["code"], L["title"]] for L in load_lectures()}, "decks": decks}


def build_dashboard(subjects: list[dict]) -> None:
    """dist/dashboard.html: scores by type, topic and activity for every subject."""
    if not DASHBOARD_TEMPLATE.is_file():
        return
    page = DASHBOARD_TEMPLATE.read_text(encoding="utf-8")
    for mark, data in (("/*__SCORES__*/[]", subjects), ("/*__SECTIONS__*/{}", SECTIONS)):
        page = page.replace(mark, json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    (DIST_ROOT / "dashboard.html").write_text(page, encoding="utf-8")
    print(f"Scores: {DIST_ROOT / 'dashboard.html'}")


def upload_info() -> dict:
    """What the upload page needs to know about the current subject (existing lectures, groups, decks)."""
    folders = sorted(p.name for p in DECKS.iterdir() if p.is_dir()) if DECKS.is_dir() else []
    sections = list(SECTIONS) + [f for f in folders if f not in SECTIONS]
    return {"id": SUBJECT["id"], "name": SUBJECT["name"], "icon": SUBJECT.get("icon", ""),
            "lectures": [{k: L.get(k, "") for k in ("id", "code", "title", "by")} for L in load_index(LECTURE_INDEX)],
            "notes": [N["id"] for N in load_index(NOTES_INDEX)],
            "groups": [g["name"] for g in load_groups()],
            "sections": [{"id": x, "label": SECTIONS.get(x, x)} for x in sections],
            "decks": {x: sorted(p.stem for p in (DECKS / x).glob("*.csv")) for x in folders}}


def build_upload(subjects: list[dict]) -> None:
    if not UPLOAD_TEMPLATE.is_file():
        return
    data = {"repo": REPO, "branch": BRANCH, "subjects": subjects}
    page = UPLOAD_TEMPLATE.read_text(encoding="utf-8").replace("/*__UPLOAD__*/{}", json.dumps(data, ensure_ascii=False))
    (DIST_ROOT / "upload.html").write_text(page, encoding="utf-8")
    print(f"Upload page: {DIST_ROOT / 'upload.html'}")


def build_home(stats: list[dict]) -> None:
    """dist/index.html: one card per subject; old root links forward to Endocrine."""
    if not HOME_TEMPLATE.is_file():
        return
    page = HOME_TEMPLATE.read_text(encoding="utf-8").replace(
        "/*__SUBJECTS__*/[]", json.dumps(stats, ensure_ascii=False))
    (DIST_ROOT / "index.html").write_text(page, encoding="utf-8")
    # lectures.html / notes.html used to live at the top of the site: keep old bookmarks working
    for name in ("lectures", "notes"):
        (DIST_ROOT / f"{name}.html").write_text(
            f'<!DOCTYPE html><meta charset="utf-8"><title>Redirect</title>'
            f'<script>location.replace("{DEFAULT_SUBJECT}/{name}.html" + location.hash)</script>'
            f'<a href="{DEFAULT_SUBJECT}/{name}.html">{name}</a>', encoding="utf-8")
    ready = [s["name"] for s in stats if s["cards"] or s["slides"] or s["pages"]]
    print(f"Home: {DIST_ROOT / 'index.html'}  ({len(stats)} subject(s); ready: {', '.join(ready) or '-'})")


STOP = set("""the and for with that this from are was were has have had not but its into than then
also can may will which what when who whom how why most more less all any each other such only
both same some very their there these those they them our your his her him she you about after
before during between over under above below out per via due used use using usually often seen
following true false best likely answer question patient year old man woman presents shows
correct option options next step which diagnosis is of to in an by or on at as be no it if we do up so
my me he us vs eg ie""".split())
# slides that summarize the whole lecture attract every card; never pick them
OVERVIEW = re.compile(r"\b(outline|learning objectives?|objectives|references?|contents|thank you|questions\?|exam review)\b", re.I)


def _words(text: str) -> list[str]:
    # strip real HTML tags only — "<10% … >99%" in slide text is not a tag
    text = re.sub(r"</?[a-z][a-z0-9]*(?:\s[^<>]*)?/?>", " ", text.lower())
    return [w for w in re.findall(r"[a-z][a-z0-9]+|\d+[a-z]+", text)
            if len(w) > 1 and w not in STOP]


class SlideMatcher:
    """Finds the slide whose text best matches a card (TF-IDF cosine, stdlib only)."""

    def __init__(self, texts: list[str], bm25: bool = False):
        import math
        self.math = math
        docs = [_words(t) for t in texts]
        # BM25 suits long, dense pages (summary notes); cosine suits short slides
        self.bm25 = bm25
        self.docs_tf = []
        for d in docs:
            tf: dict[str, int] = {}
            for w in d:
                tf[w] = tf.get(w, 0) + 1
            self.docs_tf.append(tf)
        self.lens = [len(d) for d in docs]
        self.avg = (sum(self.lens) / len(docs)) if docs else 1
        df: dict[str, int] = {}
        for d in docs:
            for w in set(d):
                df[w] = df.get(w, 0) + 1
        n = len(docs)
        self.idf = {w: math.log((n + 1) / (c + 0.5)) for w, c in df.items()}
        self.vecs = [self._vec(d) for d in docs]
        self.skip = {k for k, t in enumerate(texts)
                     if (k == 0 and not bm25) or len(docs[k]) < 4 or OVERVIEW.search(t[:80])}

    def _vec(self, words: list[str]) -> dict[str, float]:
        tf: dict[str, int] = {}
        for w in words:
            tf[w] = tf.get(w, 0) + 1
        v = {w: (1 + self.math.log(c)) * self.idf[w] for w, c in tf.items() if w in self.idf}
        norm = self.math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / norm for w, x in v.items()}

    def best(self, front: str, back: str) -> int:
        """1-based slide number, or 0 when nothing matches."""
        # the answer says what the card is about: weigh the back, and its first line most
        head = back.strip().split("\n")[0]
        words = _words(front) + _words(back) * 2 + _words(head) * 2
        if self.bm25:
            qw: dict[str, int] = {}
            for w in words:
                qw[w] = qw.get(w, 0) + 1
            k1, b = 1.2, 0.75
            scores = []
            for k, tf in enumerate(self.docs_tf):
                if k in self.skip:
                    scores.append(0.0); continue
                norm = k1 * (1 - b + b * self.lens[k] / self.avg)
                scores.append(sum(self.idf.get(w, 0) * c * tf[w] * (k1 + 1) / (tf[w] + norm)
                                  for w, c in qw.items() if w in tf))
            top = max(range(len(scores)), key=scores.__getitem__, default=-1)
            return top + 1 if top >= 0 and scores[top] > 0 else 0
        q = self._vec(words)
        scores = [0.0 if k in self.skip else sum(x * s.get(w, 0.0) for w, x in q.items())
                  for k, s in enumerate(self.vecs)]
        top = max(range(len(scores)), key=scores.__getitem__, default=-1)
        return top + 1 if top >= 0 and scores[top] > 0.05 else 0


SLIDE_IMAGE = re.compile(r"(?:images|lectures)/(l[\d-]+|lab-[a-z0-9-]+)/slide_0*(\d+)\.")


def deck_lecture(deck: str, lectures) -> str:
    """Lecture id for a deck name: l9_thyroid -> l9, l5_1_poct -> l5-1, lab_sum2_x -> lab-sum2 (if it exists)."""
    lab = re.match(r"lab_([a-z0-9]+)_", deck.split("/")[-1])
    if lab:
        return f"lab-{lab.group(1)}" if f"lab-{lab.group(1)}" in lectures else ""
    m = re.match(r"l(\d+)(?:_(\d+))?_", deck.split("/")[-1])
    if not m:
        return ""
    if m.group(2) and f"l{m.group(1)}-{m.group(2)}" in lectures:
        return f"l{m.group(1)}-{m.group(2)}"
    return f"l{m.group(1)}" if f"l{m.group(1)}" in lectures else ""


def card_slide(card: dict, deck: str, matchers: dict[str, SlideMatcher]) -> tuple[str, int]:
    """(lecture id, slide number) a card should link to; slide 0 = lecture start."""
    lec = deck_lecture(deck, matchers)
    if lec and card.get("slide", "").strip().isdigit():   # manual override column
        return lec, int(card["slide"])
    # mixed-lecture decks (e.g. the mock exam): slide column "l14/23", or just "l14" to find the best slide
    m = re.fullmatch(r"(l[\w-]+?)(?:/(\d+))?", card.get("slide", "").strip())
    if m and m.group(1) in matchers:
        return m.group(1), int(m.group(2)) if m.group(2) else matchers[m.group(1)].best(card["front"], card["back"])
    m = SLIDE_IMAGE.search(card.get("image", ""))
    if m and m.group(1) in matchers:
        return m.group(1), int(m.group(2))
    if not lec:
        return "", 0
    return lec, matchers[lec].best(card["front"], card["back"])


def load_index(path: Path) -> list[dict]:
    """lectures.json / notes.json: [{id, code, title, by, slides, w, h, text: [per-page text]}]."""
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_lectures() -> list[dict]:
    return load_index(LECTURE_INDEX)


def notes_of(lec: str, notes: list[dict]) -> str:
    """Id of the notes for a lecture: its own, its parent's (l21-2 -> l21) or a combined set ("covers" in notes.json)."""
    ids = {N["id"] for N in notes}
    own = next((n for n in (lec, lec.split("-")[0]) if n in ids), "")
    return own or next((N["id"] for N in notes if lec and lec in N.get("covers", [])), "")


def build_viewer(name: str, folder: Path, index: Path) -> list[dict]:
    """Copy page pictures to dist/<dir>/ and write dist/<name>.html (lectures or notes)."""
    cfg = VIEWERS[name]
    items = load_index(index)
    if not items or not LECTURE_TEMPLATE.is_file():
        return []
    groups = load_groups()
    for L in items:
        L["group"] = group_of(L["id"], groups)
    if name == "notes":   # which lectures each set of notes is for, so the chosen lecture opens the right notes
        lecs = [L["id"] for L in load_lectures()]
        for N in items:
            N["lecs"] = [x for x in lecs if notes_of(x, items) == N["id"]]
    for L in items:
        out = DIST / cfg["dir"] / L["id"]
        out.mkdir(parents=True, exist_ok=True)
        names = [f"{cfg['file']}_{n:03d}.jpg" for n in range(1, L["slides"] + 1)]
        if L.get("pdf"):   # original pages with real text, for the print button
            names.append("print.pdf")
        for rel in names:
            p = folder / L["id"] / rel
            if not p.is_file():
                print(f"  ! picture missing: {p.relative_to(ROOT)}", file=sys.stderr)
                continue
            dst = out / rel
            if not dst.exists() or dst.stat().st_mtime < p.stat().st_mtime:
                shutil.copy2(p, dst)
    page = (subject_page(LECTURE_TEMPLATE.read_text(encoding="utf-8"))
            .replace("/*__LECTURES__*/[]", json.dumps(items, ensure_ascii=False))
            .replace("/*__GROUPS__*/[]", json.dumps([g["name"] for g in groups], ensure_ascii=False))
            .replace("/*__TITLE__*/", cfg["title"].split(" ", 1)[1]))
    search = SUBJECT.get(f"search_{name}")   # per-subject example words for the search box
    other = NOTES_INDEX if name == "lectures" else LECTURE_INDEX   # hide links to pages with nothing in them yet
    cfg = cfg | {"hasOther": bool(load_index(other)), "hasCards": any(DECKS.rglob("*.csv"))}
    page = _swap_config(page, cfg | ({"search": search} if search else {}))
    (DIST / f"{name}.html").write_text(page, encoding="utf-8")
    return items


def _swap_config(page: str, cfg: dict) -> str:
    """Replace the template's default `const CFG = /*__CONFIG__*/{…};` with this page's config."""
    marker = "const CFG = /*__CONFIG__*/"
    a = page.index(marker) + len(marker)
    b = page.index("};", a) + 1
    return page[:a] + json.dumps(cfg, ensure_ascii=False) + page[b:]


def build_lectures() -> list[dict]:
    return build_viewer("lectures", LECTURES, LECTURE_INDEX)


def write_anki(deck: str, cards: list[dict]) -> None:
    """Tab-separated file that Anki imports directly (Basic note type)."""
    out = DIST / "anki" / f"{deck.replace('/', '__')}.txt"
    with out.open("w", encoding="utf-8", newline="") as f:
        f.write("#separator:tab\n#html:true\n#tags column:3\n")
        f.write(f"#deck:{deck.replace('/', '::')}\n")
        for c in cards:
            back = to_html(c["back"])
            if c["image"]:
                src = c["image"] if is_url(c["image"]) else Path(c["image"]).name
                back += f'<br><img src="{src}">'
            tags = " ".join(c["tags"].split() + deck.split("/"))
            row = [to_html(c["front"]), back, tags]
            f.write("\t".join(x.replace("\t", " ") for x in row) + "\n")


# ---------------------------------------------------------------- editing
def new_deck(name: str) -> None:
    p = deck_path(name)
    if p.exists():
        sys.exit(f"{p.name} already exists")
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(FIELDS)
    print(f"Created decks/{deck_id(p)}.csv in {SUBJECT['name']}")


def append_cards(name: str, cards: list[dict]) -> None:
    p = deck_path(name)
    if not p.exists():
        new_deck(name)
    existing = {c["front"].lower() for c in read_deck(p)}
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_ALL)
        added = 0
        for c in cards:
            if c["front"].lower() in existing:
                print(f"  skipped duplicate: {c['front'][:60]}")
                continue
            w.writerow({k: c.get(k, "") for k in FIELDS})
            existing.add(c["front"].lower())
            added += 1
    print(f"Added {added} card(s) to {deck_id(p)}")


def add(args: argparse.Namespace) -> None:
    if args.front:
        if not args.back:
            sys.exit("--back is required with --front")
        append_cards(args.deck, [{"front": args.front, "back": args.back,
                                  "tags": args.tags or "", "image": args.image or ""}])
        return
    print(f"Adding to '{args.deck}'. Leave Front empty to finish. Use \\n for a new line.")
    cards = []
    while True:
        front = input("\nFront: ").strip()
        if not front:
            break
        back = input("Back : ").strip()
        tags = input("Tags (space-separated, optional): ").strip()
        image = input("Image path (optional): ").strip()
        cards.append({"front": front.replace("\\n", "\n"), "back": back.replace("\\n", "\n"),
                      "tags": tags, "image": image})
    if cards:
        append_cards(args.deck, cards)


# ---------------------------------------------------------------- info
def list_decks() -> None:
    for subject in load_subjects():
        use_subject(subject)
        print(f"== {subject['name']} ({subject['id']})")
        list_subject_decks()


def list_subject_decks() -> None:
    for deck, cards in load_all().items():
        tags: dict[str, int] = {}
        for c in cards:
            for t in c["tags"].split():
                tags[t] = tags.get(t, 0) + 1
        tag_s = ", ".join(f"{t}({n})" for t, n in sorted(tags.items()))
        print(f"{deck}: {len(cards)} cards\n  tags: {tag_s or '-'}")


def validate() -> int:
    """Check every subject's decks; 1 when anything is wrong."""
    problems = 0
    for subject in load_subjects():
        use_subject(subject)
        problems += validate_subject()
    print("OK — no problems found" if not problems else f"{problems} problem(s) found")
    return 1 if problems else 0


def validate_subject() -> int:
    problems = 0
    for deck, cards in load_all().items():
        seen: dict[str, int] = {}
        for c in cards:
            where = f"subjects/{SUBJECT['id']}/decks/{deck}.csv line {c['line']}"
            if not c["front"] or not c["back"]:
                print(f"{where}: empty front or back"); problems += 1
            key = c["front"].lower()
            if key in seen:
                print(f"{where}: duplicate of line {seen[key]}"); problems += 1
            seen.setdefault(key, c["line"])
            if section_of(deck) in ("mcq", "exam", "mock", "review"):
                mcq = parse_mcq(c["front"], c["back"])
                if not mcq or len(mcq["choices"]) < 2:
                    print(f"{where}: MCQ needs at least 2 options (lines like 'A. ...')"); problems += 1
                elif mcq["answer"] not in {k for k, _ in mcq["choices"]}:
                    print(f"{where}: back must start with the correct letter, e.g. '**C. ...**'"); problems += 1
            if c["image"] and not is_url(c["image"]) and not (SRC / c["image"]).is_file():
                print(f"{where}: image not found ({c['image']})"); problems += 1
    return problems


# ---------------------------------------------------------------- CLI
def main() -> None:
    ap = argparse.ArgumentParser(description="Build and edit flashcard decks.")
    ap.add_argument("-s", "--subject", default=DEFAULT_SUBJECT,
                    help=f"subject id from subjects.json for add/new (default {DEFAULT_SUBJECT})")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="build dist/index.html and Anki files")
    sub.add_parser("list", help="show decks and tags")
    sub.add_parser("validate", help="check decks for problems")
    p_new = sub.add_parser("new", help="create an empty deck")
    p_new.add_argument("deck")
    p_add = sub.add_parser("add", help="add cards to a deck")
    p_add.add_argument("deck")
    p_add.add_argument("--front"); p_add.add_argument("--back")
    p_add.add_argument("--tags"); p_add.add_argument("--image")
    args = ap.parse_args()
    if args.cmd in ("new", "add"):
        use_subject(find_subject(args.subject))

    if args.cmd == "build":
        build()
    elif args.cmd == "list":
        list_decks()
    elif args.cmd == "validate":
        sys.exit(validate())
    elif args.cmd == "new":
        new_deck(args.deck)
    elif args.cmd == "add":
        add(args)


if __name__ == "__main__":
    main()
