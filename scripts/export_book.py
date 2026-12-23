#!/usr/bin/env python3
"""Export a flipbook HTML to PDF and per-page PNGs.

Usage:
    python3 export_book.py book.html --pdf book.pdf --png-dir PNG [--dpi 96]

Writes the PDF with headless Chrome, checks the page count and page box, then renders every
page with pdftoppm and renames them to 00_封面.png / 01.png ... / NN_封底.png. The numbers are
body page numbers: 00 is the cover, 01 is the first story page, NN is the back cover. This is
one less than shoot_pages.py's --pages numbering, which counts the cover as page 1.
Set CHROME=/path/to/chrome if Chrome is not in a standard location.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

from shoot_pages import find_chrome


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--png-dir")
    ap.add_argument("--dpi", type=int, default=96)
    a = ap.parse_args()

    html = os.path.abspath(a.html)
    if not os.path.exists(html):
        sys.exit("ERROR: no such file %s" % a.html)
    total = open(html, encoding="utf-8").read().count('<section class="page')
    if total < 3:
        sys.exit("ERROR: expected cover + body + back, found %d pages" % total)

    chrome = find_chrome()
    os.makedirs(os.path.dirname(os.path.abspath(a.pdf)), exist_ok=True)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + os.path.abspath(a.pdf), "file://" + html],
                   capture_output=True, text=True)
    if not os.path.exists(a.pdf):
        sys.exit("ERROR: Chrome did not write %s" % a.pdf)

    data = open(a.pdf, "rb").read()
    pages = len(re.findall(rb"/Type\s*/Page[^s]", data))
    boxes = set(re.findall(rb"/MediaBox\s*\[([^\]]+)\]", data))
    print("pdf %s  %.1f MB  pages=%d (html has %d)" % (a.pdf, len(data) / 1e6, pages, total))
    print("mediabox: %s" % ", ".join(sorted(b.decode() for b in boxes)))
    if pages != total:
        sys.exit("ERROR: pdf has %d pages but html has %d" % (pages, total))

    if not a.png_dir:
        return
    if not shutil.which("pdftoppm"):
        sys.exit("ERROR: pdftoppm not found; install poppler or skip --png-dir")

    os.makedirs(a.png_dir, exist_ok=True)
    for f in os.listdir(a.png_dir):
        if re.match(r"^p-\d+\.png$", f):
            os.remove(os.path.join(a.png_dir, f))
    subprocess.run(["pdftoppm", "-png", "-r", str(a.dpi), a.pdf, os.path.join(a.png_dir, "p")],
                   check=True, capture_output=True)

    names = ["00_封面.png"] + ["%02d.png" % i for i in range(1, total - 1)] + ["%02d_封底.png" % (total - 1)]
    for i, name in enumerate(names, 1):
        src = os.path.join(a.png_dir, "p-%02d.png" % i)
        if not os.path.exists(src):
            sys.exit("ERROR: pdftoppm did not produce %s" % src)
        os.replace(src, os.path.join(a.png_dir, name))

    size = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight",
                           os.path.join(a.png_dir, names[0])],
                          capture_output=True, text=True).stdout
    dims = " ".join(re.findall(r"pixel(?:Width|Height): \d+", size)).replace("pixelWidth: ", "w=").replace("pixelHeight: ", "h=")
    print("png %s  %d files  %s" % (a.png_dir, len(names), dims))


if __name__ == "__main__":
    main()
