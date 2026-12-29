"""Plant errors in a temporary copy of the code and show that the checks or the test catch each one.

Usage: python3 test/plant_errors.py <inputs folder> [hand file]
Writes out/planted.txt. Without the hand-typed file (see README.md) the reading-slip plant is skipped; every other plant runs.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
inputs = os.path.abspath(sys.argv[1])
hand = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(ROOT, "test", "hand_values.tsv")


def settings_edit(f):
    def apply(d):
        p = os.path.join(d, "code", "settings.json")
        s = json.load(open(p, encoding="utf-8"))
        f(s)
        json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return apply


def code_edit(old, new):
    def apply(d):
        p = os.path.join(d, "code", "run_all.py")
        t = open(p, encoding="utf-8").read()
        assert t.count(old) == 1, f"plant target not found once: {old!r}"
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
    return apply


def wrong_page(s):
    for i in s["indicators"]:
        if i["question"] == "Q24_1":
            i["page"] = 190


PLANTS = [
    ("control: no error planted", lambda d: None, False),
    ("wrong page: job performance read from page 190 instead of 192", settings_edit(wrong_page), True),
    ("one indicator dropped: enjoyment left out (mean of four)",
     settings_edit(lambda s: s.__setitem__("indicators", [i for i in s["indicators"] if i["name"] != "enjoyment"])), True),
    ("male-only row in place of the total row, in the five indicator tables",
     code_edit('cnt, pct = read_row(doc, ind["page"], lab, ncol)',
               'cnt, pct = read_row(doc, ind["page"], S["rows"]["male"] if row == "total" else lab, ncol)'), True),
    ("reading slip: one hand-typed value differs by 0.1 (page 192, improved total percent)", "SLIP", True),
    ("improved a lot only, in place of both improvement answers (added at the second check)",
     code_edit('share[(row, ind["name"])] = 100 * c["improved_total"] / c["n"]',
               'share[(row, ind["name"])] = 100 * c["improved_a_lot"] / c["n"]'), True),
    ("another base: all 22,000 respondents, in place of the AI users of each table (added at the second check)",
     code_edit('share[(row, ind["name"])] = 100 * c["improved_total"] / c["n"]',
               'share[(row, ind["name"])] = 100 * c["improved_total"] / 22000.0'), True),
    ("wrong table: enjoyment read from Q23_4 (enthusiasm), page 172 (added at the second check)",
     settings_edit(lambda s: [i.update(question="Q23_4", page=172) for i in s["indicators"] if i["name"] == "enjoyment"]), True),
    ("wrong aggregation: four shares summed and divided by five",
     code_edit("return sum(src[(row, k)] for k in names) / len(names)",
               "return sum(src[(row, k)] for k in names if k != 'enjoyment') / 5"), True),
    ("wrong base: don't know left out of each share's base",
     code_edit('share[(row, ind["name"])] = 100 * c["improved_total"] / c["n"]',
               'share[(row, ind["name"])] = 100 * c["improved_total"] / (c["n"] - (c["dont_know"] or 0))'), True),
]

lines = []
all_ok = True
for name, plant, should_fail in PLANTS:
    d = tempfile.mkdtemp(prefix="plant5088_")
    try:
        shutil.copytree(os.path.join(ROOT, "code"), os.path.join(d, "code"))
        shutil.copytree(os.path.join(ROOT, "test"), os.path.join(d, "test"),
                        ignore=shutil.ignore_patterns("hand_values.tsv", "__pycache__"))
        hand_used = hand
        if plant == "SLIP" and not os.path.exists(hand):
            lines.append(f"skipped\t{name}\tneeds the hand-typed file")
            continue
        if plant == "SLIP":
            hand_used = os.path.join(d, "hand_slip.tsv")
            out_lines = []
            for ln in open(hand, encoding="utf-8").read().splitlines():
                p = ln.split("\t")
                if p[:3] == ["192", "total", "pct"]:  # the 'improved total' percent of job performance, off by 0.1
                    v = p[3].split()
                    v[7] = f"{float(v[7]) - 0.1:.1f}"
                    p[3] = " ".join(v)
                out_lines.append("\t".join(p))
            open(hand_used, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
        else:
            plant(d)
        run = subprocess.run([sys.executable, "-I", os.path.join(d, "code", "run_all.py"), inputs, "--out", os.path.join(d, "out")],
                             capture_output=True, text=True)
        caught_by = []
        if run.returncode != 0:
            caught_by.append("run checks (" + (run.stdout + run.stderr).strip().splitlines()[-1][:90] + ")")
        if os.path.exists(os.path.join(d, "out", "readings.tsv")):
            t = subprocess.run([sys.executable, "-I", os.path.join(d, "test", "test_readings.py"), os.path.join(d, "out"), hand_used],
                               capture_output=True, text=True)
            if t.returncode != 0:
                caught_by.append("test_readings (" + t.stdout.strip().splitlines()[1].strip()[:90] + ")")
        caught = bool(caught_by)
        ok = caught == should_fail
        all_ok &= ok
        lines.append(f"{'as expected' if ok else 'NOT AS EXPECTED'}\t{name}\t"
                     f"{'caught by: ' + '; '.join(caught_by) if caught else 'nothing failed'}")
    finally:
        shutil.rmtree(d)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "out", "planted.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all_ok else 1)
