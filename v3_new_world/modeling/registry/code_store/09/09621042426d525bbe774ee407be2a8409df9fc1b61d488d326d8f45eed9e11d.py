#!/usr/bin/env python3
"""
c1_replay_r71_v1.py  --  consolidation M1 (R72, author: "m1"): the R71 REPLAY WRAPPER.

Reads releases/R71/scenario_r71_replay_v1.json and replays the adopted climate chain
(winds -> ocean -> thermal core -> coupling -> air2d -> L6 -> L7) into FRESH generations tagged
with the scenario's replay_tag. Current numerical code is used unchanged.

For each stage it:
  1. runs the producer in its own subprocess with the scenario's arguments, capturing stdout/
     stderr to releases/R71/replay_<tag>/logs/<stage>.log and the return code;
  2. issues a per-stage EXPERIMENT freeze (c1_climate_stage_freeze_v6.py --override), adding the
     replayed artifact under its entry name, so the next stage reads it through the loader;
  3. compares the replayed array file with the ADOPTED one, array by array: exact equality, else
     max |diff|, max |adopted|, relative difference, and the fraction of differing elements.
It never overwrites: a stage whose output already exists is SKIPPED only if the runner's own
state file records it complete; a partial output stops the run with a message.

Writes releases/R71/replay_<tag>/REPLAY_REPORT.json and .md.

Run:  python c1_replay_r71_v1.py            (all stages; resumable)
      python c1_replay_r71_v1.py --compare-only
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SCEN = PROJECT / "v3_new_world/modeling/releases/R71/scenario_r71_replay_v1.json"
REL_RF = "v3_new_world/modeling/intermediates/rf1"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def compare(adopted, replay):
    A = np.load(adopted, allow_pickle=False)
    B = np.load(replay, allow_pickle=False)
    out = {}
    for k in sorted(set(A.files) | set(B.files)):
        if k not in A.files or k not in B.files:
            out[k] = dict(status="missing in " + ("replay" if k not in B.files else "adopted"))
            continue
        a, b = A[k], B[k]
        if a.shape != b.shape:
            out[k] = dict(status="SHAPE DIFFERS", adopted=list(a.shape), replay=list(b.shape))
            continue
        if a.dtype.kind in "fc" or b.dtype.kind in "fc":
            fa, fb = a.astype(np.float64), b.astype(np.float64)
            same_nan = np.array_equal(np.isnan(fa), np.isnan(fb))
            eq = same_nan and np.array_equal(np.nan_to_num(fa), np.nan_to_num(fb))
            if eq:
                out[k] = dict(status="IDENTICAL")
            else:
                d = np.abs(np.nan_to_num(fa) - np.nan_to_num(fb))
                scale = float(np.nanmax(np.abs(fa))) if fa.size else 0.0
                out[k] = dict(status="differs", max_abs=float(d.max()), max_abs_adopted=scale,
                              rel=float(d.max() / scale) if scale else None,
                              frac_differing=float((d > 0).mean()), nan_pattern_same=bool(same_nan))
        else:
            eq = np.array_equal(a, b)
            out[k] = dict(status="IDENTICAL" if eq else "differs",
                          frac_differing=None if eq else float((a != b).mean()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare-only", action="store_true")
    a = ap.parse_args()
    sc = json.loads(SCEN.read_text(encoding="utf-8"))
    tag = sc["replay_tag"]
    RUN = SCEN.parent / f"replay_{tag}"
    (RUN / "logs").mkdir(parents=True, exist_ok=True)
    state_p = RUN / "state.json"
    state = json.loads(state_p.read_text(encoding="utf-8")) if state_p.exists() else dict(stages={}, freezes=[])
    freeze = PROJECT / sc["base_freeze"]
    overrides = []                        # accumulated --override arguments
    for i, st in enumerate(sc["stages"], 1):
        sid = st["id"]
        out = RF / st["output"].format(tag=tag)
        rec = state["stages"].get(sid, {})
        use_fz = PROJECT / sc["base_freeze"] if st["uses_freeze"] == "base" else freeze
        args = [x.format(tag=tag, freeze=str(use_fz), rf=str(RF)) for x in st["args"]]
        if rec.get("complete") and out.exists():
            print(f"[{i}] {sid}: complete (skipped)")
        elif a.compare_only:
            print(f"[{i}] {sid}: not run (compare-only)")
            break
        else:
            if out.parent.exists():
                raise SystemExit(f"[{i}] {sid}: output generation {out.parent.name} exists but is not "
                                 f"recorded complete -- REFUSED (inspect it; never overwritten)")
            cmd = [sys.executable, "-u", str(SCRIPTS / st["script"])] + args
            print(f"[{i}] {sid}: running {st['script']} {' '.join(args)}", flush=True)
            t0 = time.time()
            with open(RUN / "logs" / f"{sid}.log", "w", encoding="utf-8") as lf:
                rc = subprocess.run(cmd, cwd=str(SCRIPTS), stdout=lf, stderr=subprocess.STDOUT).returncode
            dt = time.time() - t0
            if rc != 0 or not out.exists():
                state["stages"][sid] = dict(complete=False, rc=rc, seconds=dt)
                state_p.write_text(json.dumps(state, indent=1), encoding="utf-8")
                raise SystemExit(f"[{i}] {sid}: FAILED (rc {rc}); see {RUN / 'logs' / (sid + '.log')}")
            rec = dict(complete=True, rc=rc, seconds=round(dt, 1), command=cmd[1:],
                       freeze_used=str(use_fz.relative_to(PROJECT)).replace("\\", "/"),
                       output=str(out.relative_to(PROJECT)).replace("\\", "/"), output_sha256=sha(out))
            state["stages"][sid] = rec
            state_p.write_text(json.dumps(state, indent=1), encoding="utf-8")
            print(f"    done in {dt/60:.1f} min", flush=True)
        # the next stage's freeze: add this stage's replayed artifact
        if st.get("register_as") and i < len(sc["stages"]):
            rel = str(out.relative_to(PROJECT)).replace("\\", "/")
            overrides = [o for o in overrides if not o.startswith(st["register_as"] + "=")]
            overrides.append(f"{st['register_as']}={rel}@replay_{tag}_{sid}")
            fz_new = RF / f"{sc['freeze_prefix']}_{tag}_{i}.json"
            if not fz_new.exists():
                cmd = [sys.executable, str(SCRIPTS / "c1_climate_stage_freeze_v6.py"), "--out", str(fz_new)]
                for o in overrides:
                    cmd += ["--override", o]
                with open(RUN / "logs" / f"freeze_{i}.log", "w", encoding="utf-8") as lf:
                    rc = subprocess.run(cmd, cwd=str(SCRIPTS), stdout=lf, stderr=subprocess.STDOUT).returncode
                if rc != 0:
                    raise SystemExit(f"freeze after {sid} FAILED; see logs/freeze_{i}.log")
            freeze = fz_new
            if str(fz_new) not in state["freezes"]:
                state["freezes"].append(str(fz_new.relative_to(PROJECT)).replace("\\", "/"))
                state_p.write_text(json.dumps(state, indent=1), encoding="utf-8")

    # ---- comparison against the adopted release -------------------------------
    comp = {}
    for st in sc["stages"]:
        out = RF / st["output"].format(tag=tag)
        adp = RF / st["adopted"]
        if not out.exists():
            comp[st["id"]] = dict(status="not replayed")
            continue
        c = compare(adp, out)
        n_id = sum(1 for v in c.values() if v.get("status") == "IDENTICAL")
        worst = max((v.get("rel") or 0.0) for v in c.values())
        comp[st["id"]] = dict(adopted=st["adopted"], replay=st["output"].format(tag=tag),
                              adopted_sha256=sha(adp), replay_sha256=sha(out),
                              file_identical=sha(adp) == sha(out),
                              arrays=len(c), arrays_identical=n_id, worst_rel_diff=worst, detail=c)
        print(f"  {st['id']:13s} arrays identical {n_id}/{len(c)}  worst rel diff {worst:.3g}"
              f"  (file bytes identical: {comp[st['id']]['file_identical']})")
    rep = dict(scenario=sc["scenario_id"], tag=tag, finished=datetime.now().isoformat(timespec="seconds"),
               stages=state["stages"], freezes=state["freezes"], comparison=comp)
    (RUN / "REPLAY_REPORT.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    L = [f"# R71 replay `{tag}`: report", "", f"Scenario `{SCEN.name}`; finished {rep['finished']}.", "",
         "| stage | arrays identical | worst relative difference | file bytes identical | runtime |",
         "|---|---:|---:|---|---:|"]
    for st in sc["stages"]:
        c = comp.get(st["id"], {})
        s = state["stages"].get(st["id"], {})
        L.append(f"| {st['id']} | {c.get('arrays_identical','-')}/{c.get('arrays','-')} | "
                 f"{c.get('worst_rel_diff','-'):.3g} | {c.get('file_identical','-')} | {s.get('seconds','-')} s |"
                 if c.get("arrays") else f"| {st['id']} | not replayed | | | |")
    L += ["", "Arrays that differ (if any):", ""]
    for sid, c in comp.items():
        for k, v in (c.get("detail") or {}).items():
            if v.get("status") != "IDENTICAL":
                L.append(f"- **{sid}.{k}**: {v}")
    (RUN / "REPLAY_REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {RUN.relative_to(PROJECT)}/REPLAY_REPORT.md")


if __name__ == "__main__":
    main()
