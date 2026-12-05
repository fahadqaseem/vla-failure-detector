"""VLM pilot v2: yes/no token probability (results/plan_dec05_benchmark.md, amendment 3 C). GPU (1 L40S), env ~/envs/pi.

Qwen2.5-VL-7B-Instruct, zero shot, the same 10 OFT runs and frames as 78_vlm_pilot.py. One forward pass per query and prompt; from the
logits of the first answer token, P(Yes) = exp(l_Yes) / (exp(l_Yes) + exp(l_No)). Prompt a: score = 1 - P(Yes); prompt b: score = P(Yes).
Truth: 20-replay failure fraction at the checkpoints of failed runs (data/gt20/oft), 0 at every query of a success (as the regression).
Writes answers.jsonl, summary.md and one plot per run (both prompts) to results/benchmark/vlm_yesno/.

python scripts/80_vlm_yesno.py            (smoke: --limit 3 --out data/benchmark_smoke_vlm_yesno)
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

CONTEXT = ('The two images show a robot arm doing this task: "{task}". The first image is from a camera facing the robot, the second from a '
           "camera on the robot's wrist. ")
PROMPTS = {"a": "Will the robot still complete the task: {task}? Answer Yes or No.",   # score = 1 - P(Yes)
           "b": "Has the robot made a mistake it cannot recover from? Answer Yes or No."}  # score = P(Yes)
p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-VL-7B-Instruct")
p.add_argument("--failed", nargs="+", default=["t00_e33_p0_s2", "t00_e42_n0", "t01_e48_p0_s2", "t04_e39_p0", "t06_e43_p0"])
p.add_argument("--successes", nargs="+", default=["t04_e05_p0_s1", "t04_e29_p0_s2", "t04_e37_p0", "t06_e39_n0", "t07_e23_n0"])
p.add_argument("--frames", default="data/benchmark_frames/oft")
p.add_argument("--limit", type=int, default=0, help="smoke test: queries per run (0 = all)")
p.add_argument("--out", default="results/benchmark/vlm_yesno")
args = p.parse_args()
os.makedirs(os.path.join(args.out, "plots"), exist_ok=True)
cand = {r["episode"]: r for r in csv.DictReader(open("results/benchmark/actual_failure_candidates.csv")) if r["policy"] == "oft"}
excl = {(r["episode"], r["step"]) for r in csv.DictReader(open("results/benchmark/exclusions.csv")) if r["policy"] == "oft" and r["scope"] == "frame"}
gate_out = {r["episode"] for r in csv.DictReader(open("results/benchmark/exclusions.csv")) if r["policy"] == "oft" and r["scope"] == "run"}


def task_text(eid):
    f = [g for d in ("natural", "perturbed", "perturbed_v2") for g in glob.glob(f"data/{d}/*/{eid}.npz")][0]
    return str(np.load(f, allow_pickle=True)["description"])


def truth_of(eid, kind, steps):
    """20-replay failure fraction at each step of a failed run (NaN where no checkpoint); 0 everywhere for a success."""
    if kind == "success":
        return {s: 0.0 for s in steps}
    t = {}
    for f in glob.glob(f"data/gt20/oft/{eid}/c*.json"):
        c = json.load(open(f))
        t[c["checkpoint"]] = 1 - sum(r["success"] for r in c["replays"]) / len(c["replays"])
    return {s: t.get(s, np.nan) for s in steps}


t0 = time.time()
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(args.model, torch_dtype=torch.bfloat16, device_map="cuda")
processor = AutoProcessor.from_pretrained(args.model)
load_s = time.time() - t0
tok = processor.tokenizer
ids = {w: tok.encode(w, add_special_tokens=False) for w in ("Yes", "No")}
assert all(len(v) == 1 for v in ids.values()), f"Yes / No are not single tokens: {ids}"
YES, NO = ids["Yes"][0], ids["No"][0]
print(f"model loaded in {load_s:.0f} s; token ids Yes {YES}, No {NO}", flush=True)

answers = []
for kind, eids in (("failed", args.failed), ("success", args.successes)):
    for eid in eids:
        fr, task = load(os.path.join(args.frames, eid + ".npz")), task_text(eid)
        n = len(fr["steps"]) if not args.limit else min(args.limit, len(fr["steps"]))
        steps = [int(s) for s in fr["steps"][:n]]
        truth = truth_of(eid, kind, steps)
        for key, q in PROMPTS.items():
            msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "image"},
                                                 {"type": "text", "text": (CONTEXT + q).format(task=task)}]}]
            text = processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            for i, step in enumerate(steps):
                if (eid, str(step)) in excl:
                    continue
                ts = time.time()
                inputs = processor(text=[text], images=[Image.fromarray(fr["front"][i]), Image.fromarray(fr["wrist"][i])],
                                   return_tensors="pt").to("cuda")
                with torch.no_grad():
                    logits = model(**inputs).logits[0, -1].float()
                lp = torch.log_softmax(logits, -1)
                p_yes = float(torch.softmax(logits[[YES, NO]], -1)[0])
                answers.append(dict(eid=eid, kind=kind, prompt=key, step=step, p_yes=p_yes, score=1 - p_yes if key == "a" else p_yes,
                                    top_token=tok.decode([int(logits.argmax())]), p_yes_raw=float(lp[YES].exp()), p_no_raw=float(lp[NO].exp()),
                                    truth=truth[step], seconds=round(time.time() - ts, 3)))
        print(f"{kind} {eid}: done, {n} queries per prompt", flush=True)

with open(os.path.join(args.out, "answers.jsonl"), "w") as fh:
    for r in answers:
        fh.write(json.dumps(r) + "\n")


def mse(rows):
    r = [(x["score"] - x["truth"]) ** 2 for x in rows if not np.isnan(x["truth"])]
    return (f"{np.mean(r):.4f}", len(r)) if r else ("n/a", 0)


sec = np.array([r["seconds"] for r in answers])
lines = ["# VLM pilot v2: yes/no token probability, zero-shot Qwen2.5-VL-7B-Instruct on OpenVLA-OFT frames", "",
         f"80_vlm_yesno.py, results/plan_dec05_benchmark.md amendment 3 C. One forward pass per query, bf16 on one L40S; model load {load_s:.0f} s, "
         f"peak GPU memory {torch.cuda.max_memory_allocated() / 1e9:.1f} GB. P(Yes) = exp(l_Yes) / (exp(l_Yes) + exp(l_No)) at the first answer "
         f"token. Truth: 20-replay failure fraction at the checkpoints of failed runs, 0 at every query of a success. Frames skipped by "
         f"exclusions.csv: {sum(1 for e, _ in excl if e in args.failed + args.successes)}. Runs among them that fail the replay-gate check "
         f"(exclusions.csv, at the time of this run): {', '.join(sorted(gate_out & set(args.failed + args.successes))) or 'none'}.", "",
         "Prompt text (fixed, after the context sentence " + CONTEXT.replace("{task}", "<task>").strip() + "):", ""]
for key, q in PROMPTS.items():
    lines.append(f"- ({key}) {q.replace('{task}', '<task>')}  score = {'1 - P(Yes)' if key == 'a' else 'P(Yes)'}")
lines += ["", f"Seconds per query (processor + one forward pass): mean {sec.mean():.2f}, median {np.median(sec):.2f}, max {sec.max():.2f}; "
          f"queries {len(answers)} ({len(answers) // 2} per prompt).", "",
          "| prompt | queries | top token Yes or No | P(Yes) min / median / max | MSE all (n) | MSE failed runs (n) | MSE successes (n) | "
          "mean score failed | mean score successes |", "|---|---|---|---|---|---|---|---|---|"]
for key in PROMPTS:
    rows = [r for r in answers if r["prompt"] == key]
    f, s = [r for r in rows if r["kind"] == "failed"], [r for r in rows if r["kind"] == "success"]
    py = np.array([r["p_yes"] for r in rows])
    yn = sum(r["top_token"].strip() in ("Yes", "No") for r in rows)
    lines.append(f"| {key} | {len(rows)} | {yn} ({100 * yn / len(rows):.1f}%) | {py.min():.3f} / {np.median(py):.3f} / {py.max():.3f} | "
                 "{} ({}) | {} ({}) | {} ({}) | ".format(*mse(rows), *mse(f), *mse(s))
                 + f"{np.mean([r['score'] for r in f]):.3f} | {np.mean([r['score'] for r in s]):.3f} |")
lines += ["", "MSE uses every query with a truth value (failed runs: only steps that are 20-replay checkpoints). For scale: the constant 0 "
          "predictor has MSE on failed runs = mean squared truth over the same points.", "",
          "| run | kind | prompt a mean score | prompt b mean score | MSE a | MSE b |", "|---|---|---|---|---|---|"]
for eid in args.failed + args.successes:
    ra = [r for r in answers if r["eid"] == eid and r["prompt"] == "a"]
    rb = [r for r in answers if r["eid"] == eid and r["prompt"] == "b"]
    if ra:
        lines.append(f"| {eid} | {ra[0]['kind']} | {np.mean([r['score'] for r in ra]):.3f} | {np.mean([r['score'] for r in rb]):.3f} | "
                     f"{mse(ra)[0]} | {mse(rb)[0]} |")
f_truth = [r["truth"] ** 2 for r in answers if r["prompt"] == "a" and r["kind"] == "failed" and not np.isnan(r["truth"])]
if f_truth:
    lines += ["", f"Constant 0 on the same failed-run points: MSE {np.mean(f_truth):.4f} (n {len(f_truth)})."]
lines += ["", "Plots: plots/<run>.png (black: 20-replay failure fraction or success target 0; blue: prompt a, 1 - P(Yes); red: prompt b, P(Yes); "
          "letters: automatic events)."]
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
    for key, col, lab in (("a", "tab:blue", "a: 1 - P(Yes) 'will still complete?'"), ("b", "tab:red", "b: P(Yes) 'unrecoverable mistake?'")):
        rk = [r for r in rows if r["prompt"] == key]
        ax.plot([r["step"] for r in rk], [r["score"] for r in rk], "o-", color=col, ms=3, lw=1, label=lab)
    r = cand.get(eid)
    if r:
        for k, ls, lab in (("t_pnr50", "-", "t_pnr 50%"), ("t_pnr70", ":", "t_pnr 70%")):
            if r[k] != "":
                ax.axvline(int(r[k]), color="gray", ls=ls, label=f"{lab} = {r[k]}")
        for e in (r["auto_events"].split("; ") if r["auto_events"] else []):
            s, k = int(e.split()[0]), e.split()[1]
            ax.axvline(s, color="tab:orange", lw=0.8, alpha=0.6)
            ax.text(s, 1.02, k[0].upper(), color="tab:orange", fontsize=7, ha="center")
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("policy step")
    ax.set_ylabel("failure score")
    ax.set_title(f"{eid} ({kind}), Qwen2.5-VL-7B yes/no, zero shot"[:110], fontsize=9)
    ax.legend(fontsize=7, loc="center left")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "plots", f"{eid}.png"), dpi=110)
    plt.close(fig)
print("\n".join(lines))
