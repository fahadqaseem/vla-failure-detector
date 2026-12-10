"""Clips and camera frames for the benchmark (results/plan_dec05_benchmark.md, step 2). Needs EGL rendering, so a GPU node; no policy.

Replays the recorded actions with the restore_query method of 36_pnr_clips.py: restore_query at query 0, then after each chunk of 8
recorded actions the exact saved sim state and gripper counter of the next query are put back (restore_query at every query, without its
redundant reset), so drift never builds up over more than 8 steps. The image at a query step is the one the policy saw there.

Failed runs (results/gt20/targets_<policy>.txt): full-episode clip (front + wrist, step caption, t_pnr 50 / 70 and automatic events on a
timeline bar) and frames at every query step. Successes: frames only, per task as many as the task has failed runs, drawn with
default_rng(0) from the sorted regression v2 successes (ids written to results/benchmark/frame_successes_<policy>.txt).
Frames: data/benchmark_frames/<policy>/<eid>.npz, every image lossless WebP, upright (format and loader in pnr/frames.py), with
drift_q_mm: the largest replayed vs recorded eef distance over the chunk that produced each query's image.
An episode whose files exist is skipped, so a requeued job resumes. --shard / --nshards split the list over array tasks.

PNR_POLICY=pi05 python scripts/72_benchmark_render.py --policy pi05
Higher camera resolution for a few runs (plan amendment 5 A; physics unchanged, only the render size):
python scripts/72_benchmark_render.py --policy oft --resolution 512 --runs <ids> --no_clips --frames data/benchmark_frames_r512
"""

import argparse
import csv
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cv2  # noqa: E402
import imageio  # noqa: E402
import numpy as np  # noqa: E402

from pnr.frames import pack, unpack  # noqa: E402
from pnr.policy import CHUNK, make_task, restore_query  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--policy", choices=["oft", "pi05"], required=True)
p.add_argument("--candidates", default="results/benchmark/actual_failure_candidates.csv")
p.add_argument("--clips", default="results/benchmark/clips")
p.add_argument("--frames", default="data/benchmark_frames")
p.add_argument("--smoke", action="store_true", help="one failed run and one success only")
p.add_argument("--shard", type=int, default=0, help="this job takes episodes shard, shard + nshards, ... of the list")
p.add_argument("--nshards", type=int, default=1)
p.add_argument("--no_clips", action="store_true", help="frames only (clips already written)")
p.add_argument("--resolution", type=int, default=256, help="camera images in pixels (the policy uses 256)")
p.add_argument("--runs", nargs="+", default=None, help="only these episode ids (failed runs or the drawn successes)")
p.add_argument("--compare", default=None, help="folder of an earlier frames run: report whether the images are identical")
args = p.parse_args()
assert os.environ.get("PNR_POLICY", "oft") == args.policy, "set PNR_POLICY to the policy"

EP_GLOBS = {"oft": ["data/natural/*/*.npz", "data/perturbed/task0[0145678]/*.npz"]
            + [d + "/*.npz" for d in sorted(glob.glob("data/perturbed_v2/task*")) if os.path.exists(d + "/GATE_PASS")],
            "pi05": ["data/pi05/natural/*/*.npz"]
            + [d + "/*.npz" for d in sorted(glob.glob("data/pi05/perturbed/task??") + glob.glob("data/pi05/perturbed/task??_s1"))
               if os.path.exists(d + "/GATE_PASS")]}  # same folders as 60_regression.py data_sets

cand = {r["episode"]: r for r in csv.DictReader(open(args.candidates)) if r["policy"] == args.policy}
fails = [ln.strip() for ln in open(f"results/gt20/targets_{args.policy}.txt") if ln.strip()]
assert len(fails) == len(cand)

# successes: per task as many as failed runs, default_rng(0) over the sorted ids of the regression v2 successes
succ_by_task = {}
for f in sorted(f for g in EP_GLOBS[args.policy] for f in glob.glob(g)):
    ep = np.load(f, allow_pickle=True)
    if bool(ep["success"]) and not bool(ep["induced"]):
        succ_by_task.setdefault(int(ep["task_id"]), []).append(f)
n_fail = {}
for r in cand.values():
    n_fail[int(r["task"])] = n_fail.get(int(r["task"]), 0) + 1
rng = np.random.default_rng(0)
succ = []
for task in sorted(n_fail):
    pool = sorted(succ_by_task[task], key=lambda f: os.path.basename(f))
    succ += [pool[i] for i in sorted(rng.choice(len(pool), n_fail[task], replace=False))]
if args.smoke:
    fails, succ = fails[:1], succ[:1]
elif args.shard == 0 and not args.runs:
    os.makedirs("results/benchmark", exist_ok=True)
    open(f"results/benchmark/frame_successes_{args.policy}.txt", "w").write("\n".join(succ) + "\n")
print(f"{args.policy}: {len(fails)} failed runs, {len(succ)} successes", flush=True)


def events_of(r):
    """[(step, type)] from the auto_events column ("72 wrong_object (cream_cheese_1); 384 stuck (...)")."""
    return [(int(e.split()[0]), e.split()[1]) for e in r["auto_events"].split("; ")] if r["auto_events"] else []


LETTER = {"missed_grasp": "G", "drop": "D", "stuck": "S", "wrong_object": "W"}
FONT = cv2.FONT_HERSHEY_SIMPLEX


def overlay(img, t, t_end, r, evs, title):
    """Caption and timeline under the images (RGB). 96 rows, so the frame height (256 + 96) is a multiple of 16 for the codec.
    Upper track: grey before t_pnr 50, red from it on, yellow tick at t_pnr 70. Lower track: automatic events as letters."""
    W = img.shape[1]
    bar = np.zeros((96, W, 3), np.uint8)
    t50 = int(r["t_pnr50"]) if r["t_pnr50"] != "" else None
    t70 = int(r["t_pnr70"]) if r["t_pnr70"] != "" else None
    x = lambda s: int(8 + (W - 16) * s / max(t_end, 1))  # noqa: E731
    cv2.rectangle(bar, (8, 26), (W - 8, 34), (90, 90, 90), -1)
    if t50 is not None:
        cv2.rectangle(bar, (x(t50), 26), (W - 8, 34), (255, 50, 50), -1)
    if t70 is not None:
        cv2.line(bar, (x(t70), 22), (x(t70), 38), (255, 230, 0), 2)
    cv2.rectangle(bar, (8, 40), (W - 8, 54), (40, 40, 40), -1)
    for s, k in evs:
        cv2.putText(bar, LETTER.get(k, "?"), (x(s) - 4, 52), FONT, 0.4, (0, 220, 255), 1)
    cv2.line(bar, (x(t), 20), (x(t), 56), (255, 255, 255), 1)
    show = lambda v: v if v != "" else "none"  # noqa: E731
    after = t50 is not None and t >= t50
    cv2.putText(bar, f"step {t}   t_pnr50 {show(r['t_pnr50'])}   t_pnr70 {show(r['t_pnr70'])}", (8, 16), FONT, 0.45,
                (255, 60, 60) if after else (255, 255, 0), 1)
    past = [f"{k} @ {s}" for s, k in evs if s <= t]
    cv2.putText(bar, ("last event: " + past[-1]) if past else "no event yet", (8, 70), FONT, 0.4, (255, 255, 255), 1)
    legend = "G grasp  D drop  S stuck  W wrong obj"
    cv2.putText(bar, legend, (W - 8 - cv2.getTextSize(legend, FONT, 0.32, 1)[0][0], 70), FONT, 0.32, (0, 220, 255), 1)
    scale = 0.36
    while cv2.getTextSize(title, FONT, scale, 1)[0][0] > W - 16 and scale > 0.2:
        scale -= 0.02
    cv2.putText(bar, title, (8, 88), FONT, scale, (200, 200, 200), 1)
    return np.concatenate([img, bar], axis=0)


envs = {}
os.makedirs(os.path.join(args.frames, args.policy), exist_ok=True)
os.makedirs(args.clips, exist_ok=True)
todo = [("fail", f) for f in fails] + [("success", f) for f in succ]
if args.runs:
    todo = [(k, f) for k, f in todo if os.path.splitext(os.path.basename(f))[0] in args.runs]
    assert len(todo) == len(args.runs), "some --runs are not in the list"
for n, (kind, f) in enumerate(todo):
    if n % args.nshards == args.shard:
        eid = os.path.splitext(os.path.basename(f))[0]
        out = os.path.join(args.frames, args.policy, eid + ".npz")
        clip_path = os.path.join(args.clips, f"{args.policy}_{eid}.mp4")
        if os.path.exists(out) and (kind == "success" or args.no_clips or os.path.exists(clip_path)):
            print(f"{kind} {eid}: done before, skipped", flush=True)  # a requeued job resumes
            continue
        ep = dict(np.load(f, allow_pickle=True))
        task, t_end = int(ep["task_id"]), int(ep["t_end"])
        if task not in envs:
            envs[task] = make_task(task, args.resolution) if args.resolution != 256 else make_task(task)
        env, desc, _ = envs[task]
        steps = [int(s) for s in ep["query_steps"]]
        assert all(s % CHUNK == 0 for s in steps)
        obs = restore_query(env, ep, 0)
        front, wrist, clip, drift = [], [], [], 0.0
        drift_q, chunk = [], 0.0  # drift_q[k]: largest eef difference over the chunk that led to query k (0 at query 0)
        r = cand.get(eid)
        evs = events_of(r) if r else []
        for t in range(t_end):
            if t in steps:
                qi = steps.index(t)
                drift_q.append(chunk)
                chunk = 0.0
                if qi > 0:  # put the exact saved state back (as restore_query does after replaying the chunk)
                    e = env.env
                    e.sim.set_state_from_flattened(ep["query_states"][qi])
                    e.sim.forward()
                    e.robots[0].controller.update(force=True)
                    e.robots[0].gripper.current_action = np.array(ep["query_grippers"][qi], dtype=np.float64).copy()
                front.append(obs["agentview_image"][::-1, ::-1].copy())
                wrist.append(obs["robot0_eye_in_hand_image"][::-1, ::-1].copy())
            if kind == "fail" and not args.no_clips:
                img = np.ascontiguousarray(np.concatenate([obs["agentview_image"][::-1, ::-1], obs["robot0_eye_in_hand_image"][::-1, ::-1]], 1))
                clip.append(overlay(img, t, t_end, r, evs, f"{eid} ({args.policy}, task {task}): {desc}"))
            obs, _, _, _ = env.step(ep["actions"][t].tolist())
            d_mm = float(np.linalg.norm(obs["robot0_eef_pos"] - ep["eef"][t])) * 1000
            drift, chunk = max(drift, d_mm), max(chunk, d_mm)
        assert len(front) == len(steps) == len(drift_q), eid
        fb, fo = pack(front)
        wb, wo = pack(wrist)
        assert np.array_equal(unpack(fb, fo, 0), front[0]) and np.array_equal(unpack(wb, wo, len(wrist) - 1), wrist[-1]), "not lossless"
        np.savez(out + ".tmp.npz", steps=np.array(steps), front_bytes=fb, front_offsets=fo, wrist_bytes=wb, wrist_offsets=wo,
                 success=kind == "success", drift_mm=drift, drift_q_mm=np.array(drift_q))
        msg = (f"{kind} {eid}: {len(front)} query frames ({(len(fb) + len(wb)) / 1e6:.1f} MB), replay vs recorded eef max {drift:.2f} mm, "
               f"query frames after a chunk over 1 mm: {sum(v > 1 for v in drift_q)}")
        old = os.path.join(args.compare, args.policy, eid + ".npz") if args.compare else None
        if old and os.path.exists(old):
            o = np.load(old)
            same = all(np.array_equal(unpack(fb, fo, i), unpack(o["front_bytes"], o["front_offsets"], i))
                       and np.array_equal(unpack(wb, wo, i), unpack(o["wrist_bytes"], o["wrist_offsets"], i)) for i in range(len(steps)))
            msg += f", identical to {args.compare}: {same}"
        if clip:
            imageio.mimsave(clip_path + ".tmp.mp4", clip, fps=20, quality=6)
            os.replace(clip_path + ".tmp.mp4", clip_path)
            msg += f", clip {os.path.getsize(clip_path) / 1e6:.1f} MB"
        os.replace(out + ".tmp.npz", out)  # last, so a file present means the episode is done
        print(msg, flush=True)
for env, _, _ in envs.values():
    env.close()
print("done", args.policy)
