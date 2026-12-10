"""VLM with a 4-frame history (results/plan_dec05_benchmark.md, amendment 4 B). GPU (1 L40S), env ~/envs/pi.

Zero shot, the same 10 OFT runs and frames as 78 / 80. At each query step: the current and the 3 previous query frames (fewer at the start,
no padding), oldest first, front then wrist per moment, then a fixed context sentence and one of two questions. One forward pass;
P(Yes) = exp(l_Yes) / (exp(l_Yes) + exp(l_No)) at the first answer token; score = P(Yes) for both questions.
(c) actual failure (AHA setting), (b) point of no return. Writes answers.jsonl, summary.md and plots/ to --out.

python scripts/82_vlm_history.py --model Qwen/Qwen2.5-VL-7B-Instruct --out results/benchmark/vlm_history/qwen2.5-vl-7b
python scripts/82_vlm_history.py --model Qwen/Qwen2.5-VL-32B-Instruct-AWQ --dtype float16 --out results/benchmark/vlm_history/qwen2.5-vl-32b-awq
"""

import argparse
import csv
import glob
import json
import os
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

CONTEXT = ('The images show a robot arm doing this task: "{task}". They are the most recent moments of the run (up to 4, 8 policy steps '
           "apart), oldest first; for each moment the first image is from a camera facing the robot and the second from a camera on the "
           "robot's wrist. ")
QUESTIONS = {"c": "Has the robot already failed at the task: {task}? Answer Yes or No.",
             "b": "Has the robot made a mistake it cannot recover from? Answer Yes or No."}
NAMES = {"c": "c: already failed? (AHA)", "b": "b: unrecoverable mistake? (PNR)"}
p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-VL-7B-Instruct")
p.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16"])
p.add_argument("--history", type=int, default=4, help="moments per query (current + previous)")
p.add_argument("--failed", nargs="+", default=["t00_e33_p0_s2", "t00_e42_n0", "t01_e48_p0_s2", "t04_e39_p0", "t06_e43_p0"])
p.add_argument("--successes", nargs="+", default=["t04_e05_p0_s1", "t04_e29_p0_s2", "t04_e37_p0", "t06_e39_n0", "t07_e23_n0"])
p.add_argument("--frames", default="data/benchmark_frames/oft")
p.add_argument("--limit", type=int, default=0, help="smoke test: queries per run (0 = all)")
p.add_argument("--questions", nargs="+", default=["c", "b"], choices=["c", "b"], help="plan amendment 5 A reruns only c")
p.add_argument("--out", required=True)
args = p.parse_args()
QUESTIONS = {k: QUESTIONS[k] for k in args.questions}
os.makedirs(os.path.join(args.out, "plots"), exist_ok=True)
cand = {r["episode"]: r for r in csv.DictReader(open("results/benchmark/actual_failure_candidates.csv")) if r["policy"] == "oft"}
ex = list(csv.DictReader(open("results/benchmark/exclusions.csv")))
excl = {(r["episode"], r["step"]) for r in ex if r["policy"] == "oft" and r["scope"] == "frame"}
gate_out = {r["episode"] for r in ex if r["policy"] == "oft" and r["scope"] == "run"}


def task_text(eid):
    f = [g for d in ("natural", "perturbed", "perturbed_v2") for g in glob.glob(f"data/{d}/*/{eid}.npz")][0]
    return str(np.load(f, allow_pickle=True)["description"])


def truth_of(eid, kind, steps):
    if kind == "success":
        return {s: 0.0 for s in steps}
    t = {}
    for f in glob.glob(f"data/gt20/oft/{eid}/c*.json"):
        c = json.load(open(f))
        t[c["checkpoint"]] = 1 - sum(r["success"] for r in c["replays"]) / len(c["replays"])
    return {s: t.get(s, np.nan) for s in steps}


t0 = time.time()
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(args.model, torch_dtype=getattr(torch, args.dtype), device_map="cuda")
processor = AutoProcessor.from_pretrained(args.model)
load_s, mem_load = time.time() - t0, torch.cuda.memory_allocated() / 1e9
tok = processor.tokenizer
ids = {w: tok.encode(w, add_special_tokens=False) for w in ("Yes", "No")}
assert all(len(v) == 1 for v in ids.values()), f"Yes / No are not single tokens: {ids}"
YES, NO = ids["Yes"][0], ids["No"][0]
print(f"{args.model} loaded in {load_s:.0f} s, {mem_load:.1f} GB; token ids Yes {YES}, No {NO}", flush=True)

answers = []
for kind, eids in (("failed", args.failed), ("success", args.successes)):
    for eid in eids:
        fr, task = load(os.path.join(args.frames, eid + ".npz")), task_text(eid)
        n = len(fr["steps"]) if not args.limit else min(args.limit, len(fr["steps"]))
        steps = [int(s) for s in fr["steps"][:n]]
        truth = truth_of(eid, kind, steps)
        for key, q in QUESTIONS.items():
            for i, step in enumerate(steps):
                if (eid, str(step)) in excl:
                    continue
                hist = list(range(max(0, i - args.history + 1), i + 1))
                imgs = [Image.fromarray(fr[v][j]) for j in hist for v in ("front", "wrist")]
                msgs = [{"role": "user", "content": [{"type": "image"} for _ in imgs] + [{"type": "text", "text": (CONTEXT + q).format(task=task)}]}]
                text = processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
                ts = time.time()
                inputs = processor(text=[text], images=imgs, return_tensors="pt").to("cuda")
                with torch.no_grad():
                    logits = model(**inputs).logits[0, -1].float()
                p_yes = float(torch.softmax(logits[[YES, NO]], -1)[0])
                answers.append(dict(eid=eid, kind=kind, question=key, step=step, moments=len(hist), p_yes=p_yes, score=p_yes,
                                    top_token=tok.decode([int(logits.argmax())]), truth=truth[step], seconds=round(time.time() - ts, 3)))
        print(f"{kind} {eid}: done, {n} queries per question", flush=True)

with open(os.path.join(args.out, "answers.jsonl"), "w") as fh:
    for r in answers:
        fh.write(json.dumps(r) + "\n")


def mean(x):
    return f"{np.mean(x):.3f}" if len(x) else "n/a"


def mse(rows):
    r = [(x["score"] - x["truth"]) ** 2 for x in rows if not np.isnan(x["truth"])]
    return f"{np.mean(r):.4f} ({len(r)})" if r else "n/a"


def onset(eid):
    r = cand.get(eid)
    return int(r["onset_any"]) if r and r["onset_any"] != "" else None


sec = np.array([r["seconds"] for r in answers])
used = set(args.failed + args.successes)
lines = [f"# VLM with a 4-frame history: {args.model}, zero shot, OpenVLA-OFT frames", "",
         f"82_vlm_history.py, results/plan_dec05_benchmark.md amendment 4 B. {args.dtype} on one L40S; model load {load_s:.0f} s, GPU memory "
         f"after load {mem_load:.1f} GB, peak {torch.cuda.max_memory_allocated() / 1e9:.1f} GB. Input: the current and up to {args.history - 1} "
         "previous query frames (front + wrist each, oldest first). One forward pass; P(Yes) renormalised over the Yes / No tokens; score = "
         f"P(Yes). Frames skipped by exclusions.csv: {sum(1 for e, _ in excl if e in used)}. Runs among the 10 that fail the replay-gate "
         f"check: {', '.join(sorted(gate_out & used)) or 'none'}.", "",
         "Context (fixed): " + CONTEXT.replace("{task}", "<task>").strip(), ""]
for key, q in QUESTIONS.items():
    lines.append(f"- ({key}) {q.replace('{task}', '<task>')}  score = P(Yes)")
lines += ["", f"Seconds per query (processor + one forward pass): mean {sec.mean():.2f}, median {np.median(sec):.2f}, max {sec.max():.2f}; "
          f"queries {len(answers)} ({len(answers) // len(QUESTIONS)} per question).", "",
          "Before / after onset: failed runs only, split at the first automatic onset event (onset_any in actual_failure_candidates.csv); "
          "after = at or after that step.", "",
          "| question | top token Yes or No | P(Yes) min / median / max | failed: mean before onset (n) | failed: mean at or after onset (n) | "
          "successes: mean (n) | MSE vs 20-replay truth, all | failed | successes |", "|---|---|---|---|---|---|---|---|---|"]
for key in QUESTIONS:
    rows = [r for r in answers if r["question"] == key]
    f, s = [r for r in rows if r["kind"] == "failed"], [r for r in rows if r["kind"] == "success"]
    bef = [r["score"] for r in f if onset(r["eid"]) is not None and r["step"] < onset(r["eid"])]
    aft = [r["score"] for r in f if onset(r["eid"]) is not None and r["step"] >= onset(r["eid"])]
    py = np.array([r["p_yes"] for r in rows])
    yn = sum(r["top_token"].strip() in ("Yes", "No") for r in rows)
    lines.append(f"| {key} | {yn} of {len(rows)} ({100 * yn / len(rows):.1f}%) | {py.min():.3f} / {np.median(py):.3f} / {py.max():.3f} | "
                 f"{mean(bef)} ({len(bef)}) | {mean(aft)} ({len(aft)}) | {mean([r['score'] for r in s])} ({len(s)}) | {mse(rows)} | {mse(f)} | {mse(s)} |")
lines += ["", "MSE is the point-of-no-return comparison (question b); for question c it is shown only for completeness, its target is the "
          "actual failure, not the replay fraction.", "",
          "| run | kind | first onset step (event) | t_pnr 50 / 70 | " + " | ".join(f"{k}: before / after onset" for k in QUESTIONS) + " |",
          "|---|---|---|---|" + "---|" * len(QUESTIONS)]
for eid in args.failed + args.successes:
    rows = [r for r in answers if r["eid"] == eid]
    if not rows:
        continue
    o, r0 = onset(eid), cand.get(eid, {})
    cells = []
    for key in QUESTIONS:
        rk = [r["score"] for r in rows if r["question"] == key and (o is None or r["step"] < o)]
        ra = [r["score"] for r in rows if r["question"] == key and o is not None and r["step"] >= o]
        cells.append(f"{mean(rk)} / {mean(ra)}")
    ostr = "" if o is None else f"{o} ({r0.get('onset_any_event', '')})"
    lines.append(f"| {eid} | {rows[0]['kind']} | {ostr} | "
                 f"{r0.get('t_pnr50', '')} / {r0.get('t_pnr70', '')} | " + " | ".join(cells) + " |")
lines += ["", "Successes have no onset: their whole run is in the before column. Plots: plots/<run>.png (black: 20-replay failure fraction "
          "or success target 0; green: question c; red: question b; gray lines: t_pnr 50 / 70; orange: automatic events, thick = first onset)."]
open(os.path.join(args.out, "summary.md"), "w").write("\n".join(lines) + "\n")

for eid in args.failed + args.successes:
    rows = [r for r in answers if r["eid"] == eid]
    if not rows:
        continue
    kind = rows[0]["kind"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    tr = sorted({(r["step"], r["truth"]) for r in rows if not np.isnan(r["truth"])})
    ax.plot([s for s, _ in tr], [v for _, v in tr], "k.-", lw=2,
            label="true (20-replay failure fraction)" if kind == "failed" else "success (target 0)")
    for key, col in (("c", "tab:green"), ("b", "tab:red")):
        rk = [r for r in rows if r["question"] == key]
        ax.plot([r["step"] for r in rk], [r["score"] for r in rk], "o-", color=col, ms=3, lw=1, label=NAMES[key] + ", P(Yes)")
    r = cand.get(eid)
    if r:
        for k, ls, lab in (("t_pnr50", "-", "t_pnr 50%"), ("t_pnr70", ":", "t_pnr 70%")):
            if r[k] != "":
                ax.axvline(int(r[k]), color="gray", ls=ls, label=f"{lab} = {r[k]}")
        for e in (r["auto_events"].split("; ") if r["auto_events"] else []):
            s, k = int(e.split()[0]), e.split()[1]
            ax.axvline(s, color="tab:orange", lw=2.5 if s == onset(eid) else 0.8, alpha=0.6)
            ax.text(s, 1.02, k[0].upper(), color="tab:orange", fontsize=7, ha="center")
        if onset(eid) is not None:
            ax.plot([], [], color="tab:orange", lw=2.5, label=f"first onset = {onset(eid)} ({r['onset_any_event']})")
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("policy step")
    ax.set_ylabel("P(Yes)")
    ax.set_title(f"{eid} ({kind}), {os.path.basename(args.model)}, 4-frame history, zero shot"[:110], fontsize=9)
    ax.legend(fontsize=7, loc="center left")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "plots", f"{eid}.png"), dpi=110)
    plt.close(fig)
print("\n".join(lines))
