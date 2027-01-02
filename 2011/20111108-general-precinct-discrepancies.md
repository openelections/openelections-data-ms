# 2011 General (Nov 8, 2011) — Wayne County HD 105 precinct misassignment

Found by the `split_districts` data test (run 53197272349). Fixed in
`20111108__ms__general__precinct.csv` and
`counties/20111108__ms__general__wayne__precinct.csv` (`precinct` field on 2
Dennis L. DeBar, Jr. rows; vote values and districts unchanged).

## What was wrong

In Wayne County's State House district 105 rows, the three candidates never
appeared together in a precinct:

* `Dennis L. DeBar, Jr.` (R): `Eucutta` = 104, `Winchester` = 154
* `Dale Mitchell Kimble` (D): `State Line` = 232, `Buckatunna` = 213
* `Latricia Ann Cornelson` (I): `State Line` = 7, `Buckatunna` = 8

## Evidence (official county recap PDF)

Rendered pages from Wayne County's official "Official Recapitulation" scan
(`~/code/openelections-sources-ms/2011/general/Wayne.pdf`, printed pages 4, 6, 8 —
PDF pages 5, 8, 9) show:

* Page 4 ends with the header `State House Of Rep 105-District 105`.
* Page 6 (precinct columns `Waynesboro City 1` … `Beat Four`) has all three rows
  aligned in the **same columns**: `State Line` = **104 / 232 / 7**, `Buckatunna` =
  **154 / 213 / 8**; every other precinct in those columns (including `Eucutta`
  and `Winchester`) prints `X` for all three. Our CSV's HD 86 rows on the same page
  (`Lane` 87/42 in State Line/Buckatunna, 60/94 in Eucutta; `Purvis` 113/48, 94/117)
  match our CSV exactly, confirming only DeBar's row had shifted one column right.
* Page 8 (with `TOTAL`) prints `258`, `445`, `15` — which equal 104+154, 232+213,
  and 7+8 respectively, and match `20111108__ms__general.csv` (district 105: DeBar
  258, Kimble 445, Cornelson 15). `split_districts` now passes on the file.

Note: the HD 86 rows remain in `State Line`/`Buckatunna`/`Eucutta`/`Winchester`
alongside the corrected HD 105 rows, exactly as printed on page 4 of the recap.
