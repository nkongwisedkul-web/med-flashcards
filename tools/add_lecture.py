"""Add a lecture's slides (PDF) to the Lectures page: one picture per slide + slide text for search.

Usage: python tools/add_lecture.py SLIDES.pdf l9 L9 "Clinical Correlation of Thyroid Diseases" "Lecturer name"
       add -s hematology (or --subject hematology) for another subject (default endocrine).
Uploading the same id again replaces that lecture. Needs pdftoppm/pdftotext (poppler) and Pillow.
Then run: python flashcards.py build
"""
import glob, json, re, subprocess, sys, tempfile
from pathlib import Path

WIDTH = 1400     # same size as the existing slides
HD_WIDTH = 2400  # bigger copy in <id>/hd/, only used by the print button (1400 is blurry on a full A4 page)


def code_key(code: str):
    """'L5.1' -> [5.0, 1.0]; None for codes that are not 'L<number>' (e.g. 'Lab SUM2')."""
    return [float(x) for x in code[1:].split(".")] if re.fullmatch(r"L\d+(\.\d+)*", code) else None


def place(items: list, entry: dict) -> list:
    """Replace the entry with the same id where it is; otherwise insert it in lecture-number order
    (before the first L-numbered entry with a bigger number), keeping hand-placed entries where they are."""
    for k, m in enumerate(items):
        if m["id"] == entry["id"]:
            items[k] = entry
            return items
    key = code_key(entry["code"])
    if key is not None:
        for k, m in enumerate(items):
            mk = code_key(m["code"])
            if mk is not None and mk > key:
                items.insert(k, entry)
                return items
    items.append(entry)
    return items


def main(argv: list) -> None:
    from PIL import Image   # only needed for converting (not for place(), used by the tests)
    subject = "endocrine"
    for flag in ("-s", "--subject"):
        if flag in argv:
            k = argv.index(flag); subject = argv[k + 1]; del argv[k:k + 2]
    pdf, lid, code, title, by = argv[:5]
    root = Path(__file__).resolve().parent.parent / "subjects" / subject
    out = root / "lectures" / lid
    out.mkdir(parents=True, exist_ok=True)
    (out / "hd").mkdir(exist_ok=True)
    for f in [*out.glob("slide_*.jpg"), *out.glob("hd/slide_*.jpg")]:
        f.unlink()

    tmp = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-scale-to-x", str(HD_WIDTH), "-scale-to-y", "-1", "-jpeg", "-jpegopt", "quality=95",
                    pdf, f"{tmp}/p"], check=True, stderr=subprocess.DEVNULL)
    pages = sorted(glob.glob(f"{tmp}/p-*.jpg"), key=lambda f: int(re.search(r"-(\d+)\.jpg$", f).group(1)))
    if not pages:
        sys.exit(f"{pdf}: no pages found")
    for n, f in enumerate(pages, 1):
        im = Image.open(f).convert("RGB")
        im.save(out / "hd" / f"slide_{n:03d}.jpg", quality=80, optimize=True)
        im.resize((WIDTH, round(WIDTH * im.height / im.width)), Image.LANCZOS).save(out / f"slide_{n:03d}.jpg", quality=80)
    texts = [" ".join(subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), pdf, "-"],
                                     capture_output=True, text=True).stdout.split()) for k in range(1, len(pages) + 1)]
    w, h = Image.open(out / "slide_001.jpg").size

    idx = root / "lectures" / "lectures.json"
    items = json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else []
    place(items, {"id": lid, "code": code, "title": title, "by": by, "slides": len(pages),
                  "w": w, "h": h, "hd": True, "text": texts})
    idx.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(subject, lid, len(pages), "slides", (w, h),
          sum(p.stat().st_size for p in out.rglob("*.jpg")) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1:])
