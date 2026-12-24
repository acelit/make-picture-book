#!/usr/bin/env python3
"""Screenshot every page of a flipbook HTML with headless Chrome.

Usage:
    python3 shoot_pages.py book.html --out shots [--pages 1-18] [--full]

Each page is reached through the book's #p=N deep link, so the shots match what a reader sees.
`--pages` counts every section, cover included: 1 is the cover, body page k is k+1, and the last
number is the back cover. export_book.py names its PNGs by body page instead, so shot p04.png
corresponds to exported 03.png.
With --full the navigation bar and hint are removed and the book fills the whole window, so the
shots match the exported PDF/PNG pages pixel for pixel. Use --full when judging caption placement
and cropping, since that is what the reader finally gets. Keep the default 1792x1024 window with
--full: the exported page is 1792x1024, which is 7:4 and not 16:9, so any other window size
stretches the book instead of matching the export.
Set CHROME=/path/to/chrome if Chrome is not in a standard location.
"""
import argparse
import os
import shutil
import subprocess
import sys

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]

FULL_CSS = """<style>
  #stage { padding-bottom: 0 !important; }
  .book { width: 100vw !important; height: 100vh !important; aspect-ratio: auto !important; box-shadow: none !important; }
  .nav, .hint { display: none !important; }
</style>
</head>"""


def find_chrome():
    env = os.environ.get("CHROME")
    if env and os.path.exists(env):
        return env
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("ERROR: no Chrome/Chromium found; set CHROME=/path/to/chrome")


def parse_pages(spec, total):
    if not spec:
        return list(range(1, total + 1))
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    bad = [n for n in out if n < 1 or n > total]
    if bad:
        sys.exit("ERROR: page %s out of range 1-%d" % (bad, total))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pages")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--width", type=int, default=1792)
    ap.add_argument("--height", type=int, default=1024)
    ap.add_argument("--budget", type=int, default=6000,
                    help="virtual time budget in ms, lets images decode before the shot")
    a = ap.parse_args()

    html = os.path.abspath(a.html)
    if not os.path.exists(html):
        sys.exit("ERROR: no such file %s" % a.html)
    source = open(html, encoding="utf-8").read()
    total = source.count('<section class="page')
    if total == 0:
        sys.exit("ERROR: no <section class=\"page\"> found in %s" % a.html)

    temp = None
    if a.full:
        if "</head>" not in source:
            sys.exit("ERROR: no </head> in %s, cannot use --full" % a.html)
        temp = os.path.join(os.path.dirname(html), ".shoot_full_%d.html" % os.getpid())
        open(temp, "w", encoding="utf-8").write(source.replace("</head>", FULL_CSS, 1))
        html = temp

    chrome = find_chrome()
    os.makedirs(a.out, exist_ok=True)
    wanted = parse_pages(a.pages, total)
    failed = []
    try:
        for n in wanted:
            shot = os.path.join(a.out, "p%02d.png" % n)
            r = subprocess.run(
                [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                 "--window-size=%d,%d" % (a.width, a.height),
                 "--virtual-time-budget=%d" % a.budget,
                 "--screenshot=" + shot, "file://%s#p=%d" % (html, n)],
                capture_output=True, text=True)
            if not os.path.exists(shot) or os.path.getsize(shot) < 10000:
                failed.append(n)
                if os.path.exists(shot):
                    os.remove(shot)
    finally:
        if temp and os.path.exists(temp):
            os.remove(temp)

    print("shot %d/%d pages into %s (book has %d pages)%s"
          % (len(wanted) - len(failed), len(wanted), a.out, total,
             "  full-bleed" if a.full else ""))
    if failed:
        sys.exit("ERROR: failed pages %s" % failed)
    print("next: contact_sheet.py %s/sheet.png --dir %s --cols 3" % (a.out, a.out))


if __name__ == "__main__":
    main()
