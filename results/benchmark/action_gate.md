# Replay-gate check at every checkpoint (OpenVLA-OFT)

75_action_gate.py: restore_query at every recorded query, the policy once without noise, its 8 processed actions vs the recorded ones. A checkpoint passes if the largest arm difference is at most 0.05 (replay noise sigma) and the gripper commands are the same; a run passes if every checkpoint passes. Hidden cosine = recorded vs re-computed features_mean.

| run | role | task | checkpoints | failing | first failing step | largest arm difference | median arm difference | lowest hidden cosine | result |
|---|---|---|---|---|---|---|---|---|---|
| t09_e25_n0 | run | 9 | 65 | 17 | 0 | 0.2538 | 0.0316 | 0.9633 | FAIL |
| t05_e20_p0 | run | 5 | 65 | 16 | 104 | 0.1154 | 0.0222 | 0.9493 | FAIL |
| t00_e00_p0_s1 | control | 0 | 65 | 0 | None | 0.0100 | 0.0000 | 0.9998 | pass |
| t04_e00_p0_s2 | control | 4 | 65 | 0 | None | 0.0025 | 0.0000 | 1.0000 | pass |

t09_e25_n0 failing checkpoints (step: arm difference, gripper same, hidden cosine): 0: 0.050, True, 0.983, 96: 0.012, False, 0.999, 128: 0.254, True, 0.963, 136: 0.194, True, 0.976, 144: 0.100, True, 0.989, 152: 0.144, True, 0.967, 168: 0.059, True, 0.973, 176: 0.077, True, 0.975, 184: 0.062, True, 0.977, 192: 0.066, True, 0.971, 304: 0.052, True, 0.989, 336: 0.061, True, 0.991, 360: 0.054, True, 0.988, 368: 0.059, True, 0.990, 408: 0.055, True, 0.993, 488: 0.074, True, 0.982, 512: 0.054, True, 0.980

t05_e20_p0 failing checkpoints (step: arm difference, gripper same, hidden cosine): 104: 0.064, True, 0.996, 176: 0.005, False, 1.000, 288: 0.081, True, 0.983, 312: 0.061, False, 0.982, 336: 0.093, True, 0.951, 344: 0.066, True, 0.968, 384: 0.066, True, 0.994, 400: 0.080, True, 0.960, 416: 0.078, False, 0.964, 432: 0.073, True, 0.949, 440: 0.102, False, 0.967, 448: 0.073, False, 0.981, 456: 0.026, False, 0.998, 464: 0.115, False, 0.962, 472: 0.085, True, 0.968, 480: 0.056, True, 0.989
