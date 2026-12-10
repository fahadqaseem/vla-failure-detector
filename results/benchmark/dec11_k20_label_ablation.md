# Full-timeline K20 label comparison

## Friday, December 11 meeting

- **An originally successful run can still fail on replay.** Eight of 18 sampled step-64 states had at least one failed continuation at the 720-step deadline. This includes six of ten OFT states and two of eight π0.5 states.
- **Adding originally successful examples improved overall scoring most clearly for OFT.** Gated OFT Brier fell from 0.1760 with failure-only training to 0.1536 with measured mixed training. π0.5 fell from 0.2569 to 0.2174, with a paired interval that includes zero. On originally failed π0.5 timelines alone, the measured mixed fit had higher Brier by 0.0278 [0.0057, 0.0524].
- **The two mixed fits scored similarly overall.** All three full-timeline comparisons between measured and assumed-success training labels have paired intervals that include zero. The same holds when both outcomes are fitted and scored only at step 64. The measured labels verify the replay risk present in the sampled success states.

## Replay coverage and checks

The official failure archive has 136 OpenVLA-OFT and 37 π0.5 runs, covering 65 checkpoints each at steps 0–512. It contributes 11,245 checkpoints and 224,900 archived replay outcomes. Primary OFT results use the 116 that pass replay fidelity. The separate originally successful reference has 10 OFT and eight π0.5 checkpoints, all measured at step 64 with 20 continuations each.

| Source cohort | Episodes | Checkpoints | Replay outcomes | Completions by step 720 |
| --- | ---: | ---: | ---: | ---: |
| Original failures, gated OFT | 116 | 7,540 | 150,800 | 20,763 |
| Original failures, all OFT sensitivity | 136 | 8,840 | 176,800 | 25,808 |
| Original failures, π0.5 | 37 | 2,405 | 48,100 | 10,029 |
| Original successes, OFT at step 64 | 10 | 10 | 200 | 185 |
| Original successes, π0.5 at step 64 | 8 | 8 | 160 | 155 |

The primary two-policy cohorts contribute 9,945 archived failure checkpoints and 198,900 replay outcomes. Adding the success reference gives 9,963 checkpoints and 199,260 outcomes. Using all 136 OFT failures gives 11,263 checkpoints and 225,260 outcomes across the two policies. The all-OFT sensitivity includes the gated OFT cohort.

| Original-success reference | Episodes | Draws | By step 520 | By step 720 | States with a failure by 720 |
| --- | ---: | ---: | ---: | ---: | ---: |
| OFT natural | 5 | 100 | 86 | 87 | 4 |
| OFT shifted | 5 | 100 | 98 | 98 | 2 |
| π0.5 natural | 4 | 80 | 78 | 78 | 1 |
| π0.5 shifted | 4 | 80 | 77 | 77 | 1 |
| Total | 18 | 360 | 339 | 340 | 8 |

The panel retains eight draws and adds twelve to each frozen state, for 144 retained and 216 new draws. The new draws yielded 205 completions by step 720. One OFT continuation succeeded at step 599. π0.5 has both origins in tasks 4, 6 and 7, with natural only in task 1 and shifted only in task 0. Source-origin counts describe this selected panel.

Every scored checkpoint uses its observed replays. All arms share the action and policy-feature head, normalization reference, regularization, and task splits that keep base-scene variants together. Mixed arms have identical training rows and weights. Each episode receives one fitting weight. Scoring averages checkpoints within episode, episodes within task, and then tasks. The modeled event is incumbent-policy completion by step 720.

## Full-timeline fits

| Policy | Labeling | All Brier | All fraction MSE | Failure Brier | Pre-PNR50 failure MSE | Within-failure Spearman | Success gap at c64 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | 0.1760 | 0.1135 | 0.1267 | 0.2474 | 0.4048 | -73.5 pp |
| OpenVLA-OFT, gated | Mixed, assumed success | 0.1524 | 0.0898 | 0.1291 | 0.2032 | 0.3231 | -53.0 pp |
| OpenVLA-OFT, gated | Mixed, measured | 0.1536 | 0.0911 | 0.1281 | 0.2067 | 0.3286 | -55.1 pp |
| OpenVLA-OFT, all | Measured failures only | 0.1616 | 0.0962 | 0.1386 | 0.2567 | 0.5037 | -72.5 pp |
| OpenVLA-OFT, all | Mixed, assumed success | 0.1490 | 0.0836 | 0.1374 | 0.2111 | 0.3928 | -54.4 pp |
| OpenVLA-OFT, all | Mixed, measured | 0.1495 | 0.0841 | 0.1368 | 0.2147 | 0.4065 | -56.2 pp |
| π0.5 | Measured failures only | 0.2569 | 0.1985 | 0.1780 | 0.2304 | 0.1810 | -71.7 pp |
| π0.5 | Mixed, assumed success | 0.2157 | 0.1573 | 0.2074 | 0.1892 | 0.0640 | -39.4 pp |
| π0.5 | Mixed, measured | 0.2174 | 0.1590 | 0.2058 | 0.1898 | 0.0617 | -40.6 pp |

Brier averages squared error against individual binary replay outcomes. Fraction MSE averages squared error against their empirical fraction. The early metric scores checkpoints strictly before the archived PNR50 cutoff on eligible failures. Spearman is computed within each failure trajectory when its measured fraction varies. The gap is mean forecast minus measured continuation success.

| Policy | Compare measured mix with | All Brier difference | Paired task interval | Failure-only cohort Brier difference |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | -0.0224 | [-0.0369, -0.0059] | +0.0014 |
| OpenVLA-OFT, gated | Mixed, assumed success | +0.0013 | [-0.0002, +0.0027] | -0.0010 |
| OpenVLA-OFT, all | Measured failures only | -0.0120 | [-0.0217, -0.0024] | -0.0017 |
| OpenVLA-OFT, all | Mixed, assumed success | +0.0005 | [-0.0006, +0.0015] | -0.0005 |
| π0.5 | Measured failures only | -0.0395 | [-0.0891, +0.0034] | +0.0278 |
| π0.5 | Mixed, assumed success | +0.0017 | [-0.0012, +0.0053] | -0.0016 |

Differences are measured mixed minus the named comparison. Negative Brier differences favor the measured mix. Fraction-MSE differences match the Brier differences because both arms are scored against the same empirical outcomes and weights. The paired 95% bootstrap intervals resample held-out tasks. The small task count limits their precision.

## Matched step-64 refits

| Policy | Labeling | All Brier | All fraction MSE | Success gap |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT, gated | Measured failures only | 0.2567 | 0.1411 | -59.8 pp |
| OpenVLA-OFT, gated | Mixed, assumed success | 0.2505 | 0.1349 | -55.5 pp |
| OpenVLA-OFT, gated | Mixed, measured | 0.2505 | 0.1349 | -56.2 pp |
| OpenVLA-OFT, all | Measured failures only | 0.2701 | 0.1552 | -57.7 pp |
| OpenVLA-OFT, all | Mixed, assumed success | 0.2603 | 0.1454 | -53.7 pp |
| OpenVLA-OFT, all | Mixed, measured | 0.2612 | 0.1463 | -54.3 pp |
| π0.5 | Measured failures only | 0.3289 | 0.2183 | -52.0 pp |
| π0.5 | Mixed, assumed success | 0.3187 | 0.2080 | -39.9 pp |
| π0.5 | Mixed, measured | 0.3194 | 0.2087 | -40.2 pp |

| Policy | Measured minus assumed mixed Brier | Paired 95% task interval | Measured minus failure-only Brier | Paired 95% task interval |
| --- | ---: | --- | ---: | --- |
| OpenVLA-OFT, gated | +0.0000 | [-0.0009, +0.0007] | -0.0062 | [-0.0180, +0.0056] |
| OpenVLA-OFT, all | +0.0009 | [-0.0012, +0.0037] | -0.0090 | [-0.0263, +0.0050] |
| π0.5 | +0.0008 | [-0.0010, +0.0028] | -0.0095 | [-0.0307, +0.0117] |

The step-64 refits evaluate both original outcome groups at the same checkpoint. The success measurements cover step 64 only. The full-timeline fits use all archived checkpoints only for originally failed episodes. The early cutoffs and ranks describe prediction against the replay labels. For official alarm timing and the actual-failure comparison, use the separate timing audit.

## Provenance

Wayne fitting job `43640826` completed successfully. An independent check reconstructed task-macro Brier, empirical-fraction MSE, signed gaps and paired task differences from its checkpoint predictions. The 360 success trial records reconcile with the frozen cohort, twenty distinct draw slots per state, and both absolute deadlines. [Fit summary](dec11_k20_label_details.json) · [Detection timing comparison](dec11_timing_reconciliation.md)
