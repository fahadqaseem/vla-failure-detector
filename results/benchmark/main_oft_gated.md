# OpenVLA-OFT, 20-replay truth, without the runs that fail the replay-gate check (seed 0)

Regression as in results/gt20/main.md (same models, folds, seeds 0 to 4, report 61_regression_report.py); the only change is that every run with scope "run" in results/benchmark/exclusions.csv is left out of training and evaluation (results/plan_dec05_benchmark.md, amendment 3 A; gate results in results/benchmark/action_gate_all.md). Full report with seeds, backup alarms and per task in results/benchmark/oft_gated/.

Kept: 1187 episodes (116 failures, 1071 successes), 41918 known points. Excluded failures: 16 recoverable by pre-check, 15 scanned and recoverable (50% rule), 0 unscanned (no target), 20 failing the replay-gate check (results/benchmark/exclusions.csv). Hidden states present in every kept episode.

| model | MSE (i) fail | MAE (i) | MSE (ii) succ | MAE (ii) | MSE (iii) all | MAE (iii) | Spearman fail pooled | per episode (n) |
|---|---|---|---|---|---|---|---|---|
| gru_phys_frac | 0.2107 | 0.3334 | 0.0139 | 0.0604 | 0.0493 | 0.1095 | 0.5210 | 0.5174 (102) |
| safe_lin | 0.1365 | 0.2190 | 0.2265 | 0.3396 | 0.2103 | 0.3179 | 0.3721 | 0.4552 (102) |
| safe_mlp | 0.2569 | 0.3853 | 0.1125 | 0.1781 | 0.1384 | 0.2154 | 0.2773 | 0.3982 (102) |
| safe_lstm | 0.2945 | 0.3937 | 0.0813 | 0.1289 | 0.1197 | 0.1766 | 0.3271 | 0.4538 (102) |
| gru_physvla_frac | 0.1713 | 0.2792 | 0.0569 | 0.1228 | 0.0775 | 0.1509 | 0.5207 | 0.5468 (102) |
| gru_act_frac | missing |  |  |  |  |  |  |  |
| const | 0.6860 | 0.7913 | 0.0072 | 0.0835 | 0.1293 | 0.2108 | -0.1702 | n/a (0) |
| progress_iso | 0.5273 | 0.6548 | 0.0107 | 0.0702 | 0.1036 | 0.1753 | 0.0592 | 0.2791 (102) |
| timer_iso | 0.4167 | 0.5507 | 0.0207 | 0.0716 | 0.0920 | 0.1578 | 0.3696 | 0.7192 (102) |
| noise floor | 0.0030 | 0.0233 | 0.0001 | 0.0003 | 0.0006 | 0.0045 |  |  |

## What changed versus results/gt20/main.md

- Before: Kept: 1207 episodes (136 failures, 1071 successes), 43218 known points. Excluded failures: 16 recoverable by pre-check, 15 scanned and recoverable (50% rule), 0 unscanned (no target). Hidden states present in every kept episode.
- Now: Kept: 1187 episodes (116 failures, 1071 successes), 41918 known points. Excluded failures: 16 recoverable by pre-check, 15 scanned and recoverable (50% rule), 0 unscanned (no target), 20 failing the replay-gate check (results/benchmark/exclusions.csv). Hidden states present in every kept episode.

Seed 0 unless marked; seeds = mean over seeds 0 to 4 (seeds.md); alarms from backup.md (alpha 0.025). "a -> b" = old -> new.

| model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MSE (iii) seeds | Spearman fail pooled | per episode (n) | timely 50% rule | timely 70% rule | false alarms on successes |
|---|---|---|---|---|---|---|---|---|---|
| gru_phys_frac | 0.2338 -> 0.2107 | 0.0183 -> 0.0139 | 0.0623 -> 0.0493 | 0.0648 -> 0.0506 | 0.5115 -> 0.5210 | 0.5546 (120) -> 0.5174 (102) | 11 of 71 (15%) -> 9 of 57 (16%) | 13 of 88 (15%) -> 15 of 73 (21%) | 13 of 1071 (0.012) -> 27 of 1071 (0.025) |
| safe_lin | 0.1382 -> 0.1365 | 0.2108 -> 0.2265 | 0.1959 -> 0.2103 | 0.1978 -> 0.2117 | 0.4209 -> 0.3721 | 0.4839 (120) -> 0.4552 (102) | 13 of 71 (18%) -> 11 of 57 (19%) | 26 of 88 (30%) -> 24 of 73 (33%) | 38 of 1071 (0.035) -> 37 of 1071 (0.035) |
| safe_mlp | 0.2279 -> 0.2569 | 0.1276 -> 0.1125 | 0.1481 -> 0.1384 | 0.1448 -> 0.1334 | 0.3449 -> 0.2773 | 0.4499 (120) -> 0.3982 (102) | 10 of 71 (14%) -> 10 of 57 (18%) | 17 of 88 (19%) -> 20 of 73 (27%) | 180 of 1071 (0.168) -> 93 of 1071 (0.087) |
| safe_lstm | 0.2941 -> 0.2945 | 0.0902 -> 0.0813 | 0.1319 -> 0.1197 | 0.1331 -> 0.1278 | 0.3378 -> 0.3271 | 0.4433 (120) -> 0.4538 (102) | 15 of 71 (21%) -> 13 of 57 (23%) | 24 of 88 (27%) -> 21 of 73 (29%) | 106 of 1071 (0.099) -> 124 of 1071 (0.116) |
| gru_physvla_frac | 0.1747 -> 0.1713 | 0.0648 -> 0.0569 | 0.0873 -> 0.0775 | 0.0846 -> 0.0724 | 0.5424 -> 0.5207 | 0.5680 (120) -> 0.5468 (102) | 5 of 71 (7%) -> 5 of 57 (9%) | 11 of 88 (12%) -> 10 of 73 (14%) | 112 of 1071 (0.105) -> 133 of 1071 (0.124) |
| const | 0.6524 -> 0.6860 | 0.0093 -> 0.0072 | 0.1408 -> 0.1293 |  | -0.1541 -> -0.1702 | n/a (0) | 0 of 71 (0%) -> 0 of 57 (0%) | 0 of 88 (0%) -> 0 of 73 (0%) | 0 of 1071 (0.000) |
| progress_iso | 0.5023 -> 0.5273 | 0.0126 -> 0.0107 | 0.1128 -> 0.1036 |  | 0.0695 -> 0.0592 | 0.2803 (120) -> 0.2791 (102) | 9 of 71 (13%) -> 8 of 57 (14%) | 13 of 88 (15%) -> 12 of 73 (16%) | 25 of 1071 (0.023) -> 23 of 1071 (0.021) |
| timer_iso | 0.3851 -> 0.4167 | 0.0230 -> 0.0207 | 0.0971 -> 0.0920 |  | 0.3931 -> 0.3696 | 0.7253 (120) -> 0.7192 (102) | 3 of 71 (4%) -> 2 of 57 (4%) | 6 of 88 (7%) -> 5 of 73 (7%) | 47 of 1071 (0.044) -> 61 of 1071 (0.057) |
| noise floor | 0.0032 -> 0.0030 | 0.0001 | 0.0007 -> 0.0006 |  |  |  |  |  |  |

## Which conclusions hold in both tables (116 gated = main, 136 = sensitivity)

Written by hand on Dec 6 (amendment 4 A) from the two tables above; no new numbers. Both tables are kept: this file (116) and results/gt20/main.md (136).

Hold in both:
- Ranking by MSE (iii) over all points is identical in both, best to worst: gru_phys_frac, gru_physvla_frac, timer_iso, progress_iso, safe_lstm, const, safe_mlp, safe_lin. gru_phys_frac is lowest in both (0.0623 at 136, 0.0493 at 116), and only gru_phys_frac and gru_physvla_frac beat the timer check.
- On failed runs (MSE (i)) safe_lin is lowest and gru_physvla_frac second in both; every model stays far above the noise floor (0.0032 / 0.0030).
- timer_iso has the highest Spearman per episode in both (0.7253 / 0.7192): within a failed run, step count still orders the risk better than any learned model.
- Timely alarms stay low for every model in both (at most 33% under the 70% rule, at most 23% under the 50% rule); safe_lin is best under the 70% rule and safe_lstm under the 50% rule in both.

Do not hold in both:
- Fewest false alarms among non-constant models: gru_phys_frac at 136 (13 of 1071, 0.012), progress_iso at 116 (23 of 1071, 0.021; gru_phys_frac 27 of 1071, 0.025).
- Highest pooled Spearman on failed runs: gru_physvla_frac at 136 (0.5424), gru_phys_frac at 116 (0.5210 vs 0.5207, a tie).
- Third on failed-run MSE: safe_mlp at 136 (0.2279 vs gru_phys_frac 0.2338), gru_phys_frac at 116 (0.2107 vs safe_mlp 0.2569).
