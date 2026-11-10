"""Per-swap null proof on the real verified inputs: new producer, identical command.

Phase 2 integration qualification (LP_VERSION_RECONCILIATION_2026-11-08.md item 1,
under the author's 8 November allowance approval). For one producer swap, this tool
reruns the VERIFIED baseline generation's exact recorded command with only two
changes: the producer script is the manifest v2 candidate, and --out is a fresh
generation. Every other argument byte is identical and no new opt-in flag is added,
so the run exercises the candidate's null path on the full real inputs. The proof
gates on bit-exact equality of every array output (.npy/.npz) against the baseline's
recorded hashes; JSON/PNG outputs are compared and recorded but do not gate, since
they may embed generation names or render metadata. A mismatch is a diagnosed
finding to report, never a silent adoption or a reason to loosen the gate.

The run goes through the resource owner and the tracked-run wrapper, so it is
charged, recorded in the ledger and provenance-bound like any owned execution.
This tool proves null-path preservation only: it is not scientific qualification
of the candidate's new behavior, not terrain acceptance, and not launch authority.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.safe_io import file_identity  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
RF1 = ROOT / "v3_new_world/modeling/intermediates/rf1"
MANIFEST = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v2.json"
GATED = {".npy", ".npz"}


def sha(path):
    return file_identity(Path(path))["sha256"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline", required=True, help="verified baseline generation directory")
    ap.add_argument("--new-producer", required=True, help="manifest candidate script filename")
    ap.add_argument("--out-name", required=True, help="fresh generation name under rf1")
    ap.add_argument("--evidence", required=True, help="fresh evidence report path (.json)")
    ap.add_argument("--authority", default="Author allowance approval 2026-11-08 (verbatim 'Yes, approved'); "
                                           "LP_VERSION_RECONCILIATION_2026-11-08.md null-path qualification")
    ap.add_argument("--wall-mult", type=float, default=4.0)
    a = ap.parse_args()

    baseline = Path(a.baseline).resolve()
    prov = json.loads((baseline / "PROVENANCE.json").read_text(encoding="utf-8"))
    run = prov["run"]
    baseline_cmd = list(run["command"])
    baseline_seconds = float(run.get("seconds") or run["attempts"][0]["seconds"])

    new_producer = SCRIPTS / a.new_producer
    if not new_producer.is_file():
        raise SystemExit(f"STOPPED: candidate producer missing: {new_producer}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    pinned = {Path(row["path"]).name: row["sha256"] for row in manifest["code"]}
    new_sha = sha(new_producer)
    if pinned.get(a.new_producer) != new_sha:
        raise SystemExit(f"STOPPED: {a.new_producer} does not match the manifest v2 pinned identity")

    # The baseline's recorded inputs and outputs must still be exactly what was verified.
    stale = []
    recorded_inputs = prov.get("inputs") or []
    if isinstance(recorded_inputs, dict):
        recorded_inputs = [{"path": rel, "sha256": digest} for rel, digest in recorded_inputs.items()]
    flat_inputs = []
    for row in recorded_inputs:
        flat_inputs.extend(row.get("files", [row] if "sha256" in row else []))
    for row in flat_inputs:
        p = ROOT / row["path"]
        if not p.is_file() or sha(p) != row["sha256"]:
            stale.append(row["path"])
    baseline_outputs = {}
    for row in prov["outputs"]:
        p = (ROOT / row["path"]).resolve()
        name = p.relative_to(baseline).as_posix()
        baseline_outputs[name] = row["sha256"]
        if not p.is_file() or sha(p) != row["sha256"]:
            stale.append(row["path"])
    if stale:
        raise SystemExit("STOPPED: baseline inputs/outputs changed since verification: " + ", ".join(stale))

    out_dir = (RF1 / a.out_name).resolve()
    if out_dir.exists():
        raise SystemExit(f"STOPPED: fresh output required, {out_dir} exists")
    evidence = Path(a.evidence).resolve()
    if evidence.exists():
        raise SystemExit(f"STOPPED: fresh evidence report required, {evidence} exists")
    evidence.parent.mkdir(parents=True, exist_ok=True)

    new_cmd = list(baseline_cmd)
    new_cmd[0] = str(new_producer)
    out_index = new_cmd.index("--out") + 1
    new_cmd[out_index] = str(out_dir)
    changed = [i for i, (old, new) in enumerate(zip(baseline_cmd, new_cmd)) if old != new]
    if changed != [0, out_index] or len(new_cmd) != len(baseline_cmd):
        raise SystemExit("STOPPED: only the producer and --out may differ from the verified command")

    work = out_dir.parent / f"_work_{out_dir.name}"
    report_base = evidence.parent / (evidence.stem + "_owner")
    why = (f"Null-path swap proof: {a.new_producer} on the verified "
           f"{baseline.name} command; bit-exact array gate")
    tracked = [sys.executable, "-B", "c1_tracked_run_v4.py", "--declared-output", str(out_dir),
               "--retries", "0", "--authority", a.authority, "--why", why, "--", *new_cmd]
    owner = [sys.executable, "-B", "-m", "world_model.owned_process_v3",
             "--project", str(ROOT), "--cwd", str(SCRIPTS),
             "--work", str(work), "--out", str(out_dir), "--report", str(report_base),
             "--memory-bytes", str(32 * 1024**3),
             "--output-bytes", str(16 * 1024**3),
             "--min-free-bytes", str(64 * 1024**3),
             "--wall-seconds", str(max(300.0, a.wall_mult * baseline_seconds)),
             "--cpu-count", "4", "--", *tracked]
    started = time.time()
    result = subprocess.run(owner, cwd=str(ROOT / "ChatGPT"))
    elapsed = time.time() - started

    files = {}
    gated_fail = []
    for name, digest in sorted(baseline_outputs.items()):
        if name == "PROVENANCE.json":
            files[name] = {"status": "excluded_self_referential"}
            continue
        candidate = out_dir / name
        if not candidate.is_file():
            verdict = "missing"
        else:
            verdict = "bit_exact" if sha(candidate) == digest else "different"
        gates = Path(name).suffix in GATED
        files[name] = {"status": verdict, "gated": gates}
        if gates and verdict != "bit_exact":
            gated_fail.append(name)
    extra = sorted(p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*")
                   if p.is_file() and p.relative_to(out_dir).as_posix() not in baseline_outputs
                   and p.name != "PROVENANCE.json") if out_dir.is_dir() else []

    passed = result.returncode == 0 and not gated_fail
    report = {
        "schema": "swap-null-proof-v1",
        "baseline": {"generation": str(baseline.relative_to(ROOT)), "producer": Path(baseline_cmd[0]).name,
                     "seconds": baseline_seconds},
        "candidate": {"producer": a.new_producer, "sha256": new_sha,
                      "generation": str(out_dir.relative_to(ROOT))},
        "run": {"return_code": result.returncode, "elapsed_seconds": round(elapsed, 2),
                "owner_report": str(report_base.relative_to(ROOT))},
        "gate": "every .npy/.npz output bit-exact against the verified baseline hashes",
        "files": files, "extra_files": extra, "gated_failures": gated_fail,
        "passed": passed,
        "meaning": "null-path preservation evidence only; not scientific qualification, "
                   "terrain acceptance or launch authority",
    }
    with evidence.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=1)
        stream.write("\n")
    print(json.dumps({"passed": passed, "gated_failures": gated_fail,
                      "elapsed_seconds": round(elapsed, 2), "evidence": str(evidence)}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
