# 2019 General (Nov 5, 2019) — Lauderdale "Home" typo for State Rep. Steve Horne

Found by the `split_districts` data test (run 53197272349): district 81 had
`"Stephen A 'Steve' Horne"` (Clarke, 2 precincts) and `"Stephen A 'Steve' Home"`
(Lauderdale, 14 precincts) in disjoint candidate groups.

Fixed in `20191105__ms__general__precinct.csv` and
`counties/20191105__ms__general__lauderdale__precinct.csv`: candidate
`"Stephen A 'Steve' Home"` → `"Stephen A 'Steve' Horne"` on 14 Lauderdale HD 81
rows (`R`), matching the spelling already used on Clarke's 2 rows. Vote values
and districts unchanged.

## Evidence

* Certified county CSV `20191105__ms__general__county.csv` lists
  `Stephen A. 'Steve' Horne` in district 81 for both counties: Clarke **239**,
  Lauderdale **5,733**.
* Our precinct sums match both county figures exactly: Clarke's 2 `Horne` rows
  (`Energy` 125 + `Snell` 114 = 239) and Lauderdale's 14 rows (sum **5,733**). The
  two groups were the same candidate, split apart only by the missing `r` in
  Lauderdale's rows.

For the same `Home` → `Horne` typo fixed in the 2015 primary and 2019 primary, see
`../2015/20150804-primary-precinct-discrepancies.md`.
