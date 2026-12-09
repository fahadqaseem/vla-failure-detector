# December 8 benchmark results

We used the LIBERO-10 archive at `2324f4a5659358ea5b4a20bddec707a70b568941`. This update covers same-step risk ranking, simulator event timing, and a small rollback-and-retry pilot.

## Same-step replay risk

We selected 47 early pairs across five tasks. Both runs in a pair used the same policy, task, checkpoint step, and start type. We used each episode once. Ten pairs shared a base scene. Of the 47 pairs, 45 were from shifted starts.

At each checkpoint we split the 20 stored replays into two groups of ten. We selected the pairs using the first group and graded the predictions using the second group. Each stored outcome follows the original policy through the 720-step replay deadline. All pairs came from archived failed episodes. The selected lower-risk side had a 61.3-point mean success advantage on the held-out replays, and the ordering held in 45 of 47 pairs. Each Qwen2.5-VL-7B comparison used four front and wrist frame pairs up to the decision step, with the order swapped on the second pass.

| Signal | Both policies (47) | OpenVLA-OFT (35) | π0.5 (12) |
| --- | ---: | ---: | ---: |
| Clock | 50.0% | 50.0% | 50.0% |
| Progress | 48.9% | 47.1% | 54.2% |
| Arm-command jerk | 70.2% | 71.4% | 66.7% |
| Physical GRU | 48.9% | 45.7% | 58.3% |
| Qwen2.5-VL-7B | 40.4% | 37.1% | 50.0% |
| Physical GRU + Qwen, equal weights | 34.0% | 34.3% | 33.3% |
| Action-consistency GRU | — | — | 58.3% |

Pair accuracy credits ties as half. Arm-command jerk uses second differences of the six recorded arm commands over the preceding 24 steps. It reached 70.2% accuracy, with a descriptive 95% task-bootstrap interval of 60.6–75.4%. Picking the lower-jerk side yielded 12.8 points higher estimated success than a random pick, using the held-out replay outcomes. The fixed combination of physical scores and Qwen was 14.9 points below physical scores alone. The paired task-bootstrap interval was −25.7 to −1.8 points. These comparisons cover a selected high-contrast cohort with five task clusters.

## Automatic simulator events

We ran the event rules on 346 rendered episodes, with the archived successes matched to the failures. The strict drop rule checks contact loss and a fall in object height while the recorded gripper commands stay closed. Placement regression requires a simulator goal predicate to be true at two checkpoints and then false at two. The event time is an eight-step interval.

| Policy and outcome | Episodes | Strict drop | Sustained placement regression |
| --- | ---: | ---: | ---: |
| OpenVLA-OFT failures | 136 | 5 | 12 |
| OpenVLA-OFT successes | 136 | 1 | 0 |
| π0.5 failures | 37 | 2 | 6 |
| π0.5 successes | 37 | 1 | 0 |

Both successful drop cases eventually finished. Among the seven drop-positive failures, five drop intervals followed the 50% Jeffreys point of no return, one preceded it, and one episode had PNR at step zero. The replay gate leaves all five OpenVLA-OFT drop-positive failures in the cohort. These are targeted simulator events. The drop rule covers seven of 173 failed runs, so the broader benchmark still needs the recorded endpoint and replay labels.

## Simulator rollback pilot

We compared continuation with a reset to the previous saved checkpoint followed by a retry with the same policy. The reset moves back eight saved steps and costs eight steps on the common evaluation clock. Both arms must finish by global step 520. Each policy contributes six decision points from failed trajectories and one recorded-success control, with five fresh trial pairs at each point. Both setups reproduced all four archived outcomes in their preliminary check at the 520-step cutoff.

| Policy | Trial pairs | Continue successes | Rollback successes | Rescues | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| OpenVLA-OFT | 35 | 13 | 15 | 5 | 3 |
| π0.5 | 35 | 17 | 17 | 5 | 5 |

On checkpoints from failed episodes, OpenVLA-OFT completed 8 of 30 continuation trials and 10 of 30 rollback trials. π0.5 completed 12 of 30 in each arm. At checkpoints where the archived success estimate was higher one checkpoint earlier, rollback changed completions from 6 to 5 for OpenVLA-OFT and from 2 to 5 for π0.5, both out of 15. All five trials on each policy's recorded-success control succeeded in both arms. The pilot covers three failed episodes per policy and measures the effect of this simulator rollback under the stated time charge.
