# Pi0.5: every model, failed runs vs successes, and the alarm view

Read from results/benchmark/action_regression/main.md (seed 0), seeds.md (mean over seeds 0 to 4) and backup.md (seed 0, alpha 0.025) by 79_compare_tables.py; no new runs. (i) scanned checkpoints of failed runs (20-replay truth), (ii) successes (target 0), (iii) all known points.

Kept: 965 episodes (37 failures, 928 successes), 31837 known points. Excluded failures: 4 recoverable by pre-check, 3 scanned and recoverable (50% rule), 16 unscanned (no target). Hidden states present in every kept episode.

| model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MSE (i) seeds | MSE (ii) seeds | MSE (iii) seeds | timely 50% rule | timely 70% rule | false alarms on successes |
|---|---|---|---|---|---|---|---|---|---|
| gru_phys_frac | 0.3895 | 0.0131 | 0.0416 | 0.3964 | 0.0111 | 0.0402 | 2 of 28 (7%) | 2 of 29 (7%) | 43 of 928 (0.046) |
| safe_lin | 0.1978 | 0.2136 | 0.2124 | 0.1963 | 0.2261 | 0.2238 | 0 of 28 (0%) | 0 of 29 (0%) | 99 of 928 (0.107) |
| safe_mlp | 0.4748 | 0.0052 | 0.0406 | 0.4779 | 0.0050 | 0.0407 | 3 of 28 (11%) | 5 of 29 (17%) | 29 of 928 (0.031) |
| safe_lstm | 0.6405 | 0.0082 | 0.0560 | 0.6339 | 0.0103 | 0.0574 | 2 of 28 (7%) | 2 of 29 (7%) | 14 of 928 (0.015) |
| gru_physvla_frac | 0.4084 | 0.0243 | 0.0533 | 0.4152 | 0.0220 | 0.0517 | 2 of 28 (7%) | 3 of 29 (10%) | 14 of 928 (0.015) |
| gru_act_frac | 0.3898 | 0.0054 | 0.0344 | 0.3895 | 0.0053 | 0.0344 | 3 of 28 (11%) | 4 of 29 (14%) | 24 of 928 (0.026) |
| const | 0.6793 | 0.0009 | 0.0521 |  |  |  | 0 of 28 (0%) | 0 of 29 (0%) | 0 of 928 (0.000) |
| progress_iso | 0.4268 | 0.0042 | 0.0361 |  |  |  | 2 of 28 (7%) | 5 of 29 (17%) | 23 of 928 (0.025) |
| timer_iso | 0.4300 | 0.0068 | 0.0388 |  |  |  | 0 of 28 (0%) | 3 of 29 (10%) | 37 of 928 (0.040) |
| noise floor | 0.0038 | 0.0000 | 0.0003 |  |  |  |  |  |  |

Seeds columns are empty for models with one seed (const, progress_iso, timer_iso). The noise floor row of main.md is the error a perfect predictor would still have.
