# Pure regression of the point of no return score, seed 0 (plan: results/plan_nov13.md)

Target = replay failure fraction at each query; MSE only, every episode weighted equally; leave one task out (10 held-out tasks, pooled over points). (i) scanned checkpoints of failed runs, (ii) successes (target 0 unless scanned), (iii) all known points. Spearman on failed runs: pooled over points / median per episode (episodes with a non-constant target). Floor = binomial noise of the retries (K 4, or 16 where refined); it is the error a perfect predictor of the true failure probability would still have. Seeds 1 to 4 of every learned model are in seeds.md; nothing was picked on test results.

20-REPLAY TRUTH, OpenVLA-OFT, WITHOUT the runs that fail the replay-gate check (results/plan_dec05_benchmark.md amendment 3 A; results/benchmark/exclusions.csv, action_gate_all.md). Everything else as results/gt20/main.md.

## OpenVLA-OFT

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

Points: (i) 7540, (ii) 34378, (iii) 41918. timer_iso is a check (policy step mapped by isotonic regression), not a candidate.

