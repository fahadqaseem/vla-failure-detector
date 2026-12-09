"""Causal variation in the second difference of executed arm commands."""

import numpy as np


def arm_command_jerk(actions, query_steps, window=24):
    """Return mean L2 second difference over the commands preceding each query.

    The first six channels are the arm. The gripper is excluded. A query
    without three preceding commands has no measured score. At early queries
    with at least three commands the available part of the window is used.
    """
    actions = np.asarray(actions)
    query_steps = np.asarray(query_steps)
    if actions.ndim != 2 or actions.shape[1] < 6 or not np.issubdtype(query_steps.dtype, np.integer):
        raise ValueError("Expected a 2D command array and integer query steps")
    if query_steps.ndim != 1 or np.any(query_steps < 0) or np.any(query_steps > len(actions)) or window < 3:
        raise ValueError("Query steps must be in the executed trajectory and the window must span three commands")

    second_differences = np.diff(actions[:, :6].astype(np.float64), n=2, axis=0)
    magnitudes = np.linalg.norm(second_differences, axis=1)
    scores = np.full(len(query_steps), np.nan, dtype=np.float32)
    for index, step in enumerate(query_steps):
        start = max(0, step - window)
        if step - start >= 3:
            scores[index] = magnitudes[start:step - 2].mean()
    return scores
