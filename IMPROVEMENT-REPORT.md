# Improvement report: Artificial Intelligence and the Labour Market in Japan

| | |
|---|---|
| Study | Artificial Intelligence and the Labour Market in Japan |
| Authors | OECD, 2025 |
| Version used | OECD Publishing, 2025, https://doi.org/10.1787/b825563e-en |
| Census score before | 3 of 6: as in the census |
| Census score after | 4 of 6: the chain runs from the survey agency's posted tables and the main number misses; marks "not blind", "the main number is not printed in a table or figure" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.22 dollars at API list prices: 2.38 for the searches, the code and its checks and 2.84 for the second check and this repository |

## 1. Summary
The report's headline share of AI users who say AI improved their job performance or working conditions (35.8 percent) is not
printed in any table or figure, and no code was published. This improvement computes it from the tables of every question that
the Japan Institute for Labour Policy and Training (JILPT) posted for the 2024 survey the report rests on. The plain mean of the
five posted shares is 43.0 percent, so the main number misses under the census project's rule; the side number (8.4 percent of
workers use AI at work) matches.

## 2. What the authors published
The report (OECD, 2025) prints the results and describes the survey. It names JILPT's 2024 worker survey on the introduction of
AI into the workplace (a web survey of 22,000 employees, May to June 2024) as its source. JILPT posted the survey report (Research
Series No. 256) with tables of every question, by sex, age, education, industry and other rows. The report's author sat on the
survey's study group (JILPT main volume, page 8), so these posted tables count as the authors' data. The survey's microdata are not
posted; they were not used. Searched on 29 December 2026: GitHub (two searches, no repository), DataCite (no record).

## 3. What was improved
`code/run_all.py` reads, by PDF page and row label, the all-respondent, male and female rows of the five tables that carry the
report's five indicators (job performance, enjoyment of the job, mental health and well-being, safety and physical health,
fairness of management), the count of AI users and the number of respondents. It computes the plain mean of the five shares
"improved" (improved a lot plus improved somewhat), the diagnostics named before the run, and the share of AI users among all
respondents. `test/` holds the printed targets, the test against a hand-typed file and the planted errors.

## 4. How it was checked
- Before the run, the form, the match rule (within 4 percent, same direction, and rounding to the printed digits) and the
  diagnostics were fixed in writing. The build was not blind: the census score had already found the mean of the five posted
  shares and its relation to the printed number, and the builder knew this before fixing the form.
- Main number: 43.01 percent against 35.8 printed. Outside the 4 percent band: a miss.
- Side number: 1,854 AI users among 22,000 respondents, 8.43 percent against 8.4 printed: a match.
- Same form for male and female AI users: 42.97 and 43.07 percent; the report prints 43.0 and 43.1. Both match.
- Diagnostics (they do not decide): the sum of the four shares other than enjoyment, divided by five, is 35.81 percent (35.75 for
  men, 35.91 for women; the last two were computed after the result). Weighting the five shares by each table's n gives 43.01 (all
  five tables have the same base). Improved a lot only: 10.72. Don't know left out of the base: 44.61.
- The project lead ruled on 29 December 2026 that the level stays at 4. The four-over-five form gives the main number, 35.8, but
  it does not give the report's own 43.0 and 43.1 percent for men and women, which the plain mean of the five gives. So it does not
  count as a form that gives every printed main number, and the level does not rise.
- 71 checks on the readings pass: in every row the answers sum to n, the "improved, total" column equals its two parts, and each
  printed percent equals count over n. The base of the five tables equals the count of AI users.
- The readings equal a file typed by hand from the PDF (34 lines), and the means equal a recomputation from that file.
- Nine planted errors (a wrong page, one indicator dropped, the male row in place of the total, a typing slip of 0.1, four shares
  summed and divided by five, don't know left out of the base, improved a lot only, another base, enjoyment read from a
  neighbouring question) each make a check or the test fail. The last three were added at the second check.
- The test has two parts. The first needs no hand-typed file: it checks that the five frozen tables were read and recomputes
  the three means from the values read. It was added at the second check, because three planted errors (four shares over five,
  one indicator dropped, a wrong table) were caught only by the hand-typed file, which is not in this repository.
- A second check by a new agent computed the frozen form on its own from the posted tables before reading this code: 43.010,
  42.969 and 43.073 percent for all, male and female AI users, and 8.427 percent for the side number, equal to the values here.
  The printed means of the same measure by age (50.8, 41.4 and 33.9 percent) also follow the frozen form (50.75, 41.39, 33.87),
  not the four-over-five diagnostic (42.4, 33.9, 28.7).
- A run from a clean copy gave identical output files.

## 5. What it does not do
It does not use the survey's microdata, so it does not rebuild the report's regressions, sector comparisons or comparisons with
the OECD's 2022 surveys. It does not say which computation produced the printed 35.8 percent: the arithmetic above is reported
as arithmetic.

## 6. Choices the paper does not state
Which survey questions carry the five indicators (the posted questions that bear their names), what counts as "improved" (both
improvement answers, as in the report's Figure 2.1), the base (all AI users who answered, don't know included, as in the posted
percents), and no weights (a quota sample; the tables print none). Details in `out/choices.tsv`.

## 7. How to get the data
JILPT posts the tables of every question as a free PDF: https://www.jil.go.jp/institute/research/2025/documents/0256_03.pdf
(10.7 MB, downloaded by script, no sign-in). The microdata are available from JILPT's data archive on application; not obtained.
The repository holds no data.

## 8. How to run it
From the folder `improved/`, with Python 3.11 and PyMuPDF 1.27.2, and the tables PDF `0256_03.pdf` in `inputs/`:
`python3 code/run_all.py inputs`, then `python3 test/test_readings.py` (its second part needs the hand-typed file described in
`improved/README.md`) and `python3 test/plant_errors.py inputs`.

## 9. Files
`improved/code/` (the script and its settings), `improved/test/` (targets, the test, the planted errors), `improved/out/`
(results, checks, choices, planted errors), `improved/log/frozen.txt` (the form fixed before the run, with its clock),
`improved/inputs/SOURCES.tsv` (address, size and sha256 of the posted PDFs, which are not included), `improved/README.md`.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
