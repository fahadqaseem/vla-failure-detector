# Follow-up for the two-target benchmark

The December 11 meeting packet adds the completed K20 check and a comparison using the same held-out timing rules as the main report. [Meeting notes](DEC11_MEETING_NOTES.md)

The benchmark compares how signal families forecast loss of recoverability and detect the first failure event. This update tests arm-command jerk as an action signal and checks what the summary score can hide when successful and failed runs are pooled.

## Training-label comparison on the archived timelines

We scored all 11,245 archived failure checkpoints with 20 outcomes each. The main OFT set uses the 116 replay-checked failures. The separate successful reference covers 10 OFT and eight π0.5 checkpoints at step 64, each with eight observed continuations in this readout. The two mixed-label fits use the same episodes and weights. Their labels differ only on originally successful runs. Lower Brier is better.

| Policy | Failures only | Mixed, assume success | Mixed, measure success |
| --- | ---: | ---: | ---: |
| OpenVLA-OFT, replay-checked | 0.1753 | 0.1521 | 0.1533 |
| π0.5 | 0.2560 | 0.2162 | 0.2187 |

The mixed fits scored better overall. On failed π0.5 runs, Brier rose from 0.1780 with failure-only training to 0.2051 with the measured mix. On failed OFT runs the corresponding change was 0.1267 to 0.1279. Measured and assumed-success labels gave close overall scores. Report the two outcome groups separately, and treat assigning probability 1 as a training approximation. The first readout used eight draws per successful checkpoint. The twenty-draw check has since finished. [Initial label results](dec09_k20_label_ablation.md) · [Completed twenty-draw check](dec11_k20_label_ablation.md)

## Arm-command jerk

Jerk uses changes in the six executed arm commands over the 24 steps preceding a decision. It is available on both policies, including OFT where overlapping chunk consistency is unavailable. The full history begins at step 24. The broader same-task, same-collection, same-step early ranking gave 62.1% for OFT and 47.6% for π0.5. The earlier 70.2% is the result on the 47 selected pilot pairs.

Early-window K20 Brier on OFT was 0.1999 for jerk, 0.2082 for elapsed time, and 0.2135 for progress. Elapsed time had the lower error over the whole window and on π0.5. Keep jerk as an action reference and carry its timing results alongside those for progress and the existing learned signals. [Jerk evaluation](dec09_command_jerk.md)

## A figure for the spec

Use the same rows of signal families in two panels. One panel scores warnings before the replay-defined point of no return. The other scores warnings before the first available automatic failure event. Use the same realized episode false-alarm budget where scores permit it, report the actual rates and denominators, and give median lead time alongside recall. Keep the spec's video check separate so readers can distinguish a simulator event proxy from a verified visible event.

The pairing matters in the data. Among replay-checked OFT failures with a positive 50% cutoff and a strict automatic onset, 34 of 48 onsets came after the cutoff and 14 came before it. For π0.5, 11 of 20 came after, seven came before, and two coincided. Put the original-outcome score split in an evaluation section and keep the two targets as the paper's main comparison. [Paired timing counts](dec09_target_timing.md)
