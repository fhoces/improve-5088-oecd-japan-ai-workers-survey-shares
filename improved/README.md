# Improvement: Artificial Intelligence and the Labour Market in Japan (OECD, 2025)

This folder rebuilds the main number of the OECD report "Artificial Intelligence and the Labour Market in Japan" (2025,
https://doi.org/10.1787/b825563e-en) from the tables that the Japan Institute for Labour Policy and Training (JILPT) posted for
its 2024 web survey of 22,000 employees. The report rests on that survey. The full account is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Result: the plain mean of the five posted shares of AI users who report an improvement is 43.0 percent. The report prints 35.8
percent. Under the match rule of the census project, fixed before the run, this is a miss. The side number, the share of all respondents who use AI at work, is 8.4 percent, as
printed.

## Get the data

The repository holds no data. Download the tables of every question of JILPT Research Series No. 256 (10.7 MB):
https://www.jil.go.jp/institute/research/2025/documents/0256_03.pdf
Put it in a folder of your own (for example `inputs/`). Its sha256 on 29 December 2026 was
5a6d9c78efd1f2ec6f130c774233983e1e78ce5e6ac4820b8fea2bee1a580a99.

## Run

Python 3.11 with PyMuPDF (`pip install pymupdf`; tested with 1.27.2).

    python3 code/run_all.py inputs
    python3 test/test_readings.py
    python3 test/plant_errors.py inputs

`run_all.py` reads the rows it needs by PDF page and row label, checks each row (answers sum to n, printed percents equal
count / n), and writes `out/results.tsv`, `out/checks.txt` and `out/readings.tsv` (the values read; keep it private).
Printed targets of the report are in `test/targets.tsv`.

## The hand-typed test

`test/test_readings.py` first checks, with no file of yours, that the five tables of the frozen note were read and that the
means in `out/results.tsv` follow from the counts read. Its second part compares what the script read with a file you type
yourself from the PDF, `test/hand_values.tsv`
(not included: it would repeat the authors' tables). One line per row, tab separated: PDF page, row (`total`, `male` or
`female`), kind (`count` or `pct`), then the row's numbers separated by spaces, `-` for a dash, no thousands separators.
Type these rows: pages 170, 192, 194, 196 and 198, rows total, male and female (nine numbers each, from n to the
"worsened, total" column); page 83, row total (nine numbers); page 3, row total (four numbers). Lines starting with `#` are
skipped. The test also recomputes the means from your typed counts and compares them with `out/results.tsv`.
`test/plant_errors.py` plants nine errors in a temporary copy (a wrong page, one indicator dropped, the male row in place of
the total, a typing slip, a wrong aggregation, two wrong bases, improved a lot only, a neighbouring question for enjoyment)
and shows that a check or the test fails for each. Without the hand-typed file the typing slip is skipped.
