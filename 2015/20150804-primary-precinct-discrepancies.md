# 2015 Primary (Aug 4, 2015) — Clarke County "Home" typo for State Rep. Steve Horne

Found by the `split_districts` data test (run 53197272349). Fixed in
`20150804__ms__primary__precinct.csv` and
`counties/20150804__ms__primary__clarke__precinct.csv`: candidate
`"Stephen A. 'Steve' Home"` → `"Stephen A. 'Steve' Horne"` on 23 Clarke rows
(HD 81, `R`), matching the spelling already used on Lauderdale's 42 HD 81 rows.
Vote values (including the source's `'x'` placeholders in precincts outside the
district) are unchanged.

## Evidence

* `2015/20150804__ms__primary.csv` (county-level results) lists `Stephen Horne`
  in `State House` district 81 (`R`): Clarke **147**, Lauderdale **3,914**,
  TOTAL **4,061**.
* Clarke's two numeric precinct rows sum to 147 and Lauderdale's 16 numeric
  precinct rows sum to 3,914 — exact county-total agreement on both sides of the
  spelling split. The two groups were the same candidate, split apart only by the
  missing `r` in Clarke's rows.

Related same-root-cause cleanup done at the same time (not flagged by
`split_districts` because the spelling was uniform within each file):

* **2019 primary** (`20190806__ms__primary__precinct.csv`,
  `2019/counties/20190806__ms__primary__lauderdale__precinct.csv`,
  `2019/counties/20190806__ms__primary__clarke__precinct.csv`): `"Stephen A 'Steve'
  Home"` → `"Stephen A 'Steve' Horne"` on 16 Lauderdale (sum 3,993) and 2 Clarke
  (sum 198) rows. Matches certified county CSV `20190806__ms__republican__primary__county.csv`
  (`Stephen A. (Steve) Horne`, district 81, REP: Clarke 198, Lauderdale 3,993).
* **2019 general** (`20191105__ms__general__precinct.csv`,
  `2019/counties/20191105__ms__general__lauderdale__precinct.csv`): `"Stephen A
  'Steve' Home"` → `"Stephen A 'Steve' Horne"` on 14 Lauderdale rows (sum 5,733).
  See `../2019/20191105-general-precinct-discrepancies.md`.
