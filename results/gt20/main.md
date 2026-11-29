# Pure regression of the point of no return score, seed 0 (plan: results/plan_nov13.md)

Target = replay failure fraction at each query; MSE only, every episode weighted equally; leave one task out (10 held-out tasks, pooled over points). (i) scanned checkpoints of failed runs, (ii) successes (target 0 unless scanned), (iii) all known points. Spearman on failed runs: pooled over points / median per episode (episodes with a non-constant target). Floor = binomial noise of the retries (K 4, or 16 where refined); it is the error a perfect predictor of the true failure probability would still have. Seeds 1 to 4 of every learned model are in seeds.md; nothing was picked on test results.

20-REPLAY TRUTH (results/plan_nov22_gt20.md, amendment Nov 22): failed runs use the failure fraction from 20 replays at every checkpoint (every 8 steps; 67_gt20_worker.py, data/gt20/oft), t_pnr (backup alarms) from the same 20 replays. Same episodes, exclusions and models as results/regression_v2 (exclusions decided on the K 4 scans). Successes unchanged (target 0, or the K 4 scan for the 20 scanned OFT successes). OpenVLA-OFT only; Pi0.5 follows.

## OpenVLA-OFT

Kept: 1207 episodes (136 failures, 1071 successes), 43218 known points. Excluded failures: 16 recoverable by pre-check, 15 scanned and recoverable (50% rule), 0 unscanned (no target). Hidden states present in every kept episode.

| model | MSE (i) fail | MAE (i) | MSE (ii) succ | MAE (ii) | MSE (iii) all | MAE (iii) | Spearman fail pooled | per episode (n) |
|---|---|---|---|---|---|---|---|---|
| gru_phys_frac | 0.2338 | 0.3540 | 0.0183 | 0.0681 | 0.0623 | 0.1266 | 0.5115 | 0.5546 (120) |
| safe_lin | 0.1382 | 0.2219 | 0.2108 | 0.3226 | 0.1959 | 0.3020 | 0.4209 | 0.4839 (120) |
| safe_mlp | 0.2279 | 0.3549 | 0.1276 | 0.1938 | 0.1481 | 0.2268 | 0.3449 | 0.4499 (120) |
| safe_lstm | 0.2941 | 0.3913 | 0.0902 | 0.1413 | 0.1319 | 0.1924 | 0.3378 | 0.4433 (120) |
| gru_physvla_frac | 0.1747 | 0.2825 | 0.0648 | 0.1343 | 0.0873 | 0.1646 | 0.5424 | 0.5680 (120) |
| const | 0.6524 | 0.7686 | 0.0093 | 0.0954 | 0.1408 | 0.2331 | -0.1541 | n/a (0) |
| progress_iso | 0.5023 | 0.6353 | 0.0126 | 0.0798 | 0.1128 | 0.1934 | 0.0695 | 0.2803 (120) |
| timer_iso | 0.3851 | 0.5227 | 0.0230 | 0.0790 | 0.0971 | 0.1698 | 0.3931 | 0.7253 (120) |
| noise floor | 0.0032 | 0.0246 | 0.0001 | 0.0003 | 0.0007 | 0.0053 |  |  |

Points: (i) 8840, (ii) 34378, (iii) 43218. timer_iso is a check (policy step mapped by isotonic regression), not a candidate.

