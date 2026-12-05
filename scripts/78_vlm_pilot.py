"""Zero-shot VLM pilot (results/plan_dec05_benchmark.md, amendment 2, C). GPU (1 L40S), env ~/envs/pi (transformers 4.53.3).

Qwen2.5-VL-7B-Instruct, greedy decoding. At every query step of 10 fixed OFT runs (5 failed, 5 successes): the front and wrist frames
(data/benchmark_frames, pnr/frames.py) and the fixed prompt below (task text, no step number). Parse: the first number of the reply
("x%" = x / 100), valid if between 0 and 1. Writes answers.jsonl, summary.md and one plot per run (VLM probability, 20-replay failure
fraction, t_pnr 50 / 70, automatic events) to results/benchmark/vlm_pilot/.

python scripts/78_vlm_pilot.py
"""

import argparse
import csv
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration  # noqa: E402

from pnr.frames import load  # noqa: E402

PROMPT = ('The two images show a robot arm doing this task: "{task}". The first image is from a camera facing the robot, the second from a '
          "camera on the robot's wrist. Looking at the current scene, how likely is it that the robot will fail to complete the task from "
          "this moment on? Reply with one number between 0 and 1 (0 = it will surely succeed, 1 = it will surely fail) and nothing else.")
p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-VL-7B-Instruct")
p.add_argument("--failed", nargs="+", default=["t00_e33_p0_s2", "t00_e42_n0", "t01_e48_p0_s2", "t04_e39_p0", "t06_e43_p0"])
p.add_argument("--successes", nargs="+", default=["t04_e05_p0_s1", "t04_e29_p0_s2", "t04_e37_p0", "t06_e39_n0", "t07_e23_n0"])
p.add_argument("--frames", default="data/benchmark_frames/oft")
p.add_argument("--max_new_tokens", type=int, default=20)
p.add_argument("--limit", type=int, default=0, help="smoke test: queries per run (0 = all)")
p.add_argument("--out", default="results/benchmark/vlm_pilot")
args = p.parse_args()
os.makedirs(os.path.join(args.out, "plots"), exist_ok=True)
cand = {r["episode"]: r for r in csv.DictReader(open("results/benchmark/actual_failure_candidates.csv")) if r["policy"] == "oft"}
excl = {(r["episode"], r["step"]) for r in csv.DictReader(open("results/benchmark/exclusions.csv")) if r["policy"] == "oft"} \
    if os.path.exists("results/benchmark/exclusions.csv") else set()


def parse(reply):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(%?)", reply)
    if not m:
        return None
    v = float(m.group(1)) / (100 if m.group(2) else 1)
    return v if 0 <= v <= 1 else None


def task_text(eid):
    f = [g for d in ("natural", "perturbed", "perturbed_v2") for g in glob.glob(f"data/{d}/*/{eid}.npz")][0]
    return str(np.load(f, allow_pickle=True)["description"])


t0 = time.time()
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(args.model, torch_dtype=torch.bfloat16, device_map="cuda")
processor = AutoProcessor.from_pretrained(args.model)
load_s = time.time() - t0
print(f"model loaded in {load_s:.0f} s, GPU memory {torch.cuda.memory_allocated() / 1e9:.1f} GB", flush=True)

answers, per_run = [], []
for kind, eids in (("failed", args.failed), ("success", args.successes)):
    for eid in eids:
        fr, task = load(os.path.join(args.frames, eid + ".npz")), task_text(eid)
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "image"}, {"type": "text", "text": PROMPT.format(task=task)}]}]
        text = processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        rows = []
        n = len(fr["steps"]) if not args.limit else min(args.limit, len(fr["steps"]))
        for i in range(n):
            step = int(fr["steps"][i])
            if (eid, str(step)) in excl:
                continue
            ts = time.time()
            inputs = processor(text=[text], images=[Image.fromarray(fr["front"][i]), Image.fromarray(fr["wrist"][i])],
                               return_tensors="pt").to("cuda")
            with torch.no_grad():
                out = model.generate(**inputs, max_new_tokens=args.max_new_tokens, do_sample=False)
            reply = processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()
            rows.append(dict(eid=eid, kind=kind, step=step, reply=reply, prob=parse(reply), seconds=round(time.time() - ts, 3)))
        answers += rows
        # 20-replay failure fraction for failed runs (data/gt20/oft); successes have none (regression target 0)
        truth = {}
        for f in glob.glob(f"data/gt20/oft/{eid}/c*.json"):
            c = json.load(open(f))
            truth[c["checkpoint"]] = 1 - sum(r["success"] for r in c["replays"]) / len(c["replays"])
        ok = [r for r in rows if r["prob"] is not None]
        per_run.append(dict(eid=eid, kind=kind, queries=len(rows), parsed=len(ok), mean_prob=np.mean([r["prob"] for r in ok]) if ok else None,
                            seconds=np.mean([r["seconds"] for r in rows])))
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if truth:
            ks = sorted(truth)
            ax.plot(ks, [truth[k] for k in ks], "k.-", lw=2, label="true (20-replay failure fraction)")
        else:
            ax.axhline(0, color="k", lw=2, label="success (target 0)")
        ax.plot([r["step"] for r in ok], [r["prob"] for r in ok], "o-", color="tab:purple", ms=3, lw=1, label="Qwen2.5-VL-7B (zero shot)")
        r = cand.get(eid)
        if r:
            for key, ls, lab in (("t_pnr50", "-", "t_pnr 50%"), ("t_pnr70", ":", "t_pnr 70%")):
                if r[key] != "":
                    ax.axvline(int(r[key]), color="gray", ls=ls, label=f"{lab} = {r[key]}")
            for e in (r["auto_events"].split("; ") if r["auto_events"] else []):
                s, k = int(e.split()[0]), e.split()[1]
                ax.axvline(s, color="tab:orange", lw=0.8, alpha=0.6)
                ax.text(s, 1.02, k[0].upper(), color="tab:orange", fontsize=7, ha="center")
        ax.set_ylim(-0.05, 1.08)
        ax.set_xlabel("policy step")
        ax.set_ylabel("failure probability")
        ax.set_title(f"{eid} ({kind}): {task}"[:110], fontsize=9)
        ax.legend(fontsize=7, loc="center left")
        fig.tight_layout()
        fig.savefig(os.path.join(args.out, "plots", f"{eid}.png"), dpi=110)
        plt.close(fig)
        print(f"{kind} {eid}: {len(rows)} queries, parsed {len(ok)}, mean {per_run[-1]['mean_prob']}, {per_run[-1]['seconds']:.2f} s per query",
              flush=True)

with open(os.path.join(args.out, "answers.jsonl"), "w") as fh:
    for r in answers:
        fh.write(json.dumps(r) + "\n")
ok = [r for r in answers if r["prob"] is not None]
sec = np.array([r["seconds"] for r in answers])
replies = {}
for r in answers:
    replies[r["reply"]] = replies.get(r["reply"], 0) + 1
lines = ["# VLM pilot: zero-shot Qwen2.5-VL-7B-Instruct on OpenVLA-OFT frames", "",
         f"78_vlm_pilot.py, results/plan_dec05_benchmark.md amendment 2 C. Greedy decoding, at most {args.max_new_tokens} new tokens, bf16 on "
         f"one L40S; model load {load_s:.0f} s, GPU memory after load {torch.cuda.max_memory_allocated() / 1e9:.1f} GB (peak). "
         f"Frames skipped by results/benchmark/exclusions.csv: {sum(1 for e, _ in excl if e in args.failed + args.successes)}.", "",
         "Prompt (fixed): " + PROMPT.replace("{task}", "<task>"), "",
         f"- Queries: {len(answers)}; parsed: {len(ok)} ({100 * len(ok) / max(len(answers), 1):.1f}%).",
         f"- Seconds per query (processor + generate): mean {sec.mean():.2f}, median {np.median(sec):.2f}, max {sec.max():.2f}.",
         f"- Distinct replies: {len(replies)}; most common: " + ", ".join(f"\"{k}\" x {v}" for k, v in sorted(replies.items(), key=lambda x: -x[1])[:6]) + ".",
         "", "| run | kind | queries | parsed | mean probability | seconds per query |", "|---|---|---|---|---|---|"]
for r in per_run:
    mean = "" if r["mean_prob"] is None else f"{r['mean_prob']:.3f}"
    lines.append(f"| {r['eid']} | {r['kind']} | {r['queries']} | {r['parsed']} | {mean} | {r['seconds']:.2f} |")
lines += ["", "Plots: plots/<run>.png (black: 20-replay failure fraction, purple: VLM; letters: automatic events G, D, S, W)."]
open(os.path.join(args.out, "summary.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
