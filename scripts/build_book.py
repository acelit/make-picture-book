#!/usr/bin/env python3
"""Build a flipbook HTML from a book spec JSON.

Usage:
    python3 build_book.py spec.json [--out book.html]

Spec format:
    {
      "title": "杭钢公园一日游 · 之之和爸爸",
      "cover": {"image": "images/00_cover.png", "alt": "...",
                "heading": ["杭钢公园", "一日游"], "sub": "之之 和 爸爸", "date": "2026年11月27日"},
      "back":  {"image": "images/17_back.png", "alt": "...", "note": "2026年11月27日 · 杭钢公园"},
      "pages": [
        {"image": "images/01.png", "alt": "...",
         "lines": ["秋天的下午，阳光暖暖的。", "爸爸牵着之之出门啦。"], "pos": "br"},
        {"image": "images/04.png", "alt": "...",
         "lines": ["爸爸带之之坐上", "小火车。", "车厢是木头做的。"],
         "pos": {"left": 39.5, "top": 1.5}},
        {"image": "images/11.png", "alt": "...",
         "lines": ["之之把最漂亮的叶子", "送给爸爸。", "爸爸说：谢谢你！"],
         "pos": "tr", "style": "top:1.2cqw"}
      ]
    }

`pos` is one of tl / tr / bl / br, or an object with any of left/right/top/bottom in cqw.
`style` is an optional inline override applied on top of `pos`, e.g. "top:1.2cqw".
Image paths are resolved relative to the output HTML file.

Prints one line per page with the caption rectangle so it can be checked against the artwork.
"""
import argparse
import json
import os
import re
import sys
from html import escape

BOOK_W = 1792.0          # px, print width
BOOK_H_CQW = 56.25       # 16:9 page height expressed in cqw
CHAR_CQW = 2.29          # advance of one full-width glyph at font-size 2.2cqw + .04em
PAD_CQW = 4.4            # horizontal padding, 2.2cqw each side
LINE_CQW = 3.41          # one line at line-height 1.55
VPAD_CQW = 2.3           # vertical padding, 1.1cqw top + 1.2cqw bottom
CORNERS = {"tl": (3, 3), "tr": (None, 3), "bl": (3, None), "br": (None, None)}
OVERRIDE = re.compile(r"(left|right|top|bottom)\s*:\s*([\d.]+)cqw")


def units(line):
    """Width of a line in full-width glyphs; ASCII counts as half."""
    return sum(0.5 if ord(c) < 0x80 else 1.0 for c in line)


def rect(pos, lines, extra=""):
    """Return (x, y, w, h) in cqw plus the inline css that has to be emitted."""
    w = max(units(l) for l in lines) * CHAR_CQW + PAD_CQW
    h = len(lines) * LINE_CQW + VPAD_CQW
    ov = {k: float(v) for k, v in OVERRIDE.findall(extra)}

    if isinstance(pos, str):
        if pos not in CORNERS:
            raise ValueError("pos must be tl/tr/bl/br or an object, got %r" % pos)
        left, top = CORNERS[pos]
        if "left" in ov:
            x = ov["left"]
        elif "right" in ov:
            x = 100 - ov["right"] - w
        elif left is None:
            x = 100 - 3 - w
        else:
            x = left
        if "top" in ov:
            y = ov["top"]
        elif "bottom" in ov:
            y = BOOK_H_CQW - ov["bottom"] - h
        elif top is None:
            y = BOOK_H_CQW - 4 - h
        else:
            y = top
        css = "; ".join("%s:%gcqw" % (k, v) for k, v in ov.items())
        return x, y, w, h, css

    if not isinstance(pos, dict):
        raise ValueError("pos must be a string or an object, got %r" % pos)
    merged = dict(pos)
    merged.update(ov)
    css, x, y = [], None, None
    if "left" in merged:
        x = merged["left"]
        css.append("left:%gcqw" % x)
    if "right" in merged:
        x = 100 - merged["right"] - w
        css.append("right:%gcqw" % merged["right"])
    if "top" in merged:
        y = merged["top"]
        css.append("top:%gcqw" % y)
    if "bottom" in merged:
        y = BOOK_H_CQW - merged["bottom"] - h
        css.append("bottom:%gcqw" % merged["bottom"])
    if x is None or y is None:
        raise ValueError("object pos needs one horizontal and one vertical key: %r" % pos)
    return x, y, w, h, "; ".join(css)


def page_html(p, base):
    img = p["image"]
    if not os.path.exists(os.path.join(base, img)):
        raise FileNotFoundError(img)
    lines = p["lines"]
    if not lines:
        raise ValueError("page %s has no lines" % img)
    pos = p.get("pos", "br")
    x, y, w, h, css = rect(pos, lines, p.get("style", ""))
    cls = "caption" + ("" if isinstance(pos, dict) else " " + pos)
    style = ' style="%s"' % css if css else ""
    return ('    <section class="page">\n'
            '      <img src="%s" alt="%s">\n'
            '      <div class="%s"%s>%s</div>\n'
            '      <div class="pageno">%d</div>\n'
            '    </section>' % (escape(img), escape(p.get("alt", "")), cls, style,
                               "<br>".join(escape(l) for l in lines), p["pageno"])), (x, y, w, h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out")
    ap.add_argument("--template",
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "..", "assets", "book-template.html"))
    a = ap.parse_args()

    spec = json.load(open(a.spec, encoding="utf-8"))
    out_path = a.out or spec.get("output") or os.path.splitext(a.spec)[0] + ".html"
    base = os.path.dirname(os.path.abspath(out_path))
    pages = spec["pages"]
    total = len(pages) + 2
    if total > 20:
        sys.exit("ERROR: %d pages exceeds the 20-page limit" % total)

    for key in ("cover", "back"):
        img = spec[key]["image"]
        if not os.path.exists(os.path.join(base, img)):
            sys.exit("ERROR: missing %s image %s" % (key, img))

    cover = spec["cover"]
    sections = ['    <section class="page active">\n'
                '      <img src="%s" alt="%s">\n'
                '      <div class="cover-title">\n'
                '        <div class="t1">%s</div>\n'
                '        <div class="t2">%s</div>\n'
                '        <div class="t3">%s</div>\n'
                '      </div>\n'
                '    </section>' % (escape(cover["image"]), escape(cover.get("alt", "")),
                                    "<br>".join(escape(x) for x in cover["heading"]),
                                    escape(cover.get("sub", "")), escape(cover.get("date", "")))]

    rows, warns = [], []
    for i, p in enumerate(pages, 1):
        p["pageno"] = i
        html, box = page_html(p, base)
        sections.append(html)
        rows.append((i, p, box))
        for l in p["lines"]:
            if units(l) > 14:
                warns.append("p%02d line longer than 14 chars: %s" % (i, l))

    back = spec["back"]
    sections.append('    <section class="page">\n'
                    '      <img src="%s" alt="%s">\n'
                    '      <div class="back-title">\n'
                    '        <div class="fin">完</div>\n'
                    '        <div class="t3">%s</div>\n'
                    '      </div>\n'
                    '    </section>' % (escape(back["image"]), escape(back.get("alt", "")),
                                        escape(back.get("note", ""))))

    tpl = open(a.template, encoding="utf-8").read()
    if "<!--PAGES-->" not in tpl:
        sys.exit("ERROR: template has no <!--PAGES--> marker")
    html = tpl.replace("{{TITLE}}", escape(spec.get("title", "绘本"))).replace(
        "{{TOTAL}}", str(total)).replace("<!--PAGES-->", "\n".join(sections))
    os.makedirs(base, exist_ok=True)
    open(out_path, "w", encoding="utf-8").write(html)

    px = BOOK_W / 100.0
    print("wrote %s  (%d pages: cover + %d + back)" % (out_path, total, len(pages)))
    print("page pos  rect cqw (x,y,w,h)      px @1792                 text")
    for i, p, (x, y, w, h) in rows:
        pos = p.get("pos", "br")
        label = pos if isinstance(pos, str) else "xy"
        if p.get("style"):
            label += "+"
        print(" %02d  %-5s (%5.1f,%5.1f,%5.1f,%5.1f)  %4.0fx%-4.0f at %4.0f,%-4.0f  %s"
              % (i, label, x, y, w, h, w * px, h * px, x * px, y * px, " / ".join(p["lines"])))
    for w_ in warns:
        print("WARN " + w_)
    print("next: shoot_pages.py %s --out shots  then contact_sheet.py to review" % out_path)


if __name__ == "__main__":
    main()
