# Backup only: alarms from the regression scores, seed 0

Threshold per held-out task = conformal quantile (alpha 0.025) of the per-run max score of the training-task successes, cross-fitted (each training task scored by a model trained on the other 8). Alarm = first query above it. Timely = alarm at or before t_pnr, of the kept failures with t_pnr > 0 under that rule. False alarms = held-out successes with any alarm.

| policy | model | timely 50% rule | timely 70% rule | false alarms on successes |
|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 11 of 71 (15%) | 13 of 88 (15%) | 13 of 1071 (0.012) |
| OpenVLA-OFT | safe_lin | 13 of 71 (18%) | 26 of 88 (30%) | 38 of 1071 (0.035) |
| OpenVLA-OFT | safe_mlp | 10 of 71 (14%) | 17 of 88 (19%) | 180 of 1071 (0.168) |
| OpenVLA-OFT | safe_lstm | 15 of 71 (21%) | 24 of 88 (27%) | 106 of 1071 (0.099) |
| OpenVLA-OFT | gru_physvla_frac | 5 of 71 (7%) | 11 of 88 (12%) | 112 of 1071 (0.105) |
| OpenVLA-OFT | const | 0 of 71 (0%) | 0 of 88 (0%) | 0 of 1071 (0.000) |
| OpenVLA-OFT | progress_iso | 9 of 71 (13%) | 13 of 88 (15%) | 25 of 1071 (0.023) |
| OpenVLA-OFT | timer_iso | 3 of 71 (4%) | 6 of 88 (7%) | 47 of 1071 (0.044) |
