# 2013-11/12 special elections (municipal + county/school specials) — sources and quirks

 precinct-level results transcribed by direct vision reading of the scanned
 "Official Recapitulation" PDFs in `~/code/openelections-sources-ms/2013/general/`
 (rendered 200 dpi; every race reconciled cell-by-cell against the printed
 countywide TOTAL rows before any file was written). These are the first
 local-office results committed for MS: user directive was to include all offices
 shown (school trustees, election commissioners, supervisors, constables, coroner,
 county/prosecutor attorney, medical examiner, municipal Mayor/Alderman/Executive
 Committee).

Files:

- `counties/20131105__ms__special__general__<county>__precinct.csv` — 28 counties.
  Every PDF's header prints "Special Election" (all were vacancy-fill specials held
  at the Nov 5 2013 general: school district seats, county-office specials, an
  election-commissioner race). Benton's file contains only the Election
  Commissioner District 2 race — the State House 5 special in the same PDF is
  already covered by `20131105__ms__special__general__state_house__5__precinct.csv`.
- `counties/20131112__ms__special__primary__sunflower__precinct.csv` —
  Municipality of Indianola (Sunflower Co.) special Democratic **Primary**, held
  November **12**, 2013 per the printed header (post-general fill-in; hence its own
  date). Mayor + Alderman wards 1-5 + Democratic Executive Committee; winners not
  marked (majority achieved in all single-seat races, so no runoffs).

Not transcribed (canceled/no results), per source PDFs: **Madison** (Canton Municipal
School District trustee election canceled — candidate-withdrawal letter + EC minutes),
**Greene District Three Appointment** (board appointment, no election), **Jasper
County School Board District Three** (sole candidate declared elected), **Scooba**
(town board minutes only, no results).

Per-PDF transcription notes (orientation, race tables, TOTAL-vs-sum math,
discrepancy resolutions) live in `cache/2013vision/extraction/*.notes.md` (git
ignored working dir); the ones worth carrying forward:

- **SEMS summary vs recap crosstab drift**: Bolivar page-6 "All Counters" totals
  exceed the itemized crosstab in every race (absentee/affidavit ballots no table
  itemizes); Benton's page-3 summary shows 181 for Bean-Thurston vs the crosstab's
  182; HD5's page-3 summary shows DeBerry 127 vs crosstab 128. Crosstab kept as the
  arbiter in all cases (source-fidelity convention).
- **Sunflower**: the recap prints X for all data cells; every vote is HANDWRITTEN
  in pen. All 15 candidates' handwritten county totals reconcile exactly with the
  handwritten precinct sums.
- **Humphreys**: single low-confidence cell — Isola North (2ln 2010), Eliot
  Wheeler, blurred fax glyph, reads 227 per the printed-TOTAL equation (287/237
  alternates rejected); flagged in humphreys notes.
- **Pike**: two real precincts share a printed name — two "Courthouse" ((11)/(12)) and
  two "ST. MARY OF THE PINES" ((30)/(32)). Kept in printed order, not merged.
- **Lee + Monroe**: two county files carry the one-precinct halves of the same
  Nettleton School Board District 2 race (34/14 and 142/62).
- **Office labels**: decomposed "Office N-District N" SEMS headers into
  office + district columns (e.g. "School Board 2-Beat 2 School Bd" → office
  `School Board`, district `2`). School districts named in the office text where
  needed to disambiguate seats (`North Bolivar School Board Trustee` vs `West
  Bolivar ...`, `Quitman School Trustee` vs `Enterprise School Trustee`).
- **Winner column** left empty throughout, matching the sibling
  `20131105__ms__special__general__state_house__5__precinct.csv` convention.
