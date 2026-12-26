"""Add a summary-notes PDF to the Notes page, two pages side by side (landscape spread).

Usage: python tools/add_notes.py NOTES.pdf l4 L4 "Physiology & Functions of the Endocrine System" "Summary notes"
       add --single to keep one page per picture;
       add --covers l4,l5-1 when one PDF summarizes several lectures (their cards then link to it);
       add -s hematology (or --subject hematology) for another subject (default endocrine).
Needs pdftoppm/pdftotext (poppler), Pillow and PyMuPDF. Then run: python flashcards.py build
"""
import json, re, subprocess, sys, tempfile, glob
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
from print_pdf import make_print_pdf

argv = sys.argv[1:]
subject = "endocrine"
for flag in ("-s", "--subject"):
    if flag in argv:
        k = argv.index(flag); subject = argv[k + 1]; del argv[k:k + 2]
covers = []
if "--covers" in argv:
    k = argv.index("--covers"); covers = argv[k + 1].split(","); del argv[k:k + 2]
args = [a for a in argv if a != "--single"]
spread = "--single" not in argv
pdf, lid, code, title, source = args[:5]
ROOT = Path(__file__).resolve().parent.parent / "subjects" / subject
out = ROOT / "notes" / lid
out.mkdir(parents=True, exist_ok=True)
for f in out.glob("page_*.jpg"):
    f.unlink()

tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", "170", "-png", pdf, f"{tmp}/p"], check=True, stderr=subprocess.DEVNULL)
pages = sorted(glob.glob(f"{tmp}/p-*.png"))

# one crop box for every page (union of content) so all pages line up
box = None
for f in pages:
    g = ImageOps.invert(Image.open(f).convert("L")).point(lambda v: 255 if v > 20 else 0)
    b = g.getbbox()
    if b:
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
W, H = Image.open(pages[0]).size
pad = 20
box = (max(0, box[0] - pad), max(0, box[1] - pad), min(W, box[2] + pad), min(H, box[3] + pad))
texts = [" ".join(subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), pdf, "-"],
                                 capture_output=True, text=True).stdout.split()) for k in range(1, len(pages) + 1)]
make_print_pdf(pdf, out / "print.pdf", crop=tuple(v * 72 / 170 for v in box))   # real text for the print button
crop = lambda f: Image.open(f).convert("RGB").crop(box)

groups = [pages[k:k + 2] for k in range(0, len(pages), 2)] if spread else [[p] for p in pages]
gap = 24
for n, grp in enumerate(groups, 1):
    ims = [crop(f) for f in grp]
    pw, ph = ims[0].size
    if spread:
        sheet = Image.new("RGB", (pw * 2 + gap, ph), "white")
        for k, im in enumerate(ims):
            sheet.paste(im, (k * (pw + gap), 0))
        ImageDraw.Draw(sheet).line([(pw + gap // 2, 30), (pw + gap // 2, ph - 30)], fill=(210, 210, 210), width=2)
        target = 2200
    else:
        sheet, target = ims[0], 1400
    sheet = sheet.resize((target, round(target * sheet.height / sheet.width)), Image.LANCZOS)
    sheet.save(out / f"page_{n:03d}.jpg", quality=80, optimize=True)

i0 = 0
spread_texts = []
for grp in groups:
    spread_texts.append(" ".join(texts[i0:i0 + len(grp)])); i0 += len(grp)
w, h = Image.open(out / "page_001.jpg").size
idx = ROOT / "notes" / "notes.json"
man = [m for m in (json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else []) if m["id"] != lid]
man.append({"id": lid, "code": code, "title": title, "by": source, "slides": len(groups),
            "pdfPages": len(pages), "spread": spread, "w": w, "h": h, "pdf": True, "text": spread_texts, **({"covers": covers} if covers else {})})
man.sort(key=lambda m: (0, [float(x) for x in re.split(r"[.–-]", m["code"][1:])]) if re.fullmatch(r"L\d[\d.–-]*", m["code"])
         else (1, [0.0]))
idx.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
print(lid, len(pages), "pages ->", len(groups), "pictures", (w, h),
      sum(p.stat().st_size for p in out.glob("*.jpg")) // 1024, "KB")
