"""Precinct-name inventory and conservative merge-candidate generation.

Nothing here modifies data. It reads every ``20*/counties/*precinct.csv``,
groups precinct names by county, and proposes pairs of names that *might* be
the same precinct for a human to review (see precinct_dashboard.py).

    uv run python src/precinct_inventory.py --check-counties
    uv run python src/precinct_inventory.py            # writes precincts/inventory.csv
    uv run python src/precinct_inventory.py --county Lafayette
"""
import argparse
import csv
import glob
import os
import re
from collections import defaultdict
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "precincts")

MS_COUNTIES = """Adams Alcorn Amite Attala Benton Bolivar Calhoun Carroll Chickasaw Choctaw Claiborne
Clarke Clay Coahoma Copiah Covington DeSoto Forrest Franklin George Greene Grenada Hancock Harrison
Hinds Holmes Humphreys Issaquena Itawamba Jackson Jasper Jefferson Jefferson-Davis Jones Kemper
Lafayette Lamar Lauderdale Lawrence Leake Lee Leflore Lincoln Lowndes Madison Marion Marshall Monroe
Montgomery Neshoba Newton Noxubee Oktibbeha Panola Pearl-River Perry Pike Pontotoc Prentiss Quitman
Rankin Scott Sharkey Simpson Smith Stone Sunflower Tallahatchie Tate Tippah Tishomingo Tunica Union
Walthall Warren Washington Wayne Webster Wilkinson Winston Yalobusha Yazoo""".split()
CANON_COUNTY = {c.replace("-", " ").lower(): c.replace("-", " ") for c in MS_COUNTIES}

# Words that carry no identity for matching purposes.
NOISE_WORDS = {"precinct", "voting", "pct", "box"}
# Split-precinct / district suffixes such as H06, S12, D3 — must never be merged across.
SUFFIX_RE = re.compile(r"\b([HS]\d{1,3})\b", re.I)


def precinct_files():
    return sorted(glob.glob(os.path.join(ROOT, "20*", "counties", "*precinct.csv")))


def election_id(path):
    """'20241105__ms__general__lafayette__precinct.csv' -> '20241105 general' (party/runoff kept)."""
    parts = os.path.basename(path).split("__")
    date, kind = parts[0], [p for p in parts[1:-2] if p != "ms"]
    return f"{date} {' '.join(kind)}".strip()


COUNTY_ALIASES = {"jeff davis": "Jefferson Davis", "clairborne": "Claiborne"}


def norm_county(c):
    key = re.sub(r"\s+", " ", c.replace("-", " ").strip()).lower()
    if key in COUNTY_ALIASES:
        return COUNTY_ALIASES[key]
    return CANON_COUNTY.get(re.sub(r"\s+", " ", c.replace("-", " ").strip()).lower())


def read_rows(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def to_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def check_counties():
    """Report non-canonical county values (report only)."""
    bad = defaultdict(set)
    for path in precinct_files():
        seen = {(r.get("county") or "").strip() for r in read_rows(path)}
        for c in seen:
            if c and norm_county(c) != c:
                bad[c].add(os.path.relpath(path, ROOT))
    for c in sorted(bad):
        guess = norm_county(c)
        if guess is None:
            sm = max(CANON_COUNTY.values(), key=lambda k: SequenceMatcher(None, k.lower(), c.lower()).ratio())
            guess = f"?{sm}"
        print(f"{c!r:28} -> {guess:14} {len(bad[c])} file(s), e.g. {sorted(bad[c])[0]}")
    print(f"\n{len(bad)} non-canonical county value(s)")
    return bad


def load(county_filter=None):
    """Return stats[county][precinct][election] = dict(rows, votes, keys, offices, files)."""
    stats = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {
        "rows": 0, "votes": 0, "keys": set(), "districts": set(), "file": ""})))
    for path in precinct_files():
        elec = election_id(path)
        # county comes from filename: robust against typos in the county column
        fcounty = os.path.basename(path).split("__")[-2].replace("_", " ")
        county = norm_county(fcounty)
        if county is None:
            print(f"WARNING: skipping {os.path.relpath(path, ROOT)} (county {fcounty!r} not recognised)")
            continue
        if county_filter and county.lower() != county_filter.lower():
            continue
        for r in read_rows(path):
            p = (r.get("precinct") or "").strip()
            if not p:
                continue  # totals rows
            s = stats[county][p][elec]
            s["rows"] += 1
            s["votes"] += to_int(r.get("votes"))
            s["keys"].add(((r.get("office") or "").strip().lower(), (r.get("district") or "").strip(),
                           (r.get("candidate") or "").strip().lower()))
            s["file"] = os.path.relpath(path, ROOT)
    return stats


def norm_key(name):
    """Matching key only — never written to data."""
    s = name.lower()
    s = re.sub(r"\s*([-#/&.,])\s*", r"\1", s)
    s = re.sub(r"[#.,]", " ", s)
    toks = [t for t in re.split(r"[\s\-/&]+", s) if t and t not in NOISE_WORDS]
    return " ".join(toks)


def digits(name):
    return re.findall(r"\d+", name)


def suffixes(name):
    return sorted(m.upper() for m in SUFFIX_RE.findall(name))


def cooccur(elecs_a, elecs_b):
    """True if both names report the same (office, district, candidate) in one election —
    i.e. they are two real precincts in that election."""
    for e in set(elecs_a) & set(elecs_b):
        if elecs_a[e]["keys"] & elecs_b[e]["keys"]:
            return True
    return False


def tier(a, b, ea, eb):
    """Return (tier, score, reason) or None if the pair must not be suggested."""
    if digits(a) != digits(b) or suffixes(a) != suffixes(b):
        return None
    if cooccur(ea, eb):
        return None
    ka, kb = norm_key(a), norm_key(b)
    if ka == kb:
        return "A", 1.0, "formatting only"
    ratio = SequenceMatcher(None, ka, kb).ratio()
    if len(ka) >= 6 and len(kb) >= 6 and (ratio >= 0.92 or dl_distance(ka, kb) <= 2):
        return "B", ratio, "likely typo"
    ta, tb = set(ka.split()), set(kb.split())
    if (ta < tb or tb < ta) and min(len(ta), len(tb)) >= 1:
        return "C", ratio, "token containment"
    if ratio >= 0.85:
        return "C", ratio, "similar"
    return None


def dl_distance(a, b):
    """Damerau–Levenshtein (optimal string alignment)."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


def candidates(county_stats):
    """Yield dicts describing candidate pairs for one county, best tier first."""
    names = sorted(county_stats)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            t = tier(a, b, county_stats[a], county_stats[b])
            if t:
                out.append({"a": a, "b": b, "tier": t[0], "score": round(t[1], 3), "reason": t[2]})
    out.sort(key=lambda x: (x["tier"], -x["score"], x["a"]))
    return out


def default_canonical(county_stats, a, b):
    """Name used in more elections wins; ties go to the most recent election."""
    def key(n):
        e = sorted(county_stats[n])
        return (len(e), e[-1])
    return a if key(a) >= key(b) else b


def write_inventory(stats):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "inventory.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["county", "precinct", "election", "rows", "votes", "file"])
        for c in sorted(stats):
            for p in sorted(stats[c]):
                for e in sorted(stats[c][p]):
                    s = stats[c][p][e]
                    w.writerow([c, p, e, s["rows"], s["votes"], s["file"]])
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-counties", action="store_true", help="report non-canonical county values and exit")
    ap.add_argument("--county")
    args = ap.parse_args()
    if args.check_counties:
        check_counties()
        return
    stats = load(args.county)
    path = write_inventory(stats)
    n_names = sum(len(v) for v in stats.values())
    print(f"{len(stats)} counties, {n_names} distinct precinct names -> {os.path.relpath(path, ROOT)}")
    tot = defaultdict(int)
    for c in sorted(stats):
        for cand in candidates(stats[c]):
            tot[cand["tier"]] += 1
    print("candidate pairs by tier:", dict(sorted(tot.items())))


if __name__ == "__main__":
    main()
