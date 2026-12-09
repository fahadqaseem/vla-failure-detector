# Provisional full-timeline K20 comparison

The official failure archive has 136 OpenVLA-OFT and 37 π0.5 runs, covering 65 checkpoints each at steps 0–512. It contributes 11,245 checkpoints and 224,900 archived replay outcomes. Primary OFT results use the 116 that pass replay fidelity. The separate originally successful reference has 10 OFT and eight π0.5 checkpoints, all measured at step 64 with 8 continuations each.

Every scored checkpoint uses its observed replays. All arms share the action and policy-feature head, normalization reference, regularization, and task splits that keep base-scene variants together. Mixed arms have identical training rows and weights. Each episode receives one fitting weight. Scoring averages checkpoints within episode, episodes within task, and then tasks. The modeled event is incumbent-policy completion by step 720.

## Full-timeline fits

| Policy | Labeling | All Brier | All fraction MSE | Failure Brier | Pre-PNR50 failure MSE | Within-failure Spearman | Success gap at c64 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | 0.1753 | 0.1122 | 0.1267 | 0.2474 | 0.4048 | -73.5 pp |
| OpenVLA-OFT, gated | Mixed, assumed success | 0.1521 | 0.0890 | 0.1291 | 0.2032 | 0.3231 | -53.0 pp |
| OpenVLA-OFT, gated | Mixed, measured | 0.1533 | 0.0902 | 0.1279 | 0.2062 | 0.3314 | -55.3 pp |
| OpenVLA-OFT, all | Measured failures only | 0.1612 | 0.0955 | 0.1386 | 0.2567 | 0.5037 | -72.5 pp |
| OpenVLA-OFT, all | Mixed, assumed success | 0.1489 | 0.0832 | 0.1374 | 0.2111 | 0.3928 | -54.4 pp |
| OpenVLA-OFT, all | Mixed, measured | 0.1493 | 0.0836 | 0.1367 | 0.2143 | 0.4086 | -56.4 pp |
| π0.5 | Measured failures only | 0.2560 | 0.1966 | 0.1780 | 0.2304 | 0.1810 | -70.4 pp |
| π0.5 | Mixed, assumed success | 0.2162 | 0.1568 | 0.2074 | 0.1892 | 0.0640 | -38.1 pp |
| π0.5 | Mixed, measured | 0.2187 | 0.1593 | 0.2051 | 0.1901 | 0.0609 | -40.0 pp |

Brier averages squared error against individual binary replay outcomes. Fraction MSE averages squared error against their empirical fraction. The early metric scores checkpoints strictly before the archived PNR50 cutoff on eligible failures. Spearman is computed within each failure trajectory when its measured fraction varies. The gap is mean forecast minus measured continuation success.

| Policy | Compare measured mix with | All Brier difference | Paired task interval | Failure-only cohort Brier difference |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | -0.0220 | [-0.0357, -0.0067] | +0.0011 |
| OpenVLA-OFT, gated | Mixed, assumed success | +0.0013 | [-0.0002, +0.0028] | -0.0012 |
| OpenVLA-OFT, all | Measured failures only | -0.0119 | [-0.0212, -0.0026] | -0.0019 |
| OpenVLA-OFT, all | Mixed, assumed success | +0.0004 | [-0.0007, +0.0014] | -0.0007 |
| π0.5 | Measured failures only | -0.0374 | [-0.0878, +0.0063] | +0.0271 |
| π0.5 | Mixed, assumed success | +0.0025 | [-0.0018, +0.0078] | -0.0023 |

Differences are measured mixed minus the named comparison. Negative Brier differences favor the measured mix. The bootstrap intervals describe the held-out task variation in this sample.

## Matched step-64 refits

| Policy | Labeling | All Brier | All fraction MSE | Success gap |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | 0.2563 | 0.1401 | -59.8 pp |
| OpenVLA-OFT, gated | Mixed, assumed success | 0.2502 | 0.1341 | -55.5 pp |
| OpenVLA-OFT, gated | Mixed, measured | 0.2501 | 0.1339 | -56.3 pp |
| OpenVLA-OFT, all | Measured failures only | 0.2699 | 0.1547 | -57.7 pp |
| OpenVLA-OFT, all | Mixed, assumed success | 0.2602 | 0.1450 | -53.7 pp |
| OpenVLA-OFT, all | Mixed, measured | 0.2610 | 0.1458 | -54.4 pp |
| π0.5 | Measured failures only | 0.3284 | 0.2168 | -50.7 pp |
| π0.5 | Mixed, assumed success | 0.3188 | 0.2071 | -38.6 pp |
| π0.5 | Mixed, measured | 0.3200 | 0.2083 | -39.1 pp |

The step-64 refit evaluates both original outcomes at the same point. The full-timeline fit's separate step-64 score, the PNR70 sensitivity, branch counts, and per-task results are in the [structured results](dec09_k20_label_details.json). The 18 reference successes were selected separately from the screened failure archive, with success measurements at step 64 only.

This provisional result uses all 20 official outcomes on failures and eight outcomes on each success reference checkpoint. The 12 additional success continuations per checkpoint are required for the final 20-outcome comparison.
