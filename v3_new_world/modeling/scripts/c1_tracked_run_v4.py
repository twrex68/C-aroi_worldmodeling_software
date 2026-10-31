#!/usr/bin/env python3
"""
c1_tracked_run_v3.py -- v2 + exact opt-in retained native scratch sibling.
REUSE CHECK: v2 owns provenance; v9 owns retained-source retry. The declared scratch stays in the ledger, not a generation.

c1_tracked_run_v2.py -- v1 + SKIP ENTRIES ANOTHER RUN OWNS. v1 claimed every new top-level entry that
appeared during its run window; when two tracked runs overlapped (2026-09-23: the ADQ-48 locator during
Arisca-Ulthwain stage-1), it tried to write PROVENANCE.json into the other run's folder, was refused, and
failed a COMPLETE run. v2: a new entry that already carries a PROVENANCE.json (or .provenance.json) is
recorded as "claimed_by_other_run" and skipped; the run's own outcome is unaffected. Still: do not
overlap tracked runs (a folder created by the other run before it writes provenance cannot be told apart).

c1_tracked_run_v1.py -- run ANY producer with full provenance (R73-1, 2026-09-23).

    python c1_tracked_run_v1.py --authority R73-1 --why "L8 first pass" -- \
        c1_l8_hydrology_v1.py --tag base --freeze ...

The producer is run UNCHANGED in a subprocess. The wrapper:
  1. snapshots the data roots (rf1, intermediates, render, climate, releases, logs) before;
  2. runs the producer, teeing stdout+stderr to registry/run_logs/<run_id>.log;
  3. finds every NEW generation (directory or loose file) the run created, and warns loudly if
     an existing file was modified (a preservation violation);
  4. writes PROVENANCE.json into each new generation directory (or <file>.provenance.json beside
     a new loose file): why (authority + reason), the exact command, the producer and its whole
     local code closure (each stored content-addressed in registry/code_store), the freeze and
     its hash, argv input paths with hashes, the seeds and provenance keys the producer's own
     report carries, the environment, and every output file's sha256;
  5. appends one line to registry/RUN_LEDGER.jsonl -- for failed runs too.

Host note (derivation 40): this machine crashes Python at random (~1-3% of heavy launches).
--retries N re-launches ONLY when the exit code is a Windows native exception (0xC0000000+)
AND the attempt created no output; every attempt's log is kept.
"""
import argparse
import json
import subprocess
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import cearoi_provenance_v1 as PV

MOD = PV.MOD
ROOTS = [MOD / "intermediates/rf1", MOD / "intermediates", MOD / "render", MOD / "climate",
         MOD / "releases", MOD / "logs", MOD / "derivations"]
LEDGER = PV.REGISTRY / "RUN_LEDGER.jsonl"
RUN_LOGS = PV.REGISTRY / "run_logs"


def snapshot():
    snap = {}
    for r in ROOTS:
        if not r.exists():
            continue
        for p in r.iterdir():
            if p.name.startswith("_ckpt_"):
                continue
            st = p.stat()
            snap[str(p)] = (p.is_dir(), st.st_size, st.st_mtime_ns)
            if r.name == "releases" and p.is_dir():
                for q in p.iterdir():
                    s2 = q.stat()
                    snap[str(q)] = (q.is_dir(), s2.st_size, s2.st_mtime_ns)
    return snap


def native_fault(rc):
    return rc is not None and (rc & 0xFFFFFFFF) >= 0xC0000000


def main():
    ap = argparse.ArgumentParser(usage="%(prog)s --authority R## --why TEXT [--retries N] -- producer.py [args]")
    ap.add_argument("--authority", required=True, help="ruling id(s) that drive this run, e.g. 'R73-1'")
    ap.add_argument("--why", required=True, help="one line: what this generation is for")
    ap.add_argument("--requested-by", default="author, via the integrator")
    ap.add_argument("--retries", type=int, default=0)
    ap.add_argument("--retained-scratch", default=None,
                    help="exact native import work sibling; preserve without generation provenance")
    ap.add_argument("--declared-output", help="Exact fresh producer --out inside a bounded generation tree")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd:
        raise SystemExit("give the producer after --")
    producer = Path(cmd[0])
    if not producer.is_absolute():
        producer = (PV.SCRIPTS / producer) if (PV.SCRIPTS / producer).exists() else producer.resolve()
    if not producer.exists():
        raise SystemExit(f"producer not found: {producer}")
    pargs = cmd[1:]
    declared = None
    if a.declared_output is not None:
        outs=[pargs[i+1] for i,t in enumerate(pargs[:-1]) if t=="--out"]
        if len(outs)!=1:raise SystemExit("REFUSED: declared output needs exactly one --out")
        declared=(PV.SCRIPTS/Path(a.declared_output)).resolve()
        selected=(PV.SCRIPTS/Path(outs[0])).resolve()
        if declared!=selected or declared.exists() or not declared.is_relative_to(MOD/"intermediates/rf1"):
            raise SystemExit("REFUSED: declared output must match a fresh rf1 generation")
        if any(p.is_symlink() for p in [declared,*declared.parents]):
            raise SystemExit("REFUSED: symlink in declared output ancestry")
    retained_scratch = None
    if a.retained_scratch is not None:
        outs = [pargs[i + 1] for i, token in enumerate(pargs[:-1]) if token == "--out"]
        if len(outs) != 1 or any(token == "--out" for token in pargs[-1:]):
            raise SystemExit("REFUSED: retained scratch requires one producer --out")
        out = Path(outs[0])
        out = (out if out.is_absolute() else PV.SCRIPTS / out).resolve()
        given = Path(a.retained_scratch)
        given = (given if given.is_absolute() else PV.SCRIPTS / given).resolve()
        expected = out.parent / f"_work_{out.name}_verified_native"
        if (given != expected or not out.is_relative_to(PV.PROJECT)
                or given.exists()):
            raise SystemExit("REFUSED: retained scratch is not a fresh native output sibling")
        retained_scratch = given
    run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + "_" + producer.stem + "_" + uuid.uuid4().hex[:6]
    RUN_LOGS.mkdir(parents=True, exist_ok=True)

    code = PV.code_record(producer)                       # stored BEFORE the run
    params = PV.parse_argv(pargs)
    freeze = None
    fz = params.get("freeze")
    if isinstance(fz, str) and Path(fz).exists():
        freeze = dict(path=PV.rel(Path(fz)), sha256=PV.sha256(Path(fz)), via="argv")
    elif any(c["module"] == "cearoi_climate_loader_v1" for c in code["closure"]):
        import cearoi_climate_loader_v1 as CL
        freeze = dict(path=PV.rel(CL.FREEZE), sha256=PV.sha256(CL.FREEZE), via="loader default")
    argv_inputs = []
    for t in pargs:
        p = Path(t)
        if len(t) > 2 and p.exists() and p.is_file():
            argv_inputs.append(dict(path=PV.rel(p), sha256=PV.sha256(p), bytes=p.stat().st_size, via="argv"))
        elif len(t) > 2 and p.exists() and p.is_dir():
            argv_inputs.append(dict(path=PV.rel(p), files=PV.files_of(p), via="argv (directory)"))

    attempts = []
    for attempt in range(1, a.retries + 2):
        before = snapshot()
        log = RUN_LOGS / f"{run_id}_attempt{attempt}.log"
        t0 = time.time()
        with open(log, "w", encoding="utf-8") as lf:
            rc = subprocess.run([sys.executable, "-u", str(producer)] + pargs, cwd=str(PV.SCRIPTS),
                                stdout=lf, stderr=subprocess.STDOUT).returncode
        dt = time.time() - t0
        after = snapshot()
        new = [Path(k) for k in after if k not in before]
        if declared is not None:
            if declared.is_dir():
                # Prevent a newly discovered ancestor from claiming this stage.
                new=[p for p in new if not declared.is_relative_to(p)]
                new.append(declared)
            elif rc==0:raise SystemExit("REFUSED: successful producer omitted declared output")
        changed = [Path(k) for k, v in after.items() if k in before and before[k] != v and not v[0]]
        attempts.append(dict(attempt=attempt, return_code=rc, seconds=round(dt, 1), log=PV.rel(log),
                             new=[PV.rel(p) for p in new], modified_existing=[PV.rel(p) for p in changed]))
        print(f"attempt {attempt}: rc {rc} in {dt:.0f} s; new {len(new)}; modified existing {len(changed)}")
        if rc == 0 or not native_fault(rc) or new:
            break
        print("  native fault before any output -- retrying" if attempt <= a.retries else "  giving up")

    last = attempts[-1]
    if last["return_code"] == 0 and retained_scratch is not None:
        if retained_scratch not in new or not retained_scratch.is_dir():
            raise SystemExit("REFUSED: successful native import lacks declared scratch")
    base = dict(why=dict(authority=a.authority, reason=a.why, requested_by=a.requested_by),
                run=dict(run_id=run_id, command=[PV.rel(producer)] + pargs, cwd=PV.rel(PV.SCRIPTS),
                         return_code=last["return_code"], seconds=last["seconds"], log=last["log"],
                         attempts=attempts),
                code=code, freeze=freeze, inputs=argv_inputs, parameters=params,
                environment=PV.environment())
    written, others = [], []
    if last["return_code"] == 0:
        for p in (MOD.parent.parent / q for q in last["new"]):
            if retained_scratch is not None and p.resolve() == retained_scratch:
                continue  # preserved scratch is listed in attempts/ledger, not a generation
            if p.name.endswith(".provenance.json") or p.name == "PROVENANCE.json":
                continue
            own = (p / "PROVENANCE.json") if p.is_dir() else p.with_name(p.name + ".provenance.json")
            if own.exists():
                others.append(PV.rel(p))            # v2: another run's generation -- not ours
                continue
            rep = {}
            for rj in ([p] if p.suffix == ".json" and p.is_file() else
                       sorted(p.glob("*report*.json")) + sorted(p.glob("*_meta.json")) if p.is_dir() else []):
                try:
                    rep[rj.name] = PV.harvest(json.loads(rj.read_text(encoding="utf-8")))
                except Exception:
                    pass
            rec = dict(base, producer_report=rep,
                       seeds={k: v for r in rep.values() for k, v in PV.seeds_of(r).items()},
                       outputs=PV.files_of(p))
            written.append(PV.rel(PV.write_provenance(p, rec)))
    if last["modified_existing"]:
        print("WARNING: existing files were MODIFIED (preservation rule):", last["modified_existing"])
    ledger = dict(run_id=run_id, time=datetime.now().isoformat(timespec="seconds"),
                  authority=a.authority, why=a.why, command=base["run"]["command"],
                  return_code=last["return_code"], attempts=len(attempts), new=last["new"],
                  modified_existing=last["modified_existing"], provenance=written, claimed_by_other_run=others,
                  producer_sha256=code["producer"]["sha256"],
                  freeze=freeze and freeze["path"], freeze_sha256=freeze and freeze["sha256"])
    if retained_scratch is not None:
        ledger["retained_scratch"] = PV.rel(retained_scratch)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(ledger, ensure_ascii=False) + "\n")
    print(f"ledger: {PV.rel(LEDGER)}  provenance written: {written}")
    sys.exit(0 if last["return_code"] == 0 else 1)


if __name__ == "__main__":
    main()
