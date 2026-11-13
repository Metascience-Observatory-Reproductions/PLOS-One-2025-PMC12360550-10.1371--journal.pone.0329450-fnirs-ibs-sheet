"""Regenerate 47 cells of the IBS sheet of PMC12360550 from MATLAB's default random stream.

Paper: "Interpersonal brain synchronization during sensorimotor synchronization in people with
different aerobic fitness levels: A fNIRS-based hyperscanning study", PLOS One 2025, e0329450.
https://doi.org/10.1371/journal.pone.0329450

The paper's S1 File (pone.0329450.s001.xlsx, sheet "IBS", transcribed in
PMC12360550-fnirs-ibs-sheet.csv) holds one row per dyad and one column per fNIRS channel.
Three rows of 15 channels (CH2-CH16) are one contiguous stretch of the stream
np.random.RandomState(5489).random_sample() (MATLAB: rng('default'); rand):

    draws   0- 74   not found in the workbook
    draws  75- 89   1500 ms, control group, dyad 21 (row 74, Y74:AM74)
    draws  90-104   1500 ms, control group, dyad 22 (row 75, Y75:AM75)
    draws 105-119   1500 ms, experimental group, dyad 12 (row 65, D65:R65)

Each value is  round(-0.05 + 0.1 * u, dp) / 1.00234   with dp = 8 (rows 74, 75) or 15 (row 65).
In the 1500 ms experimental block CH1 (C65) and CH17 (S65) are copies of CH2 and CH4 rounded to
9 decimals; those two cells are regenerated as round(CH2, 9) and round(CH4, 9).

A cell counts as reproduced when it equals the generated value at the printed precision: the
generated number, written with 15 significant digits (the precision the workbook stores), is the
published text; or, in a rounding-boundary case, the two differ by no more than half a unit of
the last printed digit plus one step of the double-precision number.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCALE = 1.00234

# (group, dyad, sheet row, first column index (A=1), first stream position, decimals kept)
BLOCKS = [
    ("control", 21, 74, 25, 75, 8),       # Y74:AM74
    ("control", 22, 75, 25, 90, 8),       # Y75:AM75
    ("experimental", 12, 65, 4, 105, 15),  # D65:R65
]


def col_letters(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


rows = list(csv.reader(open(HERE / "PMC12360550-fnirs-ibs-sheet.csv", encoding="utf-8")))


def cell_text(row, col):
    return rows[row - 1][col - 1]


def header(row_start, col):   # channel label of a column
    return rows[0][col - 1]


stream = np.random.RandomState(5489).random_sample(120)   # np.random.random_sample; MATLAB rand

cells = []   # (ref, group, dyad, channel, position, kind, generated)
gen_by_ref = {}
for group, dyad, row, c0, pos, dp in BLOCKS:
    u = stream[pos:pos + 15]
    g = np.round(-0.05 + 0.1 * u, dp)        # the value after the decimal rounding
    v = g / SCALE
    for i in range(15):
        ref = f"{col_letters(c0 + i)}{row}"
        gen_by_ref[ref] = float(v[i])
        cells.append((ref, row, c0 + i, group, dyad, header(1, c0 + i), pos + i, "generated", float(v[i])))
# C65 and S65: CH1 and CH17 of the 1500 ms experimental block hold CH2 and CH4, rounded to 9 decimals
for ref, col, src, pos, ch in (("C65", 3, "D65", 105, "CH1"), ("S65", 19, "F65", 107, "CH17")):
    # stream position: the draw behind the copied cell (D65 is draw 105, F65 is draw 107)
    cells.append((ref, 65, col, "experimental", 12, ch, pos, "copy", float(np.round(gen_by_ref[src], 9))))

out, n_exact, n_ok = [], 0, 0
for ref, row, col, group, dyad, ch, pos, kind, gen in cells:
    text = cell_text(row, col)
    pub = float(text)
    exact = f"{gen:.15g}" == text
    e = int(np.floor(np.log10(abs(pub))))
    ok = exact or abs(pub - gen) <= 0.5 * 10.0 ** (e - 14) + np.spacing(abs(gen))
    n_exact += exact
    n_ok += ok
    d = pub - gen
    out.append({"sheet_cell": ref, "group": group, "condition_ms": 1500, "dyad": dyad, "channel": ch,
                "stream_position": pos, "kind": kind, "published": text, "generated": repr(gen),
                "diff": "0" if d == 0 else f"{d:.2e}"})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for group, dyad, row, c0, pos, dp in BLOCKS:
    mine = [o for o in out if o["kind"] == "generated" and int(re.sub(r"[A-Z]+", "", o["sheet_cell"])) == row]
    print(f"row {row} ({group}, dyad {dyad}), draws {pos}-{pos + 14}, {dp} decimals: {len(mine)} cells")
print(f"{n_exact} of {len(cells)} cells identical to 15 significant digits; "
      f"{n_ok - n_exact} more within half a printed unit plus one double-precision step")
print(f"{n_ok} of {len(cells)} cells reproduced at the printed precision.")
sys.exit(0 if n_ok == len(cells) else 1)
