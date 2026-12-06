# Backup only: alarms from the regression scores, seed 0

Threshold per held-out task = conformal quantile (alpha 0.025) of the per-run max score of the training-task successes, cross-fitted (each training task scored by a model trained on the other 8). Alarm = first query above it. Timely = alarm at or before t_pnr, of the kept failures with t_pnr > 0 under that rule. False alarms = held-out successes with any alarm.

| policy | model | timely 50% rule | timely 70% rule | false alarms on successes |
|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 9 of 57 (16%) | 15 of 73 (21%) | 27 of 1071 (0.025) |
| OpenVLA-OFT | safe_lin | 11 of 57 (19%) | 24 of 73 (33%) | 37 of 1071 (0.035) |
| OpenVLA-OFT | safe_mlp | 10 of 57 (18%) | 20 of 73 (27%) | 93 of 1071 (0.087) |
| OpenVLA-OFT | safe_lstm | 13 of 57 (23%) | 21 of 73 (29%) | 124 of 1071 (0.116) |
| OpenVLA-OFT | gru_physvla_frac | 5 of 57 (9%) | 10 of 73 (14%) | 133 of 1071 (0.124) |
| OpenVLA-OFT | const | 0 of 57 (0%) | 0 of 73 (0%) | 0 of 1071 (0.000) |
| OpenVLA-OFT | progress_iso | 8 of 57 (14%) | 12 of 73 (16%) | 23 of 1071 (0.021) |
| OpenVLA-OFT | timer_iso | 2 of 57 (4%) | 5 of 73 (7%) | 61 of 1071 (0.057) |
