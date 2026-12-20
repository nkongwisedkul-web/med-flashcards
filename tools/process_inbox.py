"""Turn files sent from the site's "➕ เพิ่มเอกสาร" page into site material.

The upload page commits a file plus a manifest to inbox/:
    inbox/<stamp>-<name>.pdf|csv
    inbox/<stamp>-<name>.json   {"kind": "lecture"|"notes"|"deck", "subject": "hematology", "file": "inbox/…",
                                 "id": "l1", "code": "L1", "title": "…", "by": "…", "group": "Summative 1",
                                 "single": false, "section": "mcq", "deck": "l1_hematopoiesis"}
This script (run by .github/workflows/process-uploads.yml) handles every manifest:
    lecture -> tools/add_lecture.py   notes -> tools/add_notes.py   deck -> subjects/<s>/decks/<section>/<deck>.csv
then puts the lecture in its exam group (summatives.json) and deletes the inbox files.
Problems are listed in the job summary and the run fails, but the other uploads still go through.
"""
import csv, io, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "inbox"
sys.path.insert(0, str(ROOT))
import flashcards as fc  # noqa: E402

ID = re.compile(r"[a-z0-9][a-z0-9-]{0,40}")
NAME = re.compile(r"[A-Za-z0-9_\-]{1,80}")


def need(cond, msg):
    if not cond:
        raise ValueError(msg)


def text(m, key, limit=200):
    v = str(m.get(key) or "").strip()
    need(len(v) <= limit, f"{key} is too long")
    return v


def set_group(subject: str, lid: str, group: str) -> None:
    """Put lecture `lid` in exam group `group` of the subject (creating the group at the end if new)."""
    path = fc.SUBJECTS_DIR / subject / "summatives.json"
    groups = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    for g in groups:
        if lid in g["lectures"]:
            g["lectures"].remove(lid)
    target = next((g for g in groups if g["name"] == group), None)
    if target is None:
        target = {"name": group, "lectures": []}
        groups.append(target)
    target["lectures"].append(lid)
    groups = [g for g in groups if g["lectures"] or g is target]
    path.write_text("[\n" + ",\n".join(" " + json.dumps(g, ensure_ascii=False) for g in groups) + "\n]\n",
                    encoding="utf-8")


def add_deck(subject: dict, m: dict, src: Path) -> str:
    section, deck = text(m, "section"), text(m, "deck")
    need(NAME.fullmatch(section) and NAME.fullmatch(deck), "section/deck may use letters, digits, _ and - only")
    raw = src.read_bytes()
    try:
        body = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("CSV must be saved as UTF-8 (Excel: Save As → CSV UTF-8)")
    rows = list(csv.DictReader(io.StringIO(body)))
    need(rows, "CSV has no cards")
    need({"front", "back"} <= set(rows[0].keys()), "CSV needs the columns front and back (plus tags, image …)")
    fc.use_subject(subject)
    dst = fc.DECKS / section / f"{deck}.csv"
    old = dst.read_bytes() if dst.exists() else None
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(body, encoding="utf-8")
    try:
        problems = fc.validate_subject()
    except SystemExit as e:
        problems = str(e) or 1
    if problems:
        if old is None:
            dst.unlink()
        else:
            dst.write_bytes(old)
        raise ValueError(f"the deck has problems (see the log above): {problems}")
    return f"{len(rows)} cards → decks/{section}/{deck}.csv"


def handle(manifest: Path) -> str:
    m = json.loads(manifest.read_text(encoding="utf-8"))
    kind = m.get("kind")
    need(kind in ("lecture", "notes", "deck"), f"unknown kind {kind!r}")
    sid = text(m, "subject")
    subject = next((s for s in fc.load_subjects() if s["id"] == sid), None)
    need(subject, f"unknown subject {sid!r} (add it to subjects.json first)")
    src = (ROOT / text(m, "file")).resolve()
    need(src.parent == INBOX.resolve() and src.is_file(), "uploaded file not found in inbox/")
    if kind == "deck":
        return f"{subject['name']}: " + add_deck(subject, m, src)
    lid, code, title = text(m, "id"), text(m, "code", 40), text(m, "title")
    need(ID.fullmatch(lid), "lecture id may use a–z, 0–9 and - only (e.g. l5-1)")
    need(code and title, "lecture code and title are required")
    need(src.suffix.lower() == ".pdf", "slides and notes must be a PDF")
    if kind == "lecture":
        cmd = [sys.executable, "tools/add_lecture.py", str(src), lid, code, title, text(m, "by") or "-"]
    else:
        cmd = [sys.executable, "tools/add_notes.py", str(src), lid, code, title, text(m, "by") or "Summary notes"]
        if m.get("single"):
            cmd.append("--single")
    out = subprocess.run(cmd + ["-s", sid], cwd=ROOT, capture_output=True, text=True)
    print(out.stdout, out.stderr)
    need(out.returncode == 0, f"converting the PDF failed: {out.stderr.strip()[-300:]}")
    if text(m, "group"):
        set_group(sid, lid, text(m, "group"))
    what = "slides" if kind == "lecture" else "summary notes"
    return f"{subject['name']}: {code} {title} — {what} ({out.stdout.strip().splitlines()[-1]})"


def main() -> int:
    manifests = sorted(INBOX.glob("*.json")) if INBOX.is_dir() else []
    done, failed = [], []
    for man in manifests:
        try:
            done.append(handle(man))
        except Exception as e:  # report and go on with the other uploads
            failed.append(f"{man.name}: {e}")
        # inputs are removed either way, so a broken upload is not retried forever
        try:
            ref = json.loads(man.read_text(encoding="utf-8")).get("file", "")
            f = (ROOT / ref).resolve()
            if f.parent == INBOX.resolve() and f.is_file():
                f.unlink()
        except Exception:
            pass
        man.unlink()
    if INBOX.is_dir():
        (INBOX / ".gitkeep").touch()
        for leftover in INBOX.iterdir():   # files without a manifest
            if leftover.is_file() and leftover.name != ".gitkeep":
                leftover.unlink()
    lines = ["## เพิ่มเอกสาร", ""] + [f"- ✅ {d}" for d in done] + [f"- ❌ {f}" for f in failed]
    print("\n".join(lines))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            msg = "; ".join(d.split(" (")[0] for d in done)[:200] or "nothing"
            f.write(f"message=Add via upload page: {msg}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
