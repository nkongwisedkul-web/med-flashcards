"""Add a summary-notes PDF to the Notes page.

Usage: python tools/add_notes.py NOTES.pdf l4 L4 "Physiology & Functions of the Endocrine System" "Summary notes · L4 + textbook"
Needs pdftoppm/pdftotext (poppler) and Pillow. Then run: python flashcards.py build
"""
import json, subprocess, sys, tempfile, glob
from pathlib import Path
from PIL import Image, ImageOps
pdf, lid, code, title, source = sys.argv[1:6]
ROOT = Path(__file__).resolve().parent.parent; out = ROOT / "notes" / lid
out.mkdir(parents=True, exist_ok=True)
for f in out.glob("page_*.jpg"): f.unlink()
tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", "200", "-png", pdf, f"{tmp}/p"], check=True, stderr=subprocess.DEVNULL)
pages = sorted(glob.glob(f"{tmp}/p-*.png"))
# one crop box for every page (union of content), so pages stay the same size
box = None
for f in pages:
    g = ImageOps.invert(Image.open(f).convert("L")).point(lambda v: 255 if v > 20 else 0)
    b = g.getbbox()
    if b: box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
W, H = Image.open(pages[0]).size
pad = 24; box = (max(0, box[0] - pad), max(0, box[1] - pad), min(W, box[2] + pad), min(H, box[3] + pad))
texts = []
for k, f in enumerate(pages, 1):
    im = Image.open(f).convert("RGB").crop(box)
    im = im.resize((1400, round(1400 * im.height / im.width)), Image.LANCZOS)
    im.save(out / f"page_{k:03d}.jpg", quality=80, optimize=True)
    t = subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), pdf, "-"], capture_output=True, text=True).stdout
    texts.append(" ".join(t.split()))
w, h = Image.open(out / "page_001.jpg").size
idx = ROOT / "notes" / "notes.json"
man = [m for m in (json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else []) if m["id"] != lid]
man.append({"id": lid, "code": code, "title": title, "by": source, "slides": len(pages), "w": w, "h": h, "text": texts})
man.sort(key=lambda m: [float(x) for x in m["code"][1:].split(".")])
idx.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
print(lid, len(pages), "pages", (w, h), sum(p.stat().st_size for p in out.glob("*.jpg")) // 1024, "KB")
