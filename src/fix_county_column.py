"""Fix wrong `county` column values in precinct CSVs (dry run by default).

    uv run python src/fix_county_column.py            # report only
    uv run python src/fix_county_column.py --write

County is taken from the filename. For each row whose county column doesn't match:
  * county/precinct swapped (precinct == filename county) -> swap back
  * otherwise, if county is a known alias/typo/case variant -> replace with canonical name
  * anything else is reported and left untouched.
Unchanged lines are copied byte-for-byte.
"""
import argparse
import csv
import io
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precinct_inventory as P  # noqa: E402

TYPOS = {"lafayaette": "Lafayette", "chicksaw": "Chickasaw", "wintson": "Winston", "stone +f120": "Stone"}


def fix_file(path, county):
    with open(path, newline="", encoding="utf-8") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    trailing = lines[-1] == ""
    if trailing:
        lines = lines[:-1]
    header = next(csv.reader([lines[0].lstrip("\ufeff")]))
    ci, pi = header.index("county"), header.index("precinct")
    out, stats, unresolved = [lines[0]], Counter(), []
    for ln in lines[1:]:
        row = next(csv.reader([ln]), [])
        if len(row) != len(header):
            return None, stats, [f"unparseable line {ln[:60]!r}"]
        cv = row[ci].strip()
        if cv != county:
            if P.norm_county(row[pi]) == county:          # swapped
                row[ci], row[pi] = county, cv
                stats["swapped"] += 1
            elif P.norm_county(cv) == county or cv.lower() in TYPOS and TYPOS[cv.lower()] == county:
                row[ci] = county
                stats["renamed"] += 1
            else:
                unresolved.append(ln[:80])
                out.append(ln)
                continue
            buf = io.StringIO()
            csv.writer(buf, lineterminator="").writerow(row)
            ln = buf.getvalue()
        out.append(ln)
    return nl.join(out) + (nl if trailing else ""), stats, unresolved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for path in P.precinct_files():
        county = P.norm_county(os.path.basename(path).split("__")[-2].replace("_", " "))
        if not county:
            continue
        new, stats, unresolved = fix_file(path, county)
        rel = os.path.relpath(path, P.ROOT)
        if not stats and not unresolved:
            continue
        print(f"{rel}: {dict(stats)}" + (f"  UNRESOLVED {len(unresolved)}: {unresolved[:2]}" if unresolved else ""))
        if args.write and new is not None and stats:
            with open(path, "w", newline="", encoding="utf-8") as f:
                f.write(new)


if __name__ == "__main__":
    main()
