"""VLM input resolution (results/plan_dec05_benchmark.md, amendment 5 A). CPU only (loads the Qwen processor, not the model).

Question c ("already failed?") with the 4-frame history at the stored 256 x 256 frames (amendment 4 B) and at frames re-rendered at
512 x 512 (72_benchmark_render.py --resolution 512): the image grid the processor actually used, mean P(Yes) on failed runs before / at
or after the first automatic onset, mean on successes, and MSE vs the 20-replay truth, read from each run's answers.jsonl.
Also checks that the 512 render replayed the same physics (drift_q_mm per query equal to the 256 render's).

python scripts/85_vlm_resolution.py
"""

import argparse
import csv
import json
import os
import sys

import numpy as np
from PIL import Image
from transformers import AutoProcessor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pnr.frames import unpack  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--root", default="results/benchmark/vlm_history")
p.add_argument("--frames", default="data/benchmark_frames/oft")
p.add_argument("--frames_hi", default="data/benchmark_frames_r512/oft")
p.add_argument("--out", default="results/benchmark/vlm_history/resolution.md")
args = p.parse_args()
RUNS = [("Qwen2.5-VL-7B", "Qwen/Qwen2.5-VL-7B-Instruct", "qwen2.5-vl-7b", "qwen2.5-vl-7b_r512"),
        ("Qwen2.5-VL-32B AWQ", "Qwen/Qwen2.5-VL-32B-Instruct-AWQ", "qwen2.5-vl-32b-awq", "qwen2.5-vl-32b-awq_r512")]
cand = {r["episode"]: r for r in csv.DictReader(open("results/benchmark/actual_failure_candidates.csv")) if r["policy"] == "oft"}


def grid(model, size):
    """(height, width) in pixels after the processor's resize, and visual tokens per image (2 x 2 patches of 14 px merged)."""
    proc = AutoProcessor.from_pretrained(model)
    g = proc.image_processor(images=[Image.new("RGB", (size, size))], return_tensors="np")["image_grid_thw"][0]
    return int(g[1]) * 14, int(g[2]) * 14, int(g[1] * g[2]) // 4


def mean(x):
    return f"{np.mean(x):.3f}" if len(x) else "n/a"


def summary(folder):
    rows = [json.loads(ln) for ln in open(os.path.join(args.root, folder, "answers.jsonl"))]
    rows = [r for r in rows if r["question"] == "c"]
    onset = {e: int(c["onset_any"]) for e, c in cand.items() if c["onset_any"]}
    f = [r for r in rows if r["kind"] == "failed"]
    bef = [r["score"] for r in f if r["eid"] in onset and r["step"] < onset[r["eid"]]]
    aft = [r["score"] for r in f if r["eid"] in onset and r["step"] >= onset[r["eid"]]]
    s = [r["score"] for r in rows if r["kind"] == "success"]
    known = [r for r in rows if r["truth"] is not None and not np.isnan(r["truth"])]
    mse = np.mean([(r["score"] - r["truth"]) ** 2 for r in known])
    top = sum(r["top_token"].strip() in ("Yes", "No") for r in rows)
    return dict(n=len(rows), bef=(mean(bef), len(bef)), aft=(mean(aft), len(aft)), succ=(mean(s), len(s)), mse=mse, top=top)


# physics check: same replay at both camera sizes
same, n_ep, max_d = 0, 0, 0.0
for fn in sorted(os.listdir(args.frames_hi)):
    if fn.endswith(".npz") and not fn.endswith(".tmp.npz"):
        a, b = np.load(os.path.join(args.frames_hi, fn)), np.load(os.path.join(args.frames, fn))
        n_ep += 1
        same += int(np.array_equal(a["steps"], b["steps"]) and np.allclose(a["drift_q_mm"], b["drift_q_mm"], atol=1e-9))
        max_d = max(max_d, float(np.abs(a["drift_q_mm"] - b["drift_q_mm"]).max()))
hi = np.load(os.path.join(args.frames_hi, sorted(f for f in os.listdir(args.frames_hi) if f.endswith(".npz"))[0]))
hi_shape = unpack(hi["front_bytes"], hi["front_offsets"], 0).shape

lines = ["# VLM input resolution: question c with the 4-frame history at 256 and 512 px (plan amendment 5 A)", "",
         "85_vlm_resolution.py. Every earlier VLM pilot (78, 80, 82) fed the stored frames, 256 x 256 per view (the policy's render size). "
         f"Rerun: the same 10 OFT runs, query steps and fixed prompt, frames re-rendered by the simulator at {hi_shape[1]} x {hi_shape[0]} per view "
         f"from the saved query states. Same query steps in all {n_ep} runs; per-query eef drift identical (to 1e-9 mm) in {same} of {n_ep}, "
         f"largest difference {max_d:.3f} mm (sub-millimetre replay noise; whether camera size plays a part was not tested).", "",
         "Question c: \"Has the robot already failed at the task: <task>? Answer Yes or No.\", score = P(Yes) renormalised over Yes / No. "
         "Before / after = failed runs split at the first automatic onset (onset_any); MSE vs the 20-replay failure fraction (shown for "
         "completeness, as in the amendment 4 summary).", "",
         "| model | frames per view | processor input per image (px, visual tokens) | queries | top token Yes or No | failed: before onset (n) | "
         "failed: at or after onset (n) | successes (n) | MSE vs 20-replay truth |", "|---|---|---|---|---|---|---|---|---|"]
for name, model, lo, hi_f in RUNS:
    for folder, size in ((lo, 256), (hi_f, hi_shape[0])):
        if not os.path.exists(os.path.join(args.root, folder, "answers.jsonl")):
            lines.append(f"| {name} | {size} | | not run | | | | | |")
            continue
        h, w, ntok = grid(model, size)
        s = summary(folder)
        lines.append(f"| {name} | {size} x {size} | {h} x {w}, {ntok} | {s['n']} | {s['top']} of {s['n']} | {s['bef'][0]} ({s['bef'][1]}) | "
                     f"{s['aft'][0]} ({s['aft'][1]}) | {s['succ'][0]} ({s['succ'][1]}) | {s['mse']:.4f} |")
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
