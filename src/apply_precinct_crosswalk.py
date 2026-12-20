"""Apply precincts/crosswalk.csv to the precinct CSVs (dry run by default).

    uv run python src/apply_precinct_crosswalk.py --county Lafayette           # dry run + report
    uv run python src/apply_precinct_crosswalk.py --county Lafayette --write   # rewrite files

Only the ``precinct`` field of rows whose name has status=merged is changed. Unchanged lines are
copied byte-for-byte, so diffs show only the renamed rows. A file is skipped (and nothing written)
if any safety gate fails.
"""
import argparse
import csv
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precinct_inventory as P  # noqa: E402

CROSSWALK = os.path.join(P.OUT_DIR, "crosswalk.csv")
REPORT = os.path.join(P.OUT_DIR, "apply_report.md")
DUP_KEY = ("precinct", "office", "district", "party", "candidate")


def load_crosswalk():
    m = {}
    if os.path.exists(CROSSWALK):
        with open(CROSSWALK, newline="") as f:
            for r in csv.DictReader(f):
                if r["status"] == "merged":
                    m.setdefault(r["county"], {})[r["raw_precinct"]] = r["canonical_precinct"]
    return m


def rewrite(path, mapping):
    """Return (new_text, changed_by_name Counter, error_or_None)."""
    with open(path, newline="", encoding="utf-8") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    trailing = lines[-1] == ""
    if trailing:
        lines = lines[:-1]
    header = next(csv.reader([lines[0].lstrip("\ufeff")]))
    if "precinct" not in header:
        return None, Counter(), "no precinct column"
    pi = header.index("precinct")
    out, changed, before, after = [lines[0]], Counter(), Counter(), Counter()
    idx = {k: header.index(k) for k in DUP_KEY if k in header}
    for ln in lines[1:]:
        row = next(csv.reader([ln]), [])
        if len(row) != len(header):
            return None, Counter(), f"unparseable/multi-line record: {ln[:60]!r}"
        key = tuple(row[i] for i in idx.values())
        before[key] += 1
        new = mapping.get(row[pi].strip())
        if new is not None and new != row[pi].strip():
            changed[row[pi].strip()] += 1
            row[pi] = new
            import io
            buf = io.StringIO()
            csv.writer(buf, lineterminator="").writerow(row)
            ln = buf.getvalue()
        out.append(ln)
        after[tuple(row[i] for i in idx.values())] += 1
    # gates
    if len(out) != len(lines):
        return None, Counter(), "row count changed"
    new_dups = {k for k, v in after.items() if v > 1} - {k for k, v in before.items() if v > 1}
    if new_dups:
        return None, Counter(), f"would create {len(new_dups)} duplicate key(s), e.g. {sorted(new_dups)[0]}"
    return nl.join(out) + (nl if trailing else ""), changed, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--county")
    ap.add_argument("--year")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    cw = load_crosswalk()
    report = ["# Precinct crosswalk apply report", "", f"mode: {'WRITE' if args.write else 'dry run'}", ""]
    n_files = n_rows = n_fail = 0
    for path in P.precinct_files():
        county = P.norm_county(os.path.basename(path).split("__")[-2].replace("_", " "))
        if not county or county not in cw or (args.county and county.lower() != args.county.lower()):
            continue
        if args.year and not os.path.relpath(path, P.ROOT).startswith(args.year):
            continue
        new_text, changed, err = rewrite(path, cw[county])
        rel = os.path.relpath(path, P.ROOT)
        if err:
            n_fail += 1
            report.append(f"- **SKIPPED** `{rel}`: {err}")
            continue
        if not changed:
            continue
        n_files += 1
        n_rows += sum(changed.values())
        report.append(f"- `{rel}`: " + "; ".join(f"{a!r}→{cw[county][a]!r} ({n} rows)" for a, n in sorted(changed.items())))
        if args.write:
            with open(path, "w", newline="", encoding="utf-8") as f:
                f.write(new_text)
    report += ["", f"{n_files} file(s), {n_rows} row(s) {'rewritten' if args.write else 'would change'}; {n_fail} skipped by gates."]
    text = "\n".join(report)
    print(text)
    os.makedirs(P.OUT_DIR, exist_ok=True)
    with open(REPORT, "w") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
