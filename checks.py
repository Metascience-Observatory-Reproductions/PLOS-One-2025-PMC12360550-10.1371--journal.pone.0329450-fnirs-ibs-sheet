"""Consistency checks on the S1 File of PMC12360550 that need no generator, plus a search of the
workbook for further cells from the same stream. Prints numbered observations; needs numpy and scipy.

Run:  python checks.py
"""

import csv
import itertools
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
SCALE = 1.00234


def grid(name):
    out = []
    for r in csv.reader(open(HERE / name, encoding="utf-8")):
        row = []
        for x in r:
            try:
                row.append(float(x))
            except ValueError:
                row.append(np.nan if x == "" else x)
        out.append(row)
    return out


IBS = grid("PMC12360550-fnirs-ibs-sheet.csv")
BEH = grid("behavioral_data.csv")
BAS = grid("basic_information.csv")


def col_letters(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def block(r0, c0, n):
    """n dyads x 17 channels of the IBS sheet, starting at row r0 and column c0 (A=1)."""
    return np.array([[IBS[r0 - 1 + i][c0 - 1 + j] if c0 - 1 + j < len(IBS[r0 - 1 + i]) else np.nan
                      for j in range(17)] for i in range(n)], float)


SECTIONS = {500: 2, 1000: 28, 1500: 54}
DATA = {(ms, g): block(r0, c0, n) for ms, r0 in SECTIONS.items()
        for g, c0, n in (("E", 3, 23), ("C", 24, 22))}   # E = experimental (23 dyads), C = control (22)

print("== 1. Rounding pattern of the three stream rows")
print("Multiplying a published value by 1.00234 gives a number with at most 8 decimals in rows 74 and 75:")
cells = [(r, c, v) for r, row in enumerate(IBS, 1) for c, v in enumerate(row, 1)
         if isinstance(v, float) and abs(v) >= 1e-3 and r >= 2]
short = [(r, c) for r, c, v in cells if abs(round(v * SCALE, 8) - v * SCALE) < 2e-15]
print(f"  {len(short)} of {len(cells)} IBS cells with |value| >= 0.001 have that property: all of "
      f"{col_letters(min(c for r, c in short))}-{col_letters(max(c for r, c in short))} in rows {sorted({r for r, c in short})}")
print("  Row 65 (D65:R65) has no such short expansion; its values times 1.00234 agree with 15-decimal numbers instead.")

print("\n== 2. Other cells of the workbook from the same stream")
stream = np.random.RandomState(5489).random_sample(1000)
hits = []
for name, sheet in (("IBS", IBS), ("Behavioral data", BEH), ("Basic information", BAS)):
    for r, row in enumerate(sheet, 1):
        for c, v in enumerate(row, 1):
            if isinstance(v, float) and not np.isnan(v):
                for scale in (SCALE, 1.0):
                    u = (v * scale + 0.05) / 0.1
                    j = np.nonzero(np.abs(stream - u) < 6e-8)[0]
                    if abs(v * scale) <= 0.05 and len(j):
                        hits.append((name, f"{col_letters(c)}{r}", int(j[0])))
rows_hit = sorted({int("".join(ch for ch in h[1] if ch.isdigit())) for h in hits})
print(f"  Cells within 6e-8 (in draw units) of one of the first 1000 draws of seed 5489, under "
      f"value = -0.05 + 0.1u, with or without the factor 1.00234: {len(hits)}")
print(f"  sheets: {sorted({h[0] for h in hits})}; rows: {rows_hit}; draws: {min(h[2] for h in hits)}-{max(h[2] for h in hits)}")
print("  (47 cells = the 45 cells of replay.py's blocks plus C65 and S65; no cell outside rows 65, 74, 75,")
print("   and none among draws 0-74 or 120-999.)")

print("\n== 3. Duplicated columns in the IBS sheet")
dups = []
for (ms, g), a in DATA.items():
    for i, j in itertools.combinations(range(17), 2):
        d = np.nanmax(np.abs(a[:, i] - a[:, j]))
        if d < 1e-8:
            dups.append((ms, g, i + 1, j + 1, d))
for ms, g, i, j, d in dups:
    print(f"  {ms} ms, group {g}: CH{i} and CH{j} agree in all rows (largest difference {d:.1e})")
E1500 = DATA[(1500, "E")]
print(f"  1500 ms experimental block: CH1 equals CH2 rounded to 9 decimals in "
      f"{int(np.sum(np.abs(np.round(E1500[:, 1], 9) - E1500[:, 0]) < 1e-12))} of 23 dyads; "
      f"CH17 equals CH4 rounded to 9 decimals in {int(np.sum(np.abs(np.round(E1500[:, 3], 9) - E1500[:, 16]) < 1e-12))} of 23.")
print(f"  Other blocks: {len([d for d in dups if (d[0], d[1]) != (1500, 'E')])} duplicated column pairs.")

print("\n== 4. One-sample t-tests reported in the paper, recomputed from the sheet")
REPORTED = [(500, "E", 2, 3.740, 22), (500, "C", 17, 2.404, 21), (1000, "E", 2, 6.068, 22), (1000, "E", 3, 2.537, 22),
            (1000, "C", 3, 2.849, 21), (1000, "C", 13, 2.832, 21), (1500, "E", 2, 4.706, 22), (1500, "C", 17, 2.335, 21)]
for ms, g, ch, t_rep, df in REPORTED:
    t = stats.ttest_1samp(DATA[(ms, g)], 0, axis=0, nan_policy="omit")[0]
    same = abs(t[ch - 1] - t_rep) < 0.0015
    other = [k + 1 for k in range(17) if abs(t[k] - t_rep) < 0.0015 and k + 1 != ch]
    print(f"  {ms} ms {'experimental' if g == 'E' else 'control'} CH{ch}: reported t({df}) = {t_rep}; "
          f"sheet CH{ch} gives {t[ch - 1]:.3f}" + ("" if same else "; the sheet's " + ", ".join(f"CH{k}" for k in other) + " gives the reported value" if other else ""))

print("\n== 5. Effect of the stream cells on two of those statistics")
col = E1500[:, 1]
print(f"  1500 ms experimental CH2 (D54:D76), t = {stats.ttest_1samp(col, 0)[0]:.3f} (n=23); "
      f"without dyad 12 (D65): t = {stats.ttest_1samp(np.delete(col, 11), 0)[0]:.3f} (n=22)")
C1500 = DATA[(1500, "C")][:, 15]
print(f"  1500 ms control, sheet CH16 (AM54:AM75), t = {stats.ttest_1samp(C1500, 0)[0]:.3f}, "
      f"p = {stats.ttest_1samp(C1500, 0)[1]:.3f} (n=22); without dyads 21 and 22: "
      f"t = {stats.ttest_1samp(C1500[:20], 0)[0]:.3f}, p = {stats.ttest_1samp(C1500[:20], 0)[1]:.3f} (n=20)")

print("\n== 6. Group x condition summary of CH2 (paper: 'F(1, 43) = 22.049', means 0.05, 0.07, 0.05 / -0.05, -0.00, 0.00)")
Em = np.column_stack([DATA[(ms, "E")][:, 1] for ms in (500, 1000, 1500)])
Cm = np.column_stack([DATA[(ms, "C")][:, 1] for ms in (500, 1000, 1500)])
t, p = stats.ttest_ind(Em.mean(1), Cm.mean(1))
print(f"  group main effect (t-test on each dyad's mean over the three conditions, F = t^2): F(1, 43) = {t ** 2:.3f}, p = {p:.1e}")
print("  experimental mean ± SD per condition: " + ", ".join(f"{m:.3f} ± {s:.3f}" for m, s in zip(Em.mean(0), Em.std(0, ddof=1))))
print("  control mean ± SD per condition:      " + ", ".join(f"{m:.3f} ± {s:.3f}" for m, s in zip(Cm.mean(0), Cm.std(0, ddof=1))))

print("\n== 7. IBS (experimental CH2) against behaviour, Pearson r, rows matched by position")
for name, r0 in (("MA", 31), ("ITIV", 85)):
    for ms, ce in ((500, 1), (1000, 4), (1500, 7)):
        y = np.array([float(BEH[r0 - 1 + i][ce - 1]) for i in range(23)])
        r, p = stats.pearsonr(DATA[(ms, "E")][:, 1], y)
        print(f"  {name} {ms} ms: r = {r:.3f}, p = {p:.4f}")
print("  paper: MA 1000 ms -0.682, 1500 ms -0.697; ITIV 500 ms -0.472, 1000 ms -0.692, 1500 ms -0.704")

print("\n== 8. Participant table ('Basic information of participan')")
E_ = np.array([r[:5] for r in BAS[2:] if not np.isnan(r[0])], float)
C_ = np.array([r[9:14] for r in BAS[2:] if not np.isnan(r[9])], float)
print(f"  rows: {len(E_)} experimental, {len(C_)} control (the paper analyses 23 and 22 dyads)")
print(f"  1000 m time: {E_[:, 4].mean():.2f} ± {E_[:, 4].std(ddof=1):.2f} vs {C_[:, 4].mean():.2f} ± {C_[:, 4].std(ddof=1):.2f}; "
      f"t = {stats.ttest_ind(E_[:, 4], C_[:, 4])[0]:.3f}   (paper: 202.06 ± 11.03, 239.12 ± 13.02, t = -15.358)")
print(f"  age: {E_[:, 0].mean():.2f} ± {E_[:, 0].std(ddof=1):.2f} and {C_[:, 0].mean():.2f} ± {C_[:, 0].std(ddof=1):.2f}"
      "   (paper: 21.20 ± 1.98 and 20.32 ± 1.60)")

print("\n== 9. Size of the stream cells compared with the rest of the IBS sheet")
stream_cells = {(r, c) for r in (74, 75) for c in range(25, 40)} | {(65, c) for c in range(4, 19)}
mine = np.array([IBS[r - 1][c - 1] for r, c in sorted(stream_cells)], float)
rest = np.array([v for r, row in enumerate(IBS, 1) for c, v in enumerate(row, 1)
                 if r >= 2 and isinstance(v, float) and not np.isnan(v) and (r, c) not in stream_cells and c not in (1, 2)], float)
print(f"  the 45 stream cells: largest |value| = {np.abs(mine).max():.4f}, SD = {mine.std(ddof=1):.4f}")
print(f"  the other {len(rest)} numeric IBS cells: largest |value| = {np.abs(rest).max():.4f}, SD = {rest.std(ddof=1):.4f}; "
      f"{100 * np.mean(np.abs(rest) < 0.05):.0f}% have |value| < 0.05")
