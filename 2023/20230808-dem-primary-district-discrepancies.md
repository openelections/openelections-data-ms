# 2023 Democratic Primary (Aug 8, 2023) — State House district wrap-around mislabels

Found by the `split_districts` data test (run 53197272349). Fixed in both
`20230808__ms__democratic__primary__precinct.csv` and
`20230808__ms__democratic__primary__county.csv`.

## Root cause

`20230808__ms__democratic__primary__county.csv` was extracted with the per-page
vision-LLM pipeline (`src/extract_2023_primary_county_pdf.py` via
`batch_extract_2023_primary.py`) from the SoS's statewide Democratic Official
Recapitulation PDF (the text-layer file is
`~/code/openelections-sources-ms/2023/primary-dem/2023%20Democratic%20Primary%20Official%20Results%202.pdf`).
The `__precinct.csv` file carries the same district labels on its
`State House Of Rep` rows (its non-`X` county vote sums match the county CSV for
every candidate below).

The PDF is a crosstab organized by **county-chunk sheets** (each page has ~11
county columns; pages cycle through county chunks for each group of offices).
District sections wrap across *non-adjacent* pages: a district header sits at the
bottom of a sheet whose last candidate row(s) spill onto the top of the next sheet
for that same county chunk (several PDF pages later). In page images and linear
`extract_text()` output, those wrapped candidate rows sit at the top of the page
*above* the first office header printed on that page. The vision model assigned
such top-of-page spillover candidates to the **last** `State House Of Rep` header
on the *same* page, and then did the same thing on the final county-chunk page
holding the `TOTAL` column — so each mislabeled candidate's county cells summed
to its own printed TOTAL under its wrong district label and **passed
`verify_party`** (`verify_party` keys on `(office, district, candidate, party)`).

Additionally, on PDF page 58 the model shifted Woods/Holloway's two non-`X` HD 27
cells one column left onto `Rankin` (reading `'X'` as `Scott`), which also cannot
be caught by summing across counties.

## Deterministic verification (100% reconciliation)

`src/parse_recap_pdf.py` already handles chunk-aware sheet wrapping via
`pending_office` keyed by `chunk_id` (county-column set). Running `parse_pdf(pdf, "DEM")`
and deduplicating the PDF's two duplicate copies of the sheet run (every result
row appears twice with identical votes) reconciles **all 110 candidates' summed
county votes to their printed `TOTAL` column exactly**, and matches all 164
non-`X` House cells in county, candidate, and vote value.

Cross-checked against the 2023 general (`20231107__ms__general__county.csv`):
Burnett is District 9 Dem in general, James-Jones District 51 Dem (Straughter her
primary opponent), Bonner District 86 Dem, Jeramey Anderson District 110 Dem
(Stallworth his primary opponent in Jackson, 610 vs 1,397 votes).

## Changes

District label changes (all rows of each candidate's `State House Of Rep` contest
in precinct CSV, all 82 `X`/vote rows per candidate in county CSV):

| Candidate | County(s) with real votes | District was | District now | Printed TOTAL check |
|---|---|---|---|---:|
| Cedric Burnett | Coahoma, DeSoto, Quitman, Tate, Tunica | 27 (collided with Woods/Holloway) | **09** | 3,491 = 3,491 |
| Rufus E. Straughter | Holmes, Humphreys, Leflore, Sharkey, Yazoo | 65 (collided with C. Bell) | **51** | 1,712 = 1,712 |
| Timaka James-Jones | Holmes, Humphreys, Leflore, Sharkey, Yazoo | 65 (collided with C. Bell) | **51** | 4,320 = 4,320 |
| Annita Bonner | Greene, Perry, Wayne | 110 (collided with Anderson) | **86** | 1,862 = 1,862 |
| Ronnie Crudup Jr. | Hinds | 86 (not caught by `split_districts`: Bonner was also moved off 86, leaving Crudup alone) | **71** | 2,525 = 2,525 |
| Shira Stallworth | Jackson | 121 (collided with DeDeaux) | **110** | 610 = 610 |

Scott/Rankin fix in `20230808__ms__democratic__primary__county.csv` (HD 27):

* `James Edward Woods Jr.` — `Scott` `X` → **204**, `Rankin` `204` → **`X`**
* `Kenji L. Holloway` — `Scott` `X` → **328**, `Rankin` `328` → **`X`**
* Verified on PDF page 58 (and page 229 copy): county header `Scott` (column 7)
  holds `204` / `328`; `Rankin` (column 6) holds `X`.

After these edits, the county CSV's House section matches the deterministic parse
of the certified PDF 100% (all 164 non-`X` cells and all district labels, native
zero-padded `'09'` format preserved), and `split_districts` passes on both files.

## Pre-existing issues observed but intentionally left out of this fix

* `2023/20230808__ms__democratic__primary__precinct.csv` contains 245 rows with
  `office='U.S. House'`, `district=''`, `party='Democrat'` (or `'DEM'`) where the
  `candidate` field holds local-office strings like `'Chancery Clerk, Angie Isaac
  King'` and `'Supervisor Dist 03-Supervisor Dist 3, Angela Gibson Hutchins'`.
  Scott County's Woods/Holloway HD 27 rows (204 and 328 precinct-sum equivalents)
  are likewise labeled `office='U.S. House'`, `district=''`, `party='Democrat'`.
  These come from the separate per-county PDF conversion, have blank districts,
  and do not affect `split_districts`. Fixing them requires a separate cleanup of
  that file's county-source office labels (and `2019`-style local-office scoping).
* The SoS DEM statewide PDF contains two copies of the sheet run (page footers
  `Page : 1`–`Page : 110` and then a second sequence restarting at `Page : 3`).
  Any re-extraction must deduplicate pages or `parse_pdf` sums double (the
  `county CSV` has one row per (county, candidate), so deduplication already
  happened implicitly in the original pipeline).
