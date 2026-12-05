# Backup only: alarms from the regression scores, seed 0

Threshold per held-out task = conformal quantile (alpha 0.025) of the per-run max score of the training-task successes, cross-fitted (each training task scored by a model trained on the other 8). Alarm = first query above it. Timely = alarm at or before t_pnr, of the kept failures with t_pnr > 0 under that rule. False alarms = held-out successes with any alarm.

| policy | model | timely 50% rule | timely 70% rule | false alarms on successes |
|---|---|---|---|---|
| Pi0.5 | gru_phys_frac | 2 of 28 (7%) | 2 of 29 (7%) | 43 of 928 (0.046) |
| Pi0.5 | safe_lin | 0 of 28 (0%) | 0 of 29 (0%) | 99 of 928 (0.107) |
| Pi0.5 | safe_mlp | 3 of 28 (11%) | 5 of 29 (17%) | 29 of 928 (0.031) |
| Pi0.5 | safe_lstm | 2 of 28 (7%) | 2 of 29 (7%) | 14 of 928 (0.015) |
| Pi0.5 | gru_physvla_frac | 2 of 28 (7%) | 3 of 29 (10%) | 14 of 928 (0.015) |
| Pi0.5 | gru_act_frac | 3 of 28 (11%) | 4 of 29 (14%) | 24 of 928 (0.026) |
| Pi0.5 | const | 0 of 28 (0%) | 0 of 29 (0%) | 0 of 928 (0.000) |
| Pi0.5 | progress_iso | 2 of 28 (7%) | 5 of 29 (17%) | 23 of 928 (0.025) |
| Pi0.5 | timer_iso | 0 of 28 (0%) | 3 of 29 (10%) | 37 of 928 (0.040) |
