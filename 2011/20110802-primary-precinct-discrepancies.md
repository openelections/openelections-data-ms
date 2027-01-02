# 2011 Primary (Aug 2, 2011) — Adams County State House district misassignments

Found by the `split_districts` data test after it was enabled on full-repo CI
(run 53197272349). Fixed in `20110802__ms__primary__precinct.csv` and
`counties/20110802__ms__primary__adams__precinct.csv` (20 rows each, `district`
field only; vote values unchanged).

## What was wrong

In Adams County's Democratic primary precinct rows:

| Candidate | District was | District now | Precincts | Votes sum |
|---|---|---|---|---:|
| Robert L. Johnson III | 96 | **94** | 15 (identical to James Rickey Gray's HD 94 precincts) | 2,579 |
| America "Chuck" Middleton | 94 | **85** | 5 (identical to Jeffery Harness's HD 85 precincts) | 413 |

Because Johnson's rows sat under district 96 in precincts where Angela Cockerham
(district 96) did not appear, `split_districts` saw two candidate groups in HD 96
that never shared a precinct.

## Evidence

* `2011/20110802__ms__primary.csv` (county-level results) places `James Rickey Gray`
  and `Robert Johnson` in district 94 (`D`), `Chuck Middleton` and `Jeffery Harness`
  in district 85 (`D`), and `Angela Cockerham` in district 96 (`D`).
* `Angela Cockerham`'s two Adams precinct rows (`Dist. 1, By-Pass Fire` and
  `Dist. 2, Beau Pre`) sum to **330**, matching the county CSV's exact Adams figure
  (330) for her in district 96.
* In the 2011 general (`20111108__ms__general.csv` and precinct file), those same
  five Adams precincts belong to Middleton's HD 85 race (he is listed under
  district 85), and `Robert L. Johnson, III` is listed under district 94.

After the change, HD 85 = {Middleton, Harness} sharing all 5 precincts, HD 94 =
{Gray, Johnson} sharing all 15 precincts, and HD 96 = {Cockerham} — all consistent
with the county CSV and `split_districts`.
