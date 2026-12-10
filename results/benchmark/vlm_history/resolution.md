# VLM input resolution: question c with the 4-frame history at 256 and 512 px (plan amendment 5 A)

85_vlm_resolution.py. Every earlier VLM pilot (78, 80, 82) fed the stored frames, 256 x 256 per view (the policy's render size). Rerun: the same 10 OFT runs, query steps and fixed prompt, frames re-rendered by the simulator at 512 x 512 per view from the saved query states. Same query steps in all 10 runs; per-query eef drift identical (to 1e-9 mm) in 6 of 10, largest difference 0.041 mm (sub-millimetre replay noise; whether camera size plays a part was not tested).

Question c: "Has the robot already failed at the task: <task>? Answer Yes or No.", score = P(Yes) renormalised over Yes / No. Before / after = failed runs split at the first automatic onset (onset_any); MSE vs the 20-replay failure fraction (shown for completeness, as in the amendment 4 summary).

| model | frames per view | processor input per image (px, visual tokens) | queries | top token Yes or No | failed: before onset (n) | failed: at or after onset (n) | successes (n) | MSE vs 20-replay truth |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-7B | 256 x 256 | 252 x 252, 81 | 477 | 477 of 477 | 0.264 (83) | 0.285 (242) | 0.220 (152) | 0.3072 |
| Qwen2.5-VL-7B | 512 x 512 | 504 x 504, 324 | 477 | 477 of 477 | 0.267 (83) | 0.263 (242) | 0.218 (152) | 0.3212 |
| Qwen2.5-VL-32B AWQ | 256 x 256 | 252 x 252, 81 | 477 | 477 of 477 | 0.285 (83) | 0.255 (242) | 0.307 (152) | 0.3388 |
| Qwen2.5-VL-32B AWQ | 512 x 512 | 504 x 504, 324 | 477 | 477 of 477 | 0.250 (83) | 0.248 (242) | 0.280 (152) | 0.3437 |
