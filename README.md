# Reproducing data in "Interpersonal brain synchronization during sensorimotor synchronization in people with different aerobic fitness levels: A fNIRS-based hyperscanning study" with a random number generator

**Summary**

- 47 cells of the supplementary data file's "IBS" sheet are reproduced exactly, in three rows of the 1500 ms block: 45 cells (CH2-CH16 of three dyads) and 2 rounded copies of them.
- The recipe is MATLAB's default random stream (Mersenne Twister, seed 5489): draws 75-119, each mapped to uniform(-0.05, 0.05), rounded to 8 or 15 decimals and divided by 1.00234.
- The paper presents the file as "Raw and processed data files" of 45 measured dyads and does not say any value was simulated or generated.
- Two rows are control-group dyads; row 65 holds CH2 of experimental dyad 12, the channel the paper reports as significant. The paper's t-tests, ANOVA and correlations are reproduced from the sheet with these cells included.

## Paper

Wang Z., Wang C., Wen S., Yuan H., Dai S., Cai J., Jiang L., Chen X., Gao X., Xu H. "Interpersonal brain synchronization during sensorimotor synchronization in people with different aerobic fitness levels: A fNIRS-based hyperscanning study." *PLOS One* 2025; 20(8): e0329450.
[doi:10.1371/journal.pone.0329450](https://doi.org/10.1371/journal.pone.0329450) · [Europe PMC](https://europepmc.org/article/PMC/PMC12360550).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are in the S1 File (`pone.0329450.s001.xlsx`), sheet "IBS", captioned "Raw and processed data files." The Data Availability statement says "All relevant data are within the manuscript and its Supporting Information files."

The Methods say "A total of 100 male college students were recruited from a university in Hunan, China", paired into 50 pairs, and "During the data analysis process, it was discovered that 5 pairs of participants had abnormal behavioral or neural data, and they were subsequently excluded from the analysis", leaving 23 experimental and 22 control dyads. fNIRS signals from 17 channels per participant were analysed with wavelet transform coherence; "We defined IBS as the task-related interpersonal brain synchronization enhancement (i.e., mean(block) – baseline)." The sheet has one row per dyad and one column per channel (CH1-CH17), for each group and for the three tapping intervals (500, 1000, 1500 ms). The only randomness the paper mentions is "The experimental trials were presented in a randomized order." (Procedures and tasks). `PMC12360550-fnirs-ibs-sheet.csv` is the sheet transcribed cell by cell (row i of the CSV is row i of the sheet); `behavioral_data.csv` and `basic_information.csv` are the other two sheets.

## Finding

Rows 74, 75 and 65 of the 1500 ms block are consecutive stretches of MATLAB's default stream, in MATLAB:

```matlab
rng('default');                                      % Mersenne Twister, seed 5489
rand(75, 1);                                         % draws 0-74: not found in the workbook
r74 = round((-0.05 + 0.1*rand(1,15))*1e8)  / 1e8  / 1.00234;   % Y74:AM74, control dyad 21
r75 = round((-0.05 + 0.1*rand(1,15))*1e8)  / 1e8  / 1.00234;   % Y75:AM75, control dyad 22
r65 = round((-0.05 + 0.1*rand(1,15))*1e15) / 1e15 / 1.00234;   % D65:R65, experimental dyad 12
```

- **Ranges.** Every value is uniform on [-0.05, 0.05) divided by 1.00234, so it lies between -0.0499 and 0.0499. In the rest of the sheet the SD is 0.073 and the largest value is 0.27.
- **Stream positions.** The three rows follow each other in the stream (draws 75-89, 90-104, 105-119), CH2 to CH16 of each. CH1 and CH17 of the control rows are not from the stream.
- **Rounding.** Rows 74 and 75 are rounded to 8 decimals before the division, row 65 to 15. Skipping the rounding leaves differences of up to 5e-9 in rows 74 and 75.
- **Copies.** In the 1500 ms experimental block, CH1 (C65) equals CH2 rounded to 9 decimals, and CH17 (S65) equals CH4 rounded to 9 decimals. This holds in all 23 dyads, so C65 and S65 follow from the generated cells.
- **Disclosure.** The paper does not say that these values were simulated, filled in or generated.

`python replay.py` (NumPy only) regenerates all cells, writes `compare.csv` and exits non-zero on any mismatch:

```
45 of 47 cells identical to 15 significant digits; 2 more within half a printed unit plus one double-precision step
47 of 47 cells reproduced at the printed precision.
```

The two others (I65, J65) are rounding-boundary cases: they differ from the double-precision quotient by one unit of the 15th printed digit (5e-18 and 5e-17), which is the size of the double's own resolution there. `octave --no-gui --quiet replay.m` (or MATLAB) gives `47 of 47 cells reproduced at the printed precision in MATLAB/Octave.`

## Published vs generated values

Five of the 15 channels of each row (all 47 cells are in `compare.csv`); generated values are shown to the 15 significant digits the workbook stores.

<table>
<tr><th>Block (1500 ms)</th><th></th><th>CH2</th><th>CH3</th><th>CH4</th><th>CH9</th><th>CH16</th></tr>
<tr><td rowspan="2">Control, dyad 21 (row 74, draws 75-89)</td><td>published</td><td>-0.0149665981603049</td><td>-0.0302696390446356</td><td>-0.0248334996109105</td><td>0.00850650477881757</td><td>0.006766326795299</td></tr>
<tr><td>generated</td><td>-0.0149665981603049</td><td>-0.0302696390446356</td><td>-0.0248334996109105</td><td>0.00850650477881757</td><td>0.006766326795299</td></tr>
<tr><td rowspan="2">Control, dyad 22 (row 75, draws 90-104)</td><td>published</td><td>-0.0423155516092344</td><td>-0.044500857992298</td><td>0.00307257018576531</td><td>-0.00305379412175509</td><td>-0.0333570744457968</td></tr>
<tr><td>generated</td><td>-0.0423155516092344</td><td>-0.044500857992298</td><td>0.00307257018576531</td><td>-0.00305379412175509</td><td>-0.0333570744457968</td></tr>
<tr><td rowspan="2">Experimental, dyad 12 (row 65, draws 105-119)</td><td>published</td><td>0.0101743860767444</td><td>-0.0236475363110182</td><td>0.0153719395092264</td><td>-0.0270390317939202</td><td>-0.00571879105139474</td></tr>
<tr><td>generated</td><td>0.0101743860767444</td><td>-0.0236475363110182</td><td>0.0153719395092264</td><td>-0.0270390317939202</td><td>-0.00571879105139474</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The 1.00234 factor is local to these rows.** Rows 74 and 75 are the only cells of the sheet whose value times 1.00234 has at most 8 decimals (30 of 30; none of the other 2,243 cells with |value| of at least 0.001).
2. **No other cell is from this stream.** Searching all three sheets for the first 1000 draws, with or without the factor, finds only these 47 cells: nothing from draws 0-74 or 120-999.
3. **Duplicated columns in the 1500 ms experimental block.** CH1 equals CH2 and CH17 equals CH4 in every dyad (differences below 5e-10, the 9-decimal rounding). No other block has duplicated columns.
4. **The paper's statistics come from the sheet, generated cells included.**
   - Five of the eight reported one-sample t statistics equal the sheet's value for the labelled channel, e.g. 500 ms experimental CH2 t(22) = 3.740 and 1500 ms experimental CH2 t(22) = 4.706 (D54:D76, which contains D65).
   - Three, all in the control group, equal the sheet's channel one lower than the one named: reported CH17 (500 ms, 2.404), CH13 (1000 ms, 2.832) and CH17 (1500 ms, 2.335) equal sheet CH16, CH12 and CH16.
   - The 1500 ms control value uses AM54:AM75, which contains AM74 and AM75: without those two dyads t = 2.538 (n = 20); without D65, the experimental t is 4.735.
5. **Group effect and correlations.** The group main effect `F(1, 43) = 22.049` and five of five reported IBS-behaviour correlations are reproduced from the sheet (MA 1000/1500 ms r = -0.682/-0.697; ITIV -0.472/-0.692/-0.704). The paper's control mean at 500 ms is -0.05 ± 0.05; the sheet gives -0.015 ± 0.054.
6. **Participant table.** The sheet has 50 participants per group; the 1000 m times (202.06 ± 11.03, 239.12 ± 13.02, t = -15.358) match all 100 rows. The ages (20.36 ± 1.70, 20.16 ± 1.65) differ from the paper's 21.20 ± 1.98 and 20.32 ± 1.60.

## Not explained

- **Draws 0-74.** Five blocks of 15 are drawn before row 74 and appear nowhere in the workbook. The paper excludes 5 pairs of participants; whether this is related is not established.
- **The divisor 1.00234, and the two rounding levels** (8 and 15 decimals): the scripts reproduce them but the paper does not mention any such scaling.
- **The order of the rows.** Control dyads 21 and 22 take draws 75-104 and experimental dyad 12 takes 105-119.
- **Control channel labels.** Three reported control channels correspond to the sheet's channel one lower (observation 4).
- **CH1 and CH17 of the control rows 74 and 75** (X, AN) and all other cells of the sheet are not reproduced by this stream (observation 2). `screen/` holds the output of `rngdetect screen --deep` on the sheet's columns and rows (without rows 65, 74, 75): 0 hits among 125 column and 146 row sequences, against every indexed generator and seed (`out/*.json`, run 2026-11-13).
- **Paper-versus-sheet differences** in observations 5 and 6 (control mean at 500 ms; ages).

## Open checks

- No earlier version (thesis, preprint, conference paper) was found in a web search; the authors' institutional repositories were not searched.
- The raw fNIRS recordings are not in the paper, so the sheet's other IBS values cannot be recomputed.
- The sheet is an Excel/WPS workbook; its edit history is unknown.

## Technical notes

- Each draw is one 53-bit double from NumPy's `random_sample` (two 32-bit Mersenne Twister words), the same value MATLAB's `rand` returns after `rng('default')`; "draw k" is the k-th such double, counting from 0.
- The "Generator details" table below was written by the detector. It describes each row by a straight-line map fitted to the published values, `a + b*u` with b close to 0.0998, which is 0.1/1.00234. The fits for rows 74 and 75 ignore the 8-decimal rounding step, so the detector's own kit reproduces 19 of the 43 values it claims at the printed digits (the others are within 5e-8). The `replay.py` recipe above is exact for all 47 cells.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0329450.s001.xlsx [IBS], row '0.010174386' | `np.random.seed(5489)`, then `-0.0498832731 + 0.0997665463 * np.random.random_sample(120)` | `rng('default')`, then `-0.0498832731 + 0.0997665463 * rand(120, 1)` | 105–119 | 15 of 15 |
| F1B2 | pone.0329450.s001.xlsx [IBS], row '-0.012500841' | `np.random.seed(5489)`, then `-0.0498832577673242 + 0.09976651205169007 * np.random.random_sample(90)` | `rng('default')`, then `-0.0498832577673242 + 0.09976651205169007 * rand(90, 1)` | 75–89 | 2 of 14 |
| F1B3 | pone.0329450.s001.xlsx [IBS], row '0.090388672' | `np.random.seed(5489)`, then `-0.04988326873379571 + 0.09976650190981853 * np.random.random_sample(105)` | `rng('default')`, then `-0.04988326873379571 + 0.09976650190981853 * rand(105, 1)` | 90–104 | 2 of 14 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC12360550-fnirs-ibs-sheet.csv` | the IBS sheet of the S1 File, transcribed cell by cell |
| `behavioral_data.csv`, `basic_information.csv` | the S1 File's other two sheets |
| `replay.py` | NumPy-only replay of the 47 cells; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave (state file for Octave) |
| `compare.csv` | published, generated and difference for each cell |
| `checks.py` | the supporting observations above |
| `transcribe.py` | rebuilds the three CSVs from `sources/pone.0329450.s001.xlsx` |
| `screen/` | inputs and output of the screen of the sheet's other values |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "This research was funded by Humanities and Social Science Fund of Ministry of Education of China (22YJA890028). The funders were involved in the experimental design, data analysis, and the writing and revision of the manuscript."
