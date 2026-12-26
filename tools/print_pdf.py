"""Make <id>/print.pdf: the original pages with real text and fonts, used by the site's print button.

make_print_pdf() is called by add_lecture.py and add_notes.py. Needs PyMuPDF (pip install pymupdf).
"""
from pathlib import Path


def make_print_pdf(src, dst: Path, pages: list | None = None, crop: tuple | None = None) -> None:
    """pages = page numbers to keep (from 1, default all); crop = (x0, y0, x1, y1) in points from the top left.
    Pages left out are really removed from the file, and so are its metadata (author, software)."""
    import pymupdf
    doc = pymupdf.open(src, filetype="pdf")
    doc.bake()                      # comments and form fields become part of the page
    if pages:
        doc.select([p - 1 for p in pages])
    doc.set_metadata({})
    doc.del_xml_metadata()
    doc.set_toc([])
    for page in doc:
        page.remove_rotation()
        if crop:
            h, y = page.mediabox.height, page.mediabox.y0
            page.set_mediabox(pymupdf.Rect(crop[0], y + h - crop[3], crop[2], y + h - crop[1]))
        for link in page.get_links():
            page.delete_link(link)
    doc.save(dst, garbage=4, deflate=True, use_objstms=0)
