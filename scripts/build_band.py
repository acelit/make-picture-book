#!/usr/bin/env python3
"""Build a flipbook HTML in the default layout: picture on top, one text band below.

Usage:
    python3 build_band.py spec.json [--out book.html] [--template assets/book-band-template.html]

Spec format:
    {
      "title": "之之两岁啦",
      "cover": {"image": "images/00_cover.png", "alt": "...",
                "heading": ["之之两岁啦"], "title_align": "right"},
      "back":  {"image": "images/17_back.png", "alt": "..."},
      "pages": [
        {"image": "images/01.png", "alt": "...", "lines": ["一行文字"], "focus": "50% 60%"}
      ]
    }

The cover and the back cover show the whole 1792x1024 picture, uncropped and without a text band;
the cover carries its heading as an overlay in an empty corner. Every body page shows the top
954px of its picture (object-fit: cover) with a 70px paper-coloured band below it holding one line
of text. `focus` is the CSS object-position used when the picture is cropped; the default is
"50% 50%". Image paths are resolved relative to the output HTML file.

Prints the visible picture window for every page so the crop can be checked against the artwork.
"""
import argparse
import json
import os
import sys
from html import escape

BOOK_W = 1792
BOOK_H = 1024
PIC_H = 954
BAND_H = BOOK_H - PIC_H
PIC_PCT = PIC_H / BOOK_H * 100
BAND_PCT = BAND_H / BOOK_H * 100
FONT_PX = 2.2 / 100 * BOOK_W
BAND_PAD_PX = 0.06 * BOOK_W          # .band has padding: 0 6cqw


def units(line):
    """Width of a line in full-width glyphs; ASCII counts as half."""
    return sum(0.5 if ord(c) < 0x80 else 1.0 for c in line)


def window(focus):
    """Return (y0, y1) of the visible picture window in source pixels."""
    parts = focus.replace(",", " ").split()
    fy = float(parts[1].rstrip("%")) / 100.0 if len(parts) > 1 else 0.5
    y0 = int(round((BOOK_H - PIC_H) * fy))
    return y0, y0 + PIC_H


def img_tag(p, base):
    img = p["image"]
    if not os.path.exists(os.path.join(base, img)):
        raise FileNotFoundError(img)
    style = ' style="object-position:%s"' % p["focus"] if p.get("focus") else ""
    return '<img src="%s" alt="%s"%s>' % (escape(img), escape(p.get("alt", "")), style)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out")
    ap.add_argument("--template",
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "..", "assets", "book-band-template.html"))
    a = ap.parse_args()

    spec = json.load(open(a.spec, encoding="utf-8"))
    out_path = a.out or spec.get("output") or os.path.splitext(a.spec)[0] + ".html"
    base = os.path.dirname(os.path.abspath(out_path))
    pages = spec["pages"]
    total = len(pages) + 2
    if total > 20:
        sys.exit("ERROR: %d pages exceeds the 20-page limit" % total)

    cover, back = spec["cover"], spec["back"]
    for key, part in (("cover", cover), ("back", back)):
        if not os.path.exists(os.path.join(base, part["image"])):
            sys.exit("ERROR: missing %s image %s" % (key, part["image"]))

    sections = ['    <section class="page full active">\n      %s\n'
                '      <div class="%s">%s</div>\n'
                '    </section>' % (img_tag(cover, base),
                                   "cover-title right" if cover.get("title_align") == "right" else "cover-title",
                                   "<br>".join(escape(x) for x in cover["heading"]))]

    rows, warns = [], []
    for i, p in enumerate(pages, 1):
        lines = p["lines"]
        if not lines:
            raise ValueError("page %s has no lines" % p["image"])
        sections.append('    <section class="page">\n      %s\n'
                        '      <div class="band">%s</div>\n'
                        '      <div class="pageno">%d</div>\n'
                        '    </section>' % (img_tag(p, base),
                                           "<br>".join(escape(l) for l in lines), i))
        rows.append((i, p, window(p.get("focus", "50% 50%"))))
        if len(lines) > 1:
            warns.append("p%02d has %d lines, the band shows one line" % (i, len(lines)))
        for l in lines:
            if units(l) * FONT_PX * 1.04 > BOOK_W - 2 * BAND_PAD_PX:
                warns.append("p%02d line wider than the band: %s" % (i, l))

    sections.append('    <section class="page full">\n      %s\n'
                    '    </section>' % img_tag(back, base))

    tpl = open(a.template, encoding="utf-8").read()
    for marker in ("{{TITLE}}", "{{TOTAL}}", "<!--PAGES-->", "__PIC_PCT__", "__BAND_PCT__"):
        if marker not in tpl:
            sys.exit("ERROR: template has no %s marker" % marker)
    html = tpl.replace("{{TITLE}}", escape(spec.get("title", "绘本"))).replace(
        "{{TOTAL}}", str(total)).replace("__PIC_PCT__", "%.4f" % PIC_PCT).replace(
        "__BAND_PCT__", "%.4f" % BAND_PCT).replace("<!--PAGES-->", "\n".join(sections))
    os.makedirs(base, exist_ok=True)
    open(out_path, "w", encoding="utf-8").write(html)

    print("wrote %s  (%d pages: cover + %d + back)" % (out_path, total, len(pages)))
    print("picture window: %dx%d px of the %dx%d source, band %d px" % (BOOK_W, PIC_H, BOOK_W, BOOK_H, BAND_H))
    print("page  focus        visible rows      text")
    for i, p, (y0, y1) in rows:
        print(" %02d   %-12s %4d - %4d      %s"
              % (i, p.get("focus", "50% 50%"), y0, y1, " / ".join(p["lines"])))
    for w in warns:
        print("WARN " + w)
    print("next: shoot_pages.py %s --out shots --full  then contact_sheet.py to review" % out_path)


if __name__ == "__main__":
    main()
