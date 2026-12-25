"""
Saves a book of the World English Bible (WEB, public domain) into content/source/web/<BOOK>.txt,
one verse per line (`EXO 1:1 Now these are the names…`), the same format as the retelling.

The retelling (content/source/retelling/) is written verse by verse from this file, never from
memory, and a unit test checks every retold verse of the book has its WEB verse here.

    python scripts/content/fetch_web.py EXO            # one book
    python scripts/content/fetch_web.py EXO LEV NUM    # several
    python scripts/content/fetch_web.py EXO --force    # replace a saved book

Source: ebible.org's verse-per-line edition (https://ebible.org/Scriptures/eng-web_vpl.zip).
Book codes are the 3-letter codes the retelling uses (GEN, EXO, 1SA, PSA, MAT…).
Needs only the Python standard library.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://ebible.org/Scriptures/eng-web_vpl.zip"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "content" / "source" / "web"
# eBible's file names some books differently from the game (BOOK_NAMES in src/core/content/bible.ts).
EBIBLE_CODES = {
    "SNG": "SOL", "EZK": "EZE", "JOL": "JOE", "NAM": "NAH", "MRK": "MAR", "JHN": "JOH",
    "PHP": "PHI", "JAS": "JAM", "1JN": "1JO", "2JN": "2JO", "3JN": "3JO",
}
LINE = re.compile(r"^([A-Z0-9]{3}) (\d+):(\d+) (.+)$")


def download() -> list[str]:
    print(f"Downloading {URL} ...")
    req = urllib.request.Request(URL, headers={"User-Agent": "python-content-script"})
    with urllib.request.urlopen(req, timeout=60) as res:
        data = res.read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        name = next(n for n in z.namelist() if n.endswith("_vpl.txt"))
        return z.read(name).decode("utf-8-sig").splitlines()


def clean(text: str) -> str:
    # One verse, one line: collapse stray whitespace the source sometimes carries.
    return " ".join(text.split())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("books", nargs="+", help="3-letter book codes, e.g. EXO")
    ap.add_argument("--force", action="store_true", help="replace a book already saved")
    args = ap.parse_args()

    books = [b.upper() for b in args.books]
    todo = [b for b in books if args.force or not (OUT / f"{b}.txt").exists()]
    for b in set(books) - set(todo):
        print(f"{b}: already saved (content/source/web/{b}.txt); --force to replace")
    if not todo:
        return 0

    lines = download()
    OUT.mkdir(parents=True, exist_ok=True)
    failed = False
    for book in todo:
        verses = []
        for raw in lines:
            m = LINE.match(raw.strip())
            if m and m.group(1) == EBIBLE_CODES.get(book, book) and m.group(4).strip():
                verses.append(f"{book} {int(m.group(2))}:{int(m.group(3))} {clean(m.group(4))}")
        if not verses:
            print(f"{book}: no verses found (check the book code)", file=sys.stderr)
            failed = True
            continue
        (OUT / f"{book}.txt").write_text("\n".join(verses) + "\n", encoding="utf-8", newline="\n")
        chapters = len({v.split(" ")[1].split(":")[0] for v in verses})
        print(f"{book}: {len(verses)} verses in {chapters} chapters -> content/source/web/{book}.txt")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
