# 2025-06-03 municipal general — sources, method, quirks, and open questions

Precinct-level results for the 144 municipalities that submitted "Recapitulation
Report" PDFs to `~/code/openelections-sources-ms/2025/general/`, transcribed by
vision (19 parallel transcription passes; every city's per-city transcription notes
and verification crops live in git-ignored `cache/2025vision/extraction/*.notes.md`).
Merged into `counties/20250603__ms__general__<county>__precinct.csv` — 65 county
files, 3,083 rows, per-city rows sorted by race. Office naming per direction:
`Mayor of <City>`, `<City> - Aldermen` for citywide at-large boards,
`<City> - Alderman Ward One` (wards spelled out), `<City> - <Title>` otherwise
(Councilmember/Councilman/Alderperson wording kept where the report prints it).
Measure races are `<City> - <Measure>` with For/Against or Yes/No candidates.

## Not converted (nothing to convert)
- **Newton** — 2025 election dispensed with per Miss. Code §23-15-361 (unopposed,
  typed elected-officials table only). No votes exist.
- **Shelby** — one-page certification only; no result tables in the file.

## Unknown-race rows — RESOLVED by roster matching (post-transcription pass)
Ten of the eleven label-less race sets were resolved by matching candidates to
official rosters / press coverage (Municipal League directories, local papers,
city sites); the assignments and corrections are documented in each city's
.notes.md under "Post-transcription roster resolution":
- Boyle: Ray+Taylor = Mayor; Kimbell W1, Peeples W2 (def. Harrison), Evans W3,
  Flakes W4, Rogers W5. (Press prints Ray 100 vs the recap's 98 — recap kept.)
- Cruger: all five = the 5-seat at-large alderman board; cursive "Brandsson"
  corrected to Granderson per the official roster.
- Eupora: the three rows are the Ward 4 alderman race.
- Weir: Bunkelman vs Meador = Mayor of Weir.
- Smithville: Goodwin = Mayor (unopposed); other 8 = at-large aldermen. Note: press
  prints Cooley 93 vs transcribed 64 — the top five are unchanged either way; the
  recap's own figures kept.
- Shaw: Boone+Perry = Mayor (Perry-Watkins won); the other six = the 5-seat alderman
  board (per MML: Franklin, McGee, Trotter, Shaw, Carter). Shaw's single Write In
  row (4 votes) and ALL FOUR of Marks's write-in rows (33 votes spanning all wards)
  remain UNRESOLVED — they are citywide write-ins whose race the sources never state
  (5 rows held out, in cache/2025vision/held_out_unknown_race_rows.csv).
- Lexington: Washington = Mayor (winner per press); Sumner and Cooper = the at-large
  alderman race (Cooper holds the seat); single-ward candidates = their ward races.
- Rolling Fork: Walker won the mayor race vs White and A.H. Williams; ward aldermen
  Stewart W1, Whiteside W2, Sias W3, Undray Williams W4; Carolyn Washington at-large —
  the city's own roster matches every inferred grouping.
- Utica: Green vs Williams = Mayor (Williams won by ~20 votes; his printed total 116
  vs ward-cell sum 118 is a source-internal slip, documented); Ross = at-large;
  Robinson W1, Walker W2, Green W3 (name truncated in source, roster-corrected),
  Broome W4. The runner-up's handwritten first name was ambiguous — the external
  spelling "Aerrione" adopted, noted.
- Jackson: the cropped race was Marques T. Jackson's independent challenge to
  Councilman Kenneth Stokes in Ward 3 (press: 2,451–665 vs our TOTAL 666) ->
  Jackson - Councilmember Ward Three.

## Partial-source cities (data present but incomplete)
- Columbus — fax missing SEMS pages 3 and 5: only University and William Washington
  Terrace precinct columns survive (mayor, Ward 1, Ward 5 races); other wards are on
  the missing pages.
- Mize — fax pages 1-2 missing; only Mayor and Alderman Ward One transcribable.
- Vicksburg — 2-page fax ends after Alderman Ward Two; later wards (if any) absent.
- Pass Christian — file covers only Alderman Wards 1-2 (its table header says
  "Primary Election" — template quirk; content is the June 3 general).

## Convention points used in the merge (flag if you disagree)
- Totals-only reports (no per-precinct breakdown anywhere): rows carry precinct
  `(Citywide Total)` — Pelahatchie, Polkville, Pace, Summit, Taylor, Snow Lake
  Shores, Smithville, Shaw, Shuqualak, Sledge, Prentiss, Renova, Sandersville,
  Friars Point, Crystal Springs, Ecru, Algoma, Crowder, Richland, Hickory Flat,
  Beaumont, Bolton, Lumberton (mayor/at-large rows).
- Absentee/affidavit votes are HARMONIZED: wherever a report prints method
  columns (ABS/AFD, or absentee/affidavit sub-boxes), those votes are emitted as
  their own countywide/special precinct rows, precinct = `(Absentee)` / `(Affidavit)`
  (zero cells omitted), so each candidate's transcribed sum equals the printed
  Total. Applied to Waynesboro (relabeled) and Clarksdale (its four precinct
  groups' Box A-2 rows kept as precincts; the pooled Absentee/Affidavit values
  added as `(Absentee)`/`(Affidavit)` rows per candidate — e.g. Paden 78 + 3,
  completing 1,488 to the printed 1,569; all 14 values documented in
  clarksdale.notes.md). Richland's rows already carry printed totals including its
  absentee/election-day split (split preserved in notes).
- Write-in candidates kept as printed rows when the report prints a number for them.
- Handwritten "Total" columns are never emitted as data rows; they were used for
  reconciliation. Where printed totals are absent, per-city notes document what
  cross-check was used instead (percentage columns, certification text, or
  nothing — flagged in the notes).
- Source-internal contradictions preserved as printed (documented): Moorhead (Dexter
  Pernell ward cells sum 95 vs printed total 79), Starkville (Spruill's Ward 4 cell
  blank; printed total 1,833 with % support), Hattiesburg (Ward 2 vendor total 90 vs
  cells summing 133), Webb (ward-race votes exceed the same column's mayoral total),
  Utica (Calvin Williams 116 total vs 118 cells), Sumrall (wards 2-4 votes print in
  the Ward 1 column; transcribed as printed), Collins (same quirk), New Hebron
  (transcribed 74/35, contradicting one triage reading — proven by the printed
  percentage column's implied denominator).
- Oakland: the loose handwritten unlabeled numbers beside its printed alderman rows
  match nothing and were excluded.
- Coin-toss ties (Anguilla 199-199, Pelahatchie 34-34, Sandersville, Sandersville
  61-61) and Polkville's five-winner marks: winner column left empty per the sibling
  files' convention; ties documented in notes.
- Party spellings normalized to `Independent` / `D` / `R` (printed
  Democrat/Republican/Dem/Dem./Rep/Rep. folded in); "Nonpartisan" kept as printed;
  Forest's measure rows carry For/Against in the party field.

## Counties
No county is printed in most municipal reports; city→county came from
`cache/2025vision/city_county_map.md` (external mapping) with document evidence
overriding it. Crowder's own poll page says Quitman (its straddling Coahoma half is
not part of this report). Hattiesburg's vendor report splits its boxes by county
suffix — its rows are split into the Forrest (32) and Lamar (7) files accordingly.
Maben kept as Oktibbeha and Wesson as Copiah per the map (each straddles another
county); Crenshaw kept as Panola (straddles Panola/Quitman). Flag if any are wrong.

## Held-out write-in rows — zoom re-read findings (post-merge)
Re-examining the full Marks table at high resolution confirms the write-in row
cannot be attributed from the source: the clerk's grid prints race labels only on
the Stanley Lang-Mayor and Timmy Jamison-At Large rows, plus one "Alderpersons"
label spanning the six ward-candidate rows; the bare "Write-in" row (W1 6, W2 1,
W3 5, W4 21; Total 33) spans all four wards, so it is a Mayor-or-at-large write-in
line — ward races only draw votes in their own ward. The printed totals EXCLUDE
the write-in line entirely (Lang 262 = 48+38+81+95; Jamison 243 = 44+36+72+91,
both exact), so reconciliation cannot attribute it, and the clerk's Percentage
column matches no consistent denominator (262/23.80% ≈ 1,101 vs the 842 vote sum)
— unusable as a resolver. Same situation for Shaw's single Write In row (4 votes).
Attribution would require the town clerks' write-in candidate affidavits or
certified Statements of Canvas (Marks town hall / Quitman County circuit clerk;
Shaw city hall / Bolivar County circuit clerk) or the SoS/DDHQ race-level detail
(agent-blocked). Impact of withholding: 33 of ~842 counted votes in Marks and 4 in
Shaw; no outcome changes under either attribution. Findings mirrored in the
per-city notes (git-ignored cache/2025vision/extraction/{marks,shaw}.notes.md).
