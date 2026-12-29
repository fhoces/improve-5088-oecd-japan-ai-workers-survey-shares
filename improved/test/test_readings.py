"""Test the readings and the arithmetic of code/run_all.py against a small file typed by hand from the posted tables.

Usage: python3 test/test_readings.py [out folder] [hand file]

The hand file (test/hand_values.tsv) holds the authors' published values, so it is not in the public repository.
Type it yourself from the PDF pages named in README.md (format in the README); without it this test stops and says so.
It fails when (a) any value read from the PDF differs from the hand-typed one, (b) the set of pages and rows read differs
from the hand file (an indicator dropped or a page swapped), or (c) a mean in out/results.tsv differs from the mean
recomputed here from the hand-typed counts (a wrong aggregation, weight or base).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out")
hand = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "test", "hand_values.tsv")

# Part 1, needs no hand file (added at the second check): the five tables of the frozen note, and the means recomputed
# here from the counts that the run read (out/readings.tsv). It fails when an indicator is dropped or read from
# another question, or when the means in out/results.tsv do not follow from the counts (wrong aggregation or base).
FROZEN = {"Q24_1": 192, "Q24_2": 194, "Q24_3": 196, "Q24_4": 198, "Q23_3": 170}  # question -> PDF page, log/frozen.txt
rd = {}
with open(os.path.join(out, "readings.tsv"), encoding="utf-8") as f:
    next(f)
    for line in f:
        pg, q, row, kind, vals = line.rstrip("\n").split("\t")
        rd[(int(pg), q, row, kind)] = [None if v == "-" else float(v) for v in vals.split()]
res0 = {}
with open(os.path.join(out, "results.tsv"), encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.split("\t")
        res0[p[0]] = float(p[2])
fails0 = []
got = {(pg, q) for (pg, q, row, kind) in rd if q.startswith(("Q23", "Q24"))}
if got != set((pg, q) for q, pg in FROZEN.items()):
    fails0.append(f"indicator tables read {sorted(got)}, frozen {sorted((pg, q) for q, pg in FROZEN.items())}")
else:
    for row, m in [("total", "main_mean5_total"), ("male", "mean5_male"), ("female", "mean5_female")]:
        v = sum(100 * rd[(pg, q, row, "count")][7] / rd[(pg, q, row, "count")][0] for q, pg in FROZEN.items()) / 5
        if m not in res0 or abs(res0[m] - v) > 1e-6:
            fails0.append(f"{m}: results.tsv {res0.get(m)} against the mean of five recomputed from the readings {v:.6f}")
if fails0:
    print("FAILED")
    for x in fails0:
        print("  " + x)
    sys.exit(1)
print("passed (part 1): the five frozen tables were read; 3 means equal the recomputation from the readings")

if not os.path.exists(hand):
    print("SKIP part 2: no hand-typed file, so the readings are not compared with the tables (see README.md)")
    sys.exit(0)


def load(path, skip_header):
    d = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            p = line.rstrip("\n").split("\t")
            if skip_header and p[0] == "page":
                continue
            vals = [None if v == "-" else float(v) for v in p[-1].split()]
            d[(int(p[0]), p[-3] if len(p) == 5 else p[1], p[-2])] = vals
    return d


H = load(hand, False)
R = load(os.path.join(out, "readings.tsv"), True)
fails = []
if set(H) != set(R):
    fails.append(f"pages/rows read differ from the hand file: missing {sorted(set(H) - set(R))}, extra {sorted(set(R) - set(H))}")
for k in sorted(set(H) & set(R)):
    if H[k] != R[k]:
        fails.append(f"value slip at page {k[0]}, row {k[1]}, {k[2]}: read {R[k]}, typed {H[k]}")

# independent recomputation from the hand-typed counts
ind_pages = sorted({k[0] for k in H if k[1] == "male"})
res = {}
with open(os.path.join(out, "results.tsv"), encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.split("\t")
        res[p[0]] = float(p[2])


def mean5(row):
    return sum(100 * H[(pg, row, "count")][7] / H[(pg, row, "count")][0] for pg in ind_pages) / len(ind_pages)


ai_users = H[(83, "total", "count")][-1]
everyone = H[(3, "total", "count")][0]
for m, v in [("main_mean5_total", mean5("total")), ("mean5_male", mean5("male")), ("mean5_female", mean5("female")),
             ("side_ai_users_share", 100 * ai_users / everyone)]:
    if m not in res or abs(res[m] - v) > 1e-6:
        fails.append(f"{m}: results.tsv {res.get(m)} against hand recomputation {v:.6f}")
if len(ind_pages) != 5:
    fails.append(f"hand file names {len(ind_pages)} indicator pages, not 5")

if fails:
    print("FAILED")
    for x in fails:
        print("  " + x)
    sys.exit(1)
print(f"passed: {len(H)} hand-typed lines equal the readings; 4 measures equal the hand recomputation")
