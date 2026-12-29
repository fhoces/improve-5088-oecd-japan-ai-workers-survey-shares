"""Rebuild the main number of "Artificial Intelligence and the Labour Market in Japan" (OECD, 2025) from the
survey tables that the Japan Institute for Labour Policy and Training (JILPT) posted for its 2024 worker survey.

Usage:  python3 code/run_all.py <inputs folder> [--out OUT] [--settings S] [--targets T]

The inputs folder must hold the posted PDF of the tables of every question (JILPT Research Series No. 256,
file 0256_03.pdf). The script reads the needed rows by page and stub label, checks each row for internal
consistency, computes the frozen form (plain mean of the five shares "improved", all industries, AI users),
the diagnostics named in advance and the side number (share of all respondents who use AI at work), and writes
out/results.tsv, out/checks.txt and out/readings.tsv. Printed targets are read from test/targets.tsv; none is
written in this file.
"""
import argparse
import json
import os
import sys
import unicodedata
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def norm(s):
    return unicodedata.normalize("NFKC", s).replace("\u3000", " ").strip()


def to_num(tok):
    t = norm(tok)
    if t in ("-", "－", "−", "―"):
        return None
    return float(t.replace(",", ""))


def is_num(tok):
    t = norm(tok).replace(",", "")
    if t in ("-", "－", "−", "―"):
        return True
    try:
        float(t)
        return True
    except ValueError:
        return False


STUB_MAX_X = 160.0  # the stub (row labels) lies left of this; numbers right of it


def page_title(doc, page):
    return norm(doc[page - 1].get_text().split("\n")[0])


def read_row(doc, page, label, ncols):
    """Return (counts, pcts) of the row whose stub label is `label` on PDF page `page`.

    The count line is the numeric line just above or at the label; the percent line is the next numeric line."""
    words = doc[page - 1].get_text("words")
    labels = [w for w in words if w[0] < STUB_MAX_X and norm(w[4]) == label]
    if not labels:
        raise SystemExit(f"STOP: row label {label!r} not found on page {page}")
    lab = min(labels, key=lambda w: w[1])  # topmost occurrence
    nums = [w for w in words if w[0] >= STUB_MAX_X and is_num(w[4])]
    lines = {}
    for w in nums:
        lines.setdefault(round(w[1]), []).append(w)
    tops = sorted(lines)
    above = [t for t in tops if t <= lab[1] + 1]
    if not above:
        raise SystemExit(f"STOP: no numeric line at row {label!r}, page {page}")
    i = tops.index(above[-1])
    if i + 1 >= len(tops):
        raise SystemExit(f"STOP: no percent line under row {label!r}, page {page}")
    cnt = [to_num(w[4]) for w in sorted(lines[tops[i]], key=lambda w: w[0])]
    pct = [to_num(w[4]) for w in sorted(lines[tops[i + 1]], key=lambda w: w[0])]
    if len(cnt) != ncols or len(pct) != ncols:
        raise SystemExit(f"STOP: page {page}, row {label!r}: {len(cnt)} counts and {len(pct)} percents, expected {ncols}")
    return cnt, pct


def r1(x):
    return Decimal(repr(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def verdict(value, target):
    t = float(target)
    band = abs(value - t) <= 0.04 * abs(t) and (value > 0) == (t > 0)
    rounds = r1(value) == Decimal(target)
    return band, rounds, ("match" if band and rounds else "miss")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    ap.add_argument("--settings", default=os.path.join(HERE, "settings.json"))
    ap.add_argument("--targets", default=os.path.join(ROOT, "test", "targets.tsv"))
    a = ap.parse_args()

    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise SystemExit("STOP: PyMuPDF is needed (pip install pymupdf)")
    with open(a.settings, encoding="utf-8") as f:
        S = json.load(f)
    pdf = os.path.join(a.inputs, S["tables_pdf"])
    if not os.path.exists(pdf):
        raise SystemExit(f"STOP: {S['tables_pdf']} not found in the inputs folder. Get it from "
                         "https://www.jil.go.jp/institute/research/2025/documents/0256_03.pdf")
    doc = fitz.open(pdf)
    os.makedirs(a.out, exist_ok=True)
    checks, readings = [], []

    def check(name, x, y, ok, show=True):
        # show=False: the pair compared is the agency's posted counts or percents; out/checks.txt then gives the verdict
        # only, so that the output files do not repeat the posted tables value by value.
        checks.append((name, x if show else "", y if show else "", "passed" if ok else "FAILED"))

    def title_ok(page, q):
        t = page_title(doc, page)
        check(f"page {page} title starts with {q}", t[:len(q) + 1], q + " ", t.startswith(q + " "))

    ncol = len(S["indicator_columns"])
    share = {}   # (row, indicator) -> share improved, from counts
    posted = {}  # (row, indicator) -> posted percent improved
    extra = {}   # (row, indicator) -> dict of counts
    for ind in S["indicators"]:
        title_ok(ind["page"], ind["question"])
        for row, lab in S["rows"].items():
            cnt, pct = read_row(doc, ind["page"], lab, ncol)
            readings.append((ind["page"], ind["question"], row, "count", cnt))
            readings.append((ind["page"], ind["question"], row, "pct", pct))
            c = dict(zip(S["indicator_columns"], cnt))
            p = dict(zip(S["indicator_columns"], pct))
            tag = f"{ind['question']} {row}"
            check(f"{tag}: six answers sum to n", sum(c[k] or 0 for k in S["indicator_columns"][1:7]), c["n"],
                  sum(c[k] or 0 for k in S["indicator_columns"][1:7]) == c["n"], show=False)
            check(f"{tag}: improved a lot + somewhat = improved total", (c["improved_a_lot"] or 0) + (c["improved_somewhat"] or 0),
                  c["improved_total"], (c["improved_a_lot"] or 0) + (c["improved_somewhat"] or 0) == c["improved_total"], show=False)
            check(f"{tag}: worsened somewhat + a lot = worsened total", (c["worsened_somewhat"] or 0) + (c["worsened_a_lot"] or 0),
                  c["worsened_total"], (c["worsened_somewhat"] or 0) + (c["worsened_a_lot"] or 0) == c["worsened_total"], show=False)
            bad = [k for k in S["indicator_columns"][1:] if c[k] is not None
                   and abs(100 * c[k] / c["n"] - p[k]) > 0.0500001]
            check(f"{tag}: every posted percent = count / n (to 0.05)", "differs: " + ",".join(bad) if bad else "all agree",
                  "all agree", not bad)
            share[(row, ind["name"])] = 100 * c["improved_total"] / c["n"]
            posted[(row, ind["name"])] = p["improved_total"]
            extra[(row, ind["name"])] = c

    # base of the five indicator tables = AI users of Q13
    AU = S["ai_use"]
    title_ok(AU["page"], AU["question"])
    cnt, pct = read_row(doc, AU["page"], S["rows"][AU["row"]], AU["n_columns"])
    readings.append((AU["page"], AU["question"], AU["row"], "count", cnt))
    readings.append((AU["page"], AU["question"], AU["row"], "pct", pct))
    users = cnt[-1]
    check("Q13 total: posted percent of AI users = count / n (to 0.05)", round(100 * users / cnt[0], 3), pct[-1],
          abs(100 * users / cnt[0] - pct[-1]) <= 0.0500001, show=False)
    ns = {extra[("total", i["name"])]["n"] for i in S["indicators"]}
    check("n of the five indicator tables = AI users of Q13", sorted(ns), users, ns == {users}, show=False)

    AR = S["all_respondents"]
    title_ok(AR["page"], AR["question"])
    cnt3, pct3 = read_row(doc, AR["page"], S["rows"][AR["row"]], AR["n_columns"])
    readings.append((AR["page"], AR["question"], AR["row"], "count", cnt3))
    readings.append((AR["page"], AR["question"], AR["row"], "pct", pct3))
    N = cnt3[0]
    check("SQ01 total: male + female + no answer = n", sum(x or 0 for x in cnt3[1:]), N, sum(x or 0 for x in cnt3[1:]) == N, show=False)

    names = [i["name"] for i in S["indicators"]]

    def mean5(row, src=share):
        return sum(src[(row, k)] for k in names) / len(names)

    res = []  # (measure, role, value, how)
    res.append(("main_mean5_total", "main (frozen form)", mean5("total"),
                "plain mean of the five shares improved, all industries, AI users, from counts"))
    res.append(("side_ai_users_share", "side number", 100 * users / N, "AI users (Q13 total) / all respondents (SQ01 total)"))
    res.append(("mean5_male", "diagnostic D2", mean5("male"), "same form, male AI users"))
    res.append(("mean5_female", "diagnostic D2", mean5("female"), "same form, female AI users"))
    four = [k for k in names if k != S["excluded_from_D1"]]
    res.append(("D1_sum4_over5_total", "diagnostic D1", sum(share[("total", k)] for k in four) / 5,
                f"sum of the four shares other than {S['excluded_from_D1']}, divided by five"))
    for row in ("male", "female"):
        res.append((f"D1_sum4_over5_{row}", "diagnostic D1, added after the result", sum(share[(row, k)] for k in four) / 5,
                    f"as D1, {row} AI users"))
    w = {k: extra[("total", k)]["n"] for k in names}
    res.append(("D3_mean5_weighted_by_n_total", "diagnostic D3", sum(share[("total", k)] * w[k] for k in names) / sum(w.values()),
                "mean of the five shares weighted by each table's n (the tables print no other weight)"))
    res.append(("D4a_mean5_improved_a_lot_total", "diagnostic D4",
                sum(100 * extra[("total", k)]["improved_a_lot"] / extra[("total", k)]["n"] for k in names) / len(names),
                "plain mean, improved a lot only"))
    res.append(("D4b_mean5_excl_dont_know_total", "diagnostic D4",
                sum(100 * extra[("total", k)]["improved_total"] / (extra[("total", k)]["n"] - (extra[("total", k)]["dont_know"] or 0))
                    for k in names) / len(names), "plain mean, don't know left out of the base"))
    res.append(("X_mean5_posted_percents_total", "cross-check", mean5("total", posted), "plain mean of the five posted percents"))
    check("frozen form from counts = from posted percents (to 0.05)", round(res[0][2], 4), round(res[-1][2], 4),
          abs(res[0][2] - res[-1][2]) <= 0.05)

    targets = {}
    if os.path.exists(a.targets):
        with open(a.targets, encoding="utf-8") as f:
            next(f)
            for line in f:
                p = line.rstrip("\n").split("\t")
                targets[p[0]] = p[1]
    with open(os.path.join(a.out, "results.tsv"), "w", encoding="utf-8") as f:
        f.write("measure\trole\tvalue\tvalue_1dp\ttarget\twithin_4pct_same_direction\trounds_to_target\tverdict\thow\n")
        for m, role, v, how in res:
            if m in targets:
                band, rounds, verd = verdict(v, targets[m])
                f.write(f"{m}\t{role}\t{v:.6f}\t{r1(v)}\t{targets[m]}\t{band}\t{rounds}\t{verd}\t{how}\n")
            else:
                f.write(f"{m}\t{role}\t{v:.6f}\t{r1(v)}\t\t\t\t\t{how}\n")
    with open(os.path.join(a.out, "checks.txt"), "w", encoding="utf-8") as f:
        for name, x, y, ok in checks:
            f.write(f"{ok}\t{name}\t{x}\t{y}\n")
    with open(os.path.join(a.out, "readings.tsv"), "w", encoding="utf-8") as f:
        f.write("page\tquestion\trow\tkind\tvalues\n")
        for pg, q, row, kind, vals in readings:
            f.write(f"{pg}\t{q}\t{row}\t{kind}\t" + " ".join("-" if v is None else (f"{v:.1f}" if kind == "pct" else f"{v:.0f}")
                                                                for v in vals) + "\n")
    nfail = sum(1 for c in checks if c[3] != "passed")
    for m, role, v, how in res:
        print(f"{m:34s} {v:8.4f}  {('target ' + targets[m] + ' ' + verdict(v, targets[m])[2]) if m in targets else ''}")
    print(f"{len(checks)} checks, {nfail} failed")
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()
