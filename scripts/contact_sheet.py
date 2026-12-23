#!/usr/bin/env python3
"""Tile images into one contact sheet for visual review.

Usage:
    python3 contact_sheet.py sheet.png a.png b.png c.png [--cols 3] [--width 640]
    python3 contact_sheet.py sheet.png --dir shots [--cols 3] [--width 640] [--label]

Cell size comes from the first image, so mixing aspect ratios will distort. Add --label to
print each file stem in the corner; leave it off when the sheet is used to judge composition.
"""
import argparse
import glob
import os
import sys

from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("images", nargs="*")
    ap.add_argument("--dir")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()

    files = list(a.images)
    if a.dir:
        files += sorted(glob.glob(os.path.join(a.dir, "*.png")) +
                        glob.glob(os.path.join(a.dir, "*.jpg")))
    if not files:
        sys.exit("ERROR: no images given")

    first = Image.open(files[0])
    w = a.width
    h = round(w * first.height / first.width)
    rows = (len(files) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (w * a.cols, h * rows), "white")

    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((w, h))
        x, y = (i % a.cols) * w, (i // a.cols) * h
        sheet.paste(im, (x, y))
        if a.label:
            d = ImageDraw.Draw(sheet)
            text = os.path.splitext(os.path.basename(f))[0]
            d.rectangle([x, y, x + 8 + 7 * len(text), y + 18], fill=(0, 0, 0))
            d.text((x + 4, y + 3), text, fill=(255, 255, 255))

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out)
    print("wrote %s  %dx%d  (%d images, %d cols)" % (a.out, sheet.width, sheet.height, len(files), a.cols))


if __name__ == "__main__":
    main()
