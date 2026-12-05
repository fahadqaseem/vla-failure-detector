# Pure regression of the point of no return score, seed 0 (plan: results/plan_nov13.md)

Target = replay failure fraction at each query; MSE only, every episode weighted equally; leave one task out (10 held-out tasks, pooled over points). (i) scanned checkpoints of failed runs, (ii) successes (target 0 unless scanned), (iii) all known points. Spearman on failed runs: pooled over points / median per episode (episodes with a non-constant target). Floor = binomial noise of the retries (K 4, or 16 where refined); it is the error a perfect predictor of the true failure probability would still have. Seeds 1 to 4 of every learned model are in seeds.md; nothing was picked on test results.

20-REPLAY TRUTH, Pi0.5, with the action-consistency model gru_act_frac (results/plan_dec05_benchmark.md amendment 2): GRU 64 over the last 8 queries of FailureSpot's 6 action-consistency values from the 50-step chunks (76_action_consistency.py). Every other row comes from the same runs as results/gt20/pi05/main.md.

## Pi0.5

Kept: 965 episodes (37 failures, 928 successes), 31837 known points. Excluded failures: 4 recoverable by pre-check, 3 scanned and recoverable (50% rule), 16 unscanned (no target). Hidden states present in every kept episode.

| model | MSE (i) fail | MAE (i) | MSE (ii) succ | MAE (ii) | MSE (iii) all | MAE (iii) | Spearman fail pooled | per episode (n) |
|---|---|---|---|---|---|---|---|---|
| gru_phys_frac | 0.3895 | 0.5210 | 0.0131 | 0.0518 | 0.0416 | 0.0872 | 0.2494 | 0.3429 (36) |
| safe_lin | 0.1978 | 0.3396 | 0.2136 | 0.3487 | 0.2124 | 0.3480 | 0.2827 | 0.3795 (36) |
| safe_mlp | 0.4748 | 0.6115 | 0.0052 | 0.0404 | 0.0406 | 0.0835 | 0.3265 | 0.4703 (36) |
| safe_lstm | 0.6405 | 0.7266 | 0.0082 | 0.0338 | 0.0560 | 0.0862 | -0.0910 | -0.2769 (36) |
| gru_physvla_frac | 0.4084 | 0.5203 | 0.0243 | 0.0656 | 0.0533 | 0.0999 | 0.1757 | 0.3068 (36) |
| gru_act_frac | 0.3898 | 0.5482 | 0.0054 | 0.0381 | 0.0344 | 0.0767 | 0.4461 | 0.5097 (36) |
| const | 0.6793 | 0.7664 | 0.0009 | 0.0295 | 0.0521 | 0.0851 | 0.0164 | n/a (0) |
| progress_iso | 0.4268 | 0.5621 | 0.0042 | 0.0237 | 0.0361 | 0.0644 | 0.3756 | 0.3453 (36) |
| timer_iso | 0.4300 | 0.5689 | 0.0068 | 0.0289 | 0.0388 | 0.0697 | 0.4719 | 0.6885 (36) |
| noise floor | 0.0038 | 0.0309 | 0.0000 | 0.0000 | 0.0003 | 0.0023 |  |  |

Points: (i) 2405, (ii) 29432, (iii) 31837. timer_iso is a check (policy step mapped by isotonic regression), not a candidate.

