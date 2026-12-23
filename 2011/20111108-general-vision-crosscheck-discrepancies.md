# 2011 General Election — precinct-level vision crosscheck discrepancies

Cross-check of `20111108__ms__general__precinct.csv` against per-county "Official
Recapitulation" PDFs in `~/code/openelections-sources-ms/2011/general/`, using direct
vision transcription of rendered pages (200 dpi, no OCR). Six counties fully parsed:
Issaquena, Sharkey, Franklin, Benton, Calhoun, Wilkinson. Every tracked race in each
county (statewide offices, State Senate/House, Measures 26/27/31) was transcribed and
reconciled against the PDFs' own printed TOTAL columns; all county-level sums matched.

Two one-vote errors were found in the consolidated file and corrected (see below).
A third, larger defect — the missing State Treasurer race for 40 counties — is
documented but not yet repairable from data in hand.

## Corrected in this pass

| County | precinct | race | was | now (per PDF) | Evidence |
|---|---|---|---|---|---|
| Franklin | Roxie | Measure 27 (Voter ID), No | 164 | **165** | Recap cells; printed county TOTAL 1,100 only reconciles with 165 |
| Calhoun | Bruce # 3 | Measure 27 (Voter ID), No | 272 | **273** | Recap cells; printed county TOTAL 1,952 requires 273; Bruce # 3 ballot turnout ties at 946 across all three measures with 273 |

After both fixes, Franklin Measure 27 No sums to 1,100 and Calhoun Measure 27 No sums
to 1,952, matching the recaps' printed TOTALs, and all six crosschecked counties
reconcile cell-for-cell (948 vision-transcribed rows).

## Resolved: State Treasurer missing from the consolidated file

An initial scan found **no State Treasurer rows for the 40 counties** alphabetically
from Lafayette through Yazoo (859 precincts × 3 candidates = 2,577 rows) in
`20111108__ms__general__precinct.csv`. The per-county files under `2011/counties/`
turned out to be **more complete than the consolidated file** — all 82 counties carry
Treasurer rows there, and the Sharkey and Wilkinson blocks were verified cell-for-cell
against the recaps by vision transcription (0 mismatches).

Resolution: the two one-vote corrections and Over/Under Votes casing were applied to
the per-county files (21 counties had lowercase labels — note Panola uses a
party-before-candidate column order and quoted fields), and the consolidated file was
backfilled with 2,577 Treasurer rows sourced from the per-county files. All 82 counties
now carry Treasurer rows; every county block remains contiguous; no duplicate keys.

**County-total verification (Dec 2026, direct vision):** the countywide Treasurer
TOTAL row (Fitch / Moran / O'Hara) was read from each of the 38 counties' recap PDFs
and compared with the committed precinct sums — all 38 reconcile exactly (with the
Sharkey and Wilkinson blocks already verified cell-for-cell, all 40 backfilled
counties are confirmed at the county-total level; read from recap pages 2-6 varying
by county, and from the SEMS precinct-by-precinct fax report for Quitman). Every
apparent mismatch during the crosscheck traced to the reader (flipped-page row
pairing, wrong race block, one-digit misreads), never to the committed data.

## Notes for future 2011 work

- Calhoun's measures page is **handwritten** (clerk-filled YES/NO/TOTAL cells) and
  contains its own internal errors: per-precinct ballot totals do not tie across the
  three measures for Calhoun City # 1, Calhoun City 4, Derma # 5, and Vardaman. Where
  the sheet's printed TOTAL and cells contradict each other, the TOTAL was followed
  (Measure 31 Yes @ Calhoun City # 1: cell reads "390" but the printed TOTAL 4,380
  requires 370; the file's 370 stands). The sheet could not arbitrate its own typo'd
  cells everywhere.
- Wilkinson's recap includes a circuit-court petition/order: GEMS never transferred
  the three initiative results, so the election was reopened and re-certified Dec. 8,
  2011. The recap's measure pages are the amended results (Measure 31 Yes countywide
  1,660, not the 1,650 stated in the petition). File values match the amended results.
- PSC, Transportation Commissioner, District Attorney and county/local offices are
  intentionally excluded from the consolidated file per repo scope.

## Madison's Ridgeland Precinct 3 — source is X for the entire ballot (resolved, no numeric fix)

Every race row for Madison's Ridgeland Precinct 3 carries a literal `x` vote (35 rows);
its 12 measure rows were blank and have been set to `x` for consistency, in both the
consolidated and per-county files. This is verified faithful to the source, not a
keying gap: the Madison recap itself prints X for the precinct's entire column —
statewide offices (recap page 2) and the measures (recap page 27) — even though
statewide races have no districts, so it cannot be the out-of-district X convention.
The recap's printed countywide TOTALs exclude the precinct and match the committed
sums exactly (Governor 21,176/12,349; Treasurer 21,105/11,485/541; read from recap
page 5). The 2008 general Madison recap shows the same all-X column, so this is a
phantom precinct in the SEMS master — carried on the precinct list but reporting no
ballots across elections. Values are retained as `x` per source fidelity; do not
"fix" them to zeros or attempt to recover votes from other precincts.
