# Every learned model, seeds 0 to 4: mean (min to max) over the seeds found

Same metrics as main.md. Seeds change the torch initialisation and the PCA; data, folds and thresholds are the same.

| policy | model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MAE (i) | Spearman fail pooled | seeds |
|---|---|---|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 0.2173 (0.2107 to 0.2229) | 0.0140 (0.0114 to 0.0164) | 0.0506 (0.0489 to 0.0530) | 0.3398 (0.3334 to 0.3461) | 0.5074 (0.5018 to 0.5210) | 5 |
| OpenVLA-OFT | safe_lin | 0.1385 (0.1365 to 0.1406) | 0.2278 (0.2265 to 0.2292) | 0.2117 (0.2103 to 0.2129) | 0.2210 (0.2190 to 0.2230) | 0.3700 (0.3678 to 0.3721) | 5 |
| OpenVLA-OFT | safe_mlp | 0.2577 (0.2543 to 0.2649) | 0.1061 (0.0829 to 0.1132) | 0.1334 (0.1137 to 0.1405) | 0.3892 (0.3853 to 0.3987) | 0.2680 (0.2515 to 0.2773) | 5 |
| OpenVLA-OFT | safe_lstm | 0.3062 (0.2935 to 0.3320) | 0.0887 (0.0813 to 0.0934) | 0.1278 (0.1197 to 0.1339) | 0.4058 (0.3930 to 0.4308) | 0.3175 (0.3000 to 0.3282) | 5 |
| OpenVLA-OFT | gru_physvla_frac | 0.1712 (0.1687 to 0.1740) | 0.0507 (0.0443 to 0.0569) | 0.0724 (0.0676 to 0.0775) | 0.2790 (0.2747 to 0.2814) | 0.5218 (0.5185 to 0.5252) | 5 |
| OpenVLA-OFT | gru_act_frac | n/a | n/a | n/a | n/a | n/a | 0 |
