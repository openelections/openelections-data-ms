# 2019 Primary (Aug 6, 2019) — Amite HD 97 candidate-name misattribution (Brady / Mims)

Found by the `split_districts` data test (run 53197272349): HD 97 (`R`) in
`20190806__ms__primary__precinct.csv` had `Sam C Mims V` (Adams, Pike) and
`Steve Brady` (Amite) in disjoint county groups.

Fixed in `20190806__ms__primary__precinct.csv` and
`counties/20190806__ms__primary__amite__precinct.csv`: `candidate` changed from
`Steve Brady` to `Sam C Mims V` (the spelling already used in this file's Adams and
Pike rows) on 11 Amite `State House` district `97` (`R`) rows. District, party, and
vote values unchanged. Local offices (like Amite's Supervisor District 4, where
the real Steve Brady ran) are outside this repo's data conventions, as in the
existing Amite file.

## Evidence (Amite official county recap PDF)

Downloaded Amite's official 2019 Republican Primary "Official Recapitulation"
scan from SoS: `https://www.sos.ms.gov/elections/electionResults/2019RepublicanPrimary/Amite.pdf`
(7 pages, printed pages 1–7; also reconciles against SoS certified
`20190806__ms__republican__primary__county.csv`):

* **Printed page 6 (PDF page 5)**: under `State House Of Rep 97-District 97`, the
  candidate is **`Sam C. Mims V`** (Republican): East Fork **147**, East Liberty
  **34**, Homochitto **17**, Liberty **5** (`X` in all other columns on that page).
* **Printed page 7 (PDF page 7, with `TOTAL`)**: continuing HD 97, `Sam C. Mims V`
  has New Zion **78**, Oneil **16**, Smithdale **109**, South Liberty **0**,
  Tangipahoa **178**, Tickfaw **9**, Zion Hill **13** (`X` elsewhere), printed
  **TOTAL = 606**.
* Those 11 values (summing to **606**) are **exactly** the values our CSV had
  attached to `Steve Brady`. On the same PDF pages, immediately below Mims's row
  under header `Supervisor District 4-Supervisor District 4`, the real `Steve
  Brady` has different votes (e.g. East Fork 130, Smithdale 104, Tangipahoa 170,
  Supervisor TOTAL 444).
* Certified county CSV `20190806__ms__republican__primary__county.csv` confirms
  HD 97 (`REP`) is `Sam C. Mims, V`: Adams 547, Amite **606**, Franklin 49,
  Pike 2,407 — and contains no `Steve Brady` in any House race. Mims and Ben
  Thompson (D, HD 97) also share these precincts in the 2019 general.

For the HD 81 `"Home"` → `"Horne"` spelling normalization applied at the same
time (2019 primary, 2019 general, and 2015 primary), see
`../2015/20150804-primary-precinct-discrepancies.md`.
