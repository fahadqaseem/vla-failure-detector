# Timing of two benchmark targets

The same trajectory can have an automatic failure candidate and a replay-defined loss of recoverability at different times. We paired cutoff and event labels by episode for the replay-checked OpenVLA-OFT cohort and the screened π0.5 cohort. The upstream labels are automatic. The stricter simulator label uses the first strict drop or sustained placement regression where one is available.

The table uses the 720-step replay deadline and the archived 50% cutoff. A positive cutoff is compared with the event step or its eight-step interval. We show runs already below the criterion from the first checkpoint separately. The lag is the median event step minus cutoff among runs with a positive cutoff and measured event.

| Policy | Event label | Labeled failures | Before cutoff | After cutoff | On or across cutoff | Cutoff at step 0 | Cutoff undefined | Median lag |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OpenVLA-OFT | Strict drop or placement regression | 16/116 | 2 | 12 | 1 | 1 | 0 | 56 steps |
| OpenVLA-OFT | Upstream broad onset | 114/116 | 21 | 35 | 1 | 57 | 0 | 48 steps |
| OpenVLA-OFT | Upstream strict onset | 101/116 | 14 | 34 | 0 | 53 | 0 | 56.0 steps |
| π0.5 | Strict drop or placement regression | 8/37 | 2 | 6 | 0 | 0 | 0 | 48.0 steps |
| π0.5 | Upstream broad onset | 37/37 | 11 | 15 | 2 | 9 | 0 | 32.0 steps |
| π0.5 | Upstream strict onset | 24/37 | 7 | 11 | 2 | 4 | 0 | 64.0 steps |

Use this paired view alongside separate target tables. The automatic onset rules cover different episodes, so the denominator belongs next to every reported recall. The timing comparisons concern measured simulator events and replay outcomes. The spec's sampled video check is a separate validation of how often the automatic labels match visible onset.

[Counts for both cutoffs and replay deadlines](dec09_target_timing.csv)
