# Early recoverability benchmark update

We compared three ways to train the same monitor using 120 fresh LIBERO-10 runs and 960 continuations. Adding successful runs lowered overall forecast error for both policies. Using measured replay labels and assigning successful runs probability 1 gave similar overall scores. Measured labels improved forecasting on the failed-run group relative to assigning success probability 1, but both mixed approaches still overestimated the chances of finishing on that group.

## Setup

We sampled six base scenes per task across tasks 0, 1, 4, 6, and 7. OpenVLA-OFT and π0.5 each ran from a natural and shifted start for every scene. The original runs had a 520-step deadline. We saved each state at step 64 and continued with the same policy through absolute step 720. Each checkpoint had four fitting replays and four scoring replays. The evaluation held out whole tasks and weighted tasks equally.

The monitor uses recent action summaries and internal policy features. The two mixed training arms use the same checkpoints and weights. They differ in the training labels for originally successful runs. The camera experiment adds frozen front and wrist features to the measured-label arm.

| Policy | Task | Natural failed | Natural succeeded | Shifted failed | Shifted succeeded |
| --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT | 0 | 1 | 5 | 5 | 1 |
| OpenVLA-OFT | 1 | 0 | 6 | 5 | 1 |
| OpenVLA-OFT | 4 | 0 | 6 | 6 | 0 |
| OpenVLA-OFT | 6 | 0 | 6 | 5 | 1 |
| OpenVLA-OFT | 7 | 0 | 6 | 3 | 3 |
| π0.5 | 0 | 0 | 6 | 2 | 4 |
| π0.5 | 1 | 0 | 6 | 3 | 3 |
| π0.5 | 4 | 0 | 6 | 1 | 5 |
| π0.5 | 6 | 0 | 6 | 2 | 4 |
| π0.5 | 7 | 0 | 6 | 2 | 4 |

## Forecasts by original outcome

The reported means are task-macro averages. The gap is predicted minus measured continuation success. Both original outcomes are represented in every task for each policy.

| Policy | Training labels | Brier | Failed Brier | Failed gap | Successful gap | Failed tasks | Successful tasks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT | Measured failures only | 0.4449 | 0.1162 | -1.3 pp | -76.9 pp | 5 | 5 |
| OpenVLA-OFT | Mixed, successes assigned 1 | 0.2418 | 0.3166 | +44.4 pp | -27.8 pp | 5 | 5 |
| OpenVLA-OFT | Mixed, both outcomes measured | 0.2458 | 0.2695 | +38.8 pp | -34.6 pp | 5 | 5 |
| π0.5 | Measured failures only | 0.1348 | 0.2306 | +0.3 pp | -25.8 pp | 5 | 5 |
| π0.5 | Mixed, successes assigned 1 | 0.0810 | 0.2879 | +26.5 pp | -1.3 pp | 5 | 5 |
| π0.5 | Mixed, both outcomes measured | 0.0813 | 0.2697 | +21.3 pp | -5.8 pp | 5 | 5 |

## Paired differences

Differences are measured mixed minus the comparison arm on identical scoring branches. Lower Brier is better. The task intervals are descriptive.

| Policy | Comparison arm | Brier difference | 95% task interval | Tasks improved |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT | Measured failures only | -0.1991 | [-0.2391, -0.1656] | 5/5 |
| OpenVLA-OFT | Mixed, successes assigned 1 | +0.0040 | [-0.0166, +0.0297] | 3/5 |
| π0.5 | Measured failures only | -0.0536 | [-0.0851, -0.0201] | 4/5 |
| π0.5 | Mixed, successes assigned 1 | +0.0003 | [-0.0018, +0.0027] | 3/5 |

| Policy | Lower Brier than both | Smaller successful gap | Both gaps within 10 pp | Failed Brier preserved within 0.01 |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT | No | Yes | No | No |
| π0.5 | No | Yes | No | No |

## Camera increment under measured mixed training

Each camera comparison refits both arms on common support under measured mixed labels. A positive Brier difference indicates worse forecasts.

| Encoder | Policy | Camera Brier difference | 95% task interval |
| --- | --- | --- | --- |
| DINOv2 | OpenVLA-OFT | +0.0074 | [-0.0095, +0.0304] |
| DINOv2 | π0.5 | -0.0008 | [-0.0023, +0.0003] |
| Qwen visual tower | OpenVLA-OFT | -0.0053 | [-0.0237, +0.0074] |
| Qwen visual tower | π0.5 | +0.0004 | [-0.0005, +0.0012] |

## Interpretation boundary

The study measures continuation by the same policy under the specified noise and deadline. It evaluates a fixed step on five simulated tasks. The shifted-start share is part of the sampling design. Claims concern these sampled simulation starts and the incumbent policy's continuation.

## Calibration by original outcome

![Calibration gaps for the three training setups](dec09_cohort_calibration.png)

The shaded band shows the 10-point calibration target. The horizontal intervals resample tasks.
