# Improvement of "Artificial Intelligence and the Labour Market in Japan" (OECD, 2025)

OECD Publishing, Paris, 2025, https://doi.org/10.1787/b825563e-en.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code,
written by the census project, that computes the report's headline share of AI users who say AI improved their job
performance or working conditions from the survey tables posted by the Japan Institute for Labour Policy and Training
(JILPT). Everything is in `improved/`. It holds none of the authors' materials and no input data.

Result: the plain mean of the five posted shares "improved" is 43.0 percent, against 35.8 percent printed in the report (a
miss under the match rule fixed before the run). The same computation gives 43.0 and 43.1 percent for male and female AI
users, as printed, and the share of respondents who use AI at work is 8.4 percent, as printed.

## Where to get the original materials

- **The report**: https://doi.org/10.1787/b825563e-en (free on the OECD's site). No code or data were published with it.
- **JILPT tables of every question** (Research Series No. 256, free, no sign-in, 10.7 MB):
  https://www.jil.go.jp/institute/research/2025/documents/0256_03.pdf. sha256 on 29 December 2026:
  5a6d9c78efd1f2ec6f130c774233983e1e78ce5e6ac4820b8fea2bee1a580a99.
- **JILPT main volume** (for the sample only): https://www.jil.go.jp/institute/research/2025/documents/0256.pdf.
- **Survey microdata**: not posted; not used.

## Running

Python 3.11 with PyMuPDF (`pip install pymupdf`; tested with 1.27.2). From `improved/`, with `0256_03.pdf` in `inputs/`:

    python3 code/run_all.py inputs        # readings, 71 checks, results in out/
    python3 test/test_readings.py         # part 1 needs no file of yours; part 2 needs a hand-typed file
    python3 test/plant_errors.py inputs   # nine planted errors, each must be caught

The hand-typed file for the second part of the test is described in `improved/README.md`.
