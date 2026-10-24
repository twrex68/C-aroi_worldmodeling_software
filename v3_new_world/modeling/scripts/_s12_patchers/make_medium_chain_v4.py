"""Generate the completion-only v4 of the installed medium chain from pinned v3.

REUSE CHECK (OL-1.1, 2026-10-18): searched the code catalogue, installed
scripts, S13 handoff and world_model run-control handoff. Closest assets:
c1_s12_medium_chain_v3.py supplies the sole installed sequence and is extended;
s13_complete_v1.py supplies completion validation and is reused unchanged;
c1_tracked_run_v2.py supplies R73 provenance and is reused with zero retries.
The world_model supervisor has stronger bounded-process mechanics, but importing
across trees would create a second runner path and violates OL-1.4 here.
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "c1_s12_medium_chain_v3.py"
DST = HERE / "c1_s12_medium_chain_v4.py"
EXPECTED = "6e620e0f44871dab2dd788d77183e915db4693180e50619f9a708b31fed25198"
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == EXPECTED, "v3 changed; inspect before patching"
s = SRC.read_text(encoding="utf-8")
head = '''"""c1_s12_medium_chain_v4.py — completion/retry safety repair of v3.

The producer choices and terrain mathematics are unchanged from v3. A stage is
reused only through a validated, hash-bound mechanical COMPLETE record. Invalid
or partial existing output causes a stop; it is never overwritten. The producer
launch is held until implicit dependencies are audited; once enabled, only one
tracked attempt is made without nested retries. COMPLETE means structurally verified
stage artifacts, not scientific/visual terrain acceptance. No sheet run is
authorized merely by this script's installation.

REUSE CHECK: see _s12_patchers/make_medium_chain_v4.py and
ChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md.
"""'''
first = s.index('r"""')
end = s.index('"""', first + 4) + 3
s = head + s[end:]
s = s.replace('import argparse, json, subprocess, sys, time',
              'import argparse, hashlib, json, subprocess, sys, time\nimport cearoi_provenance_v1 as PV\nimport s13_complete_v1 as COMPLETE', 1)
needle = 'AUTH = "R120, R121-R125 (the medium update); audit F104-F120"\n'
helper = '''AUTH = "R120, R121-R125 (the medium update); audit F104-F120"
RUN_ENABLED = False  # implicit producer reads are not yet fully bound; see LP reuse check


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _signatures(cmd, needs):
    """Bind the declared command, CLI path inputs, predecessor records and static code closure."""
    producer = (HERE / cmd[0]).resolve()
    code = {PV.rel(p): PV.sha256(p) for p in [producer, *PV.local_imports(producer)]}
    inputs = {"command": _digest(cmd), "stage_args": PV.sha256(HERE / "s12_medium_stage_args_v1.json")}
    paths = list(needs)
    path_flags = {"--districts", "--part", "--partition", "--ruled", "--atlas",
                  "--regions", "--region-kinds", "--island-contract", "--fjord-regions",
                  "--field", "--lem", "--glacial", "--heights", "--h14", "--l8",
                  "--basin-report", "--exempt-mask", "--fjord-mask", "--sinks",
                  "--basins", "--v17", "--integrity", "--start", "--final",
                  "--source-support"}
    for i, tok in enumerate(cmd[:-1]):
        if tok in path_flags:
            val = cmd[i + 1]
            if val.startswith("--"):
                raise SystemExit(f"STOPPED: missing path value for {tok}")
            if tok == "--partition" and "/" not in val and "\\\\" not in val:
                val = f"{RF}/{val}"
            paths.append(val)
    for raw in sorted(set(paths)):
        p = (HERE / raw).resolve()
        if p.is_file():
            inputs[PV.rel(p)] = PV.sha256(p)
        elif p.is_dir():
            record = p / COMPLETE.COMPLETE_NAME
            if record.exists():
                ok, reasons = COMPLETE.stage_reusable(p)
                if not ok:
                    raise SystemExit(f"STOPPED: invalid dependency completion {p}: {reasons}")
                inputs[PV.rel(p)] = PV.sha256(record)
            else:
                inputs[PV.rel(p)] = _digest(PV.files_of(p))
        else:
            raise SystemExit(f"STOPPED: declared input missing {raw}")
    return inputs, code


def _outputs_from_provenance(out_dir, cmd):
    p = out_dir / "PROVENANCE.json"
    rec = json.loads(p.read_text(encoding="utf-8"))
    run = rec.get("run", {})
    recorded_cmd = run.get("command", [])
    producer_hash = rec.get("code", {}).get("producer", {}).get("sha256")
    if (rec.get("schema") != PV.SCHEMA or rec.get("generation") != out_dir.name
            or run.get("return_code") != 0 or len(run.get("attempts", [])) != 1
            or len(recorded_cmd) != len(cmd) or Path(recorded_cmd[0]).name != cmd[0]
            or recorded_cmd[1:] != cmd[1:] or producer_hash != PV.sha256(HERE / cmd[0])):
        raise SystemExit(f"STOPPED: provenance command/exit mismatch {p}")
    outputs = {"PROVENANCE.json": PV.sha256(p)}
    for row in rec.get("outputs", []):
        artifact = (PV.PROJECT / row["path"]).resolve()
        try:
            name = str(artifact.relative_to(out_dir.resolve()))
        except ValueError:
            raise SystemExit(f"STOPPED: output outside declared stage: {artifact}")
        if not artifact.is_file() or PV.sha256(artifact) != row["sha256"]:
            raise SystemExit(f"STOPPED: missing/changed provenance output: {artifact}")
        outputs[name] = row["sha256"]
    if len(outputs) < 2:
        raise SystemExit(f"STOPPED: no producer output in {out_dir}")
    return outputs
'''
assert needle in s
s = s.replace(needle, helper, 1)
start = s.index('    def step(name, out, why, cmd, needs=()):')
end = s.index('    # 0 fjord regions', start)
step = '''    def step(name, out, why, cmd, needs=()):
        out_dir = (HERE / out).resolve()
        print(f"== PLAN {name}: " + " ".join(str(c) for c in cmd)[:1200], flush=True)
        if a.dry:
            return True
        for n in needs:
            dep = (HERE / n).resolve()
            ok, reasons = COMPLETE.stage_reusable(dep)
            if not ok:
                raise SystemExit(f"STOPPED before {name}: dependency {n} is not complete: {reasons}")
        inputs, code = _signatures(cmd, needs)
        if out_dir.exists():
            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)
            if not ok:
                raise SystemExit(f"STOPPED before {name}: existing output is not reusable: {reasons}; use a fresh tag after diagnosis")
            print(f"== SKIP {name} (validated COMPLETE)", flush=True)
            return True
        if name == "stageD" and "--work" in cmd:
            work_dir = (HERE / cmd[cmd.index("--work") + 1]).resolve()
            if work_dir.exists() and any(work_dir.iterdir()):
                raise SystemExit(f"STOPPED before {name}: work directory is not fresh: {work_dir}")
        if not RUN_ENABLED:
            raise SystemExit(f"HOLD before {name}: v4 has no production launch until implicit dependencies and completion gates are audited")
        full = [sys.executable, "c1_tracked_run_v2.py", "--retries", "0", "--authority", AUTH,
                "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]
        print(f"== START {name} {time.strftime('%H:%M:%S')}", flush=True)
        r = subprocess.run(full, cwd=str(HERE))
        print(f"== END {name} exit {r.returncode} {time.strftime('%H:%M:%S')}", flush=True)
        if r.returncode != 0 or not out_dir.is_dir():
            raise SystemExit(f"STOPPED at {name}: one attempt failed or output missing; retain failed artifacts")
        outputs = _outputs_from_provenance(out_dir, cmd)
        COMPLETE.write_complete(out_dir, generation_id=out_dir.name, status="COMPLETE",
            input_hashes=inputs, code_hashes=code, parameters={"command": cmd}, seeds=None,
            output_hashes=outputs, shapes={}, completed_stages=[name],
            dependency_bundle={"scope": "declared CLI inputs and static local code closure"},
            acceptance_state="REVIEW_PENDING", gates={"tracked_zero_exit": True,
            "provenance_outputs_exact": True})
        ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)
        if not ok:
            raise SystemExit(f"STOPPED at {name}: completion readback failed: {reasons}")
        return True

'''
s = s[:start] + step + s[end:]
s = s.replace('    if a.upstream_tag:                                  # v2:',
              '    if a.upstream_tag and not a.dry:\n        raise SystemExit("--upstream-tag is held until the external generation has a validated complete dependency contract")\n    if a.upstream_tag:                                  # v2:', 1)
s = s.replace('    if Path(HERE / SITES).exists() and not Path(HERE / PLR).exists():',
              '    if a.dry or Path(HERE / SITES).exists():', 1)
s = s.replace('        for line in (HERE / SITES / "crops.txt").read_text(encoding="utf-8").splitlines():',
              '        for line in ((HERE / SITES / "crops.txt").read_text(encoding="utf-8").splitlines() if not a.dry else []):', 1)
s = s.replace('    print(f"== MEDIUM {s} {G} DONE {time.strftime(\'%H:%M:%S\')}")',
              '    print(f"== MEDIUM {s} {G} STRUCTURAL OUTPUTS COMPLETE; scientific and author gates pending")', 1)
rendered = s.encode("utf-8")
if DST.exists():
    assert DST.read_bytes() == rendered, "v4 differs; preserve it and review manually"
    print(f"verified {DST}")
else:
    DST.write_bytes(rendered)
    print(f"created {DST}")
