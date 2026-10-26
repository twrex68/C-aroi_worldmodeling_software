"""Release only verified native Stage C with a stopped-owner restart guard.

REUSE CHECK: v28 owns C34 selection, tracked provenance, v9 retention and the
numbered owner reports. owned_process_v2 adds stopped-job reconciliation.
This is the next same-line runner; ordinary stages remain held.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s12_medium_chain_v28.py"
TARGET = HERE / "c1_s12_medium_chain_v29.py"
EXPECTED = "d506e44476418a28e38b2d090601e932db5211409e65cfd73cea89ce465890b0"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v28 edit site: " + old[:70])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v28 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '"""c1_s12_medium_chain_v28.py — held native owner retry guard from v27.',
                '"""c1_s12_medium_chain_v29.py — source-only release with host-restart binding.\n'
                'REUSE CHECK: v28 owns C34, v9, tracker v3 and owner attempts; owner v2\n'
                'checks the stopped Windows job. Other stages stay held.\n\n'
                'c1_s12_medium_chain_v28.py — held native owner retry guard from v27.')
    body = once(body,
        '        if not all(present) or any(p.is_symlink() for p in (start, result, lock)):\n'
        '            raise SystemExit("HOLD: native owner attempt has incomplete or linked records")',
        '''        if present == [True, False, True]:
            try:
                orphan = json.loads(start.read_text(encoding="utf-8"))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                raise SystemExit(f"HOLD: abandoned owner start unreadable: {exc}")
            if (orphan.get("schema") != "owned-process-start-v1"
                    or orphan.get("command") != command
                    or Path(orphan.get("project", "")).resolve() != PV.PROJECT.resolve()
                    or Path(orphan.get("cwd", "")).resolve() != HERE
                    or Path(orphan.get("work", "")).resolve() != work_dir
                    or Path(orphan.get("out", "")).resolve() != out_dir
                    or any(orphan.get("limits", {}).get(k) != v
                           for k, v in expected_limits.items())):
                raise SystemExit("HOLD: abandoned owner differs from frozen command or limits")
            recovery = subprocess.run(
                [sys.executable, "-m", "world_model.owned_process_v2",
                 "--reconcile-report", str(stem), "--project", str(PV.PROJECT)],
                cwd=str(PV.PROJECT / "ChatGPT"), capture_output=True, text=True,
                timeout=30)
            if recovery.returncode:
                raise SystemExit("HOLD: owner stop cannot be verified: " +
                                 recovery.stderr[-500:])
            present = [p.exists() for p in (start, result, lock)]
        if not all(present) or any(p.is_symlink() for p in (start, result, lock)):
            raise SystemExit("HOLD: native owner attempt has incomplete or linked records")''')
    body = once(body,
        '''                or not ((ended.get("state") == "WORKER_EXITED"
                         and ended.get("exit_code") == 0)
                        or (ended.get("state") == "WORKER_FAILURE"
                            and type(ended.get("exit_code")) is int
                            and ended["exit_code"] != 0))):''',
        '''                or not (ended.get("state") == "HOST_INTERRUPTED"
                        and ended.get("reconciled_after_host_event") is True
                        and ended.get("exit_code") is None)):
            raise SystemExit("HOLD: native owner identity, limits or stopped state mismatch")
        if attempt >= 2:
            raise SystemExit("HOLD: one retained-source restart exhausted")
        if False:''')
    # The replacement above preserves the original raise as an unreachable
    # syntactic tail; remove it exactly so the next version has one clear gate.
    body = once(body,
        '        if False:\n            raise SystemExit("HOLD: native owner identity, limits or stopped state mismatch")\n', '')
    body = once(body,
        '    ap.add_argument("--verified-native-source", default=None, help="approved verified native Stage C source profile; runner remains held")',
        '    ap.add_argument("--verified-native-source", default=None, help="approved verified native Stage C source profile")\n'
        '    ap.add_argument("--allow-native-source-run", action="store_true", help="opt-in Stage C only; other stages remain held")')
    body = once(body,
        '    if a.verified_native_source and a.stop_after != "C":',
        '    if a.allow_native_source_run and (not a.verified_native_source or a.stop_after != "C" or a.upstream_tag):\n'
        '        raise SystemExit("HOLD: source release requires verified native source and stop-after C")\n'
        '    if a.verified_native_source and a.stop_after != "C":')
    body = once(body,
        '        if not RUN_ENABLED:\n            raise SystemExit(f"HOLD before {name}: dependency and completion audit is open; no launch or reuse")',
        '        if not RUN_ENABLED and not (a.allow_native_source_run and name == "stageC"\n'
        '                                    and a.verified_native_source and a.stop_after == "C"):\n'
        '            raise SystemExit(f"HOLD before {name}: dependency and completion audit is open; no launch or reuse")')
    body = once(body,
        '        owner_report = None\n        if native_source and not (out_dir / "COMPLETE.json").exists():',
        '''        owner_report = None
        if native_source and a.allow_native_source_run:
            if not a.native_job_report:
                raise SystemExit("HOLD: native report base required")
            report_base = (HERE / a.native_job_report).resolve()
            if (not report_base.is_relative_to(PV.PROJECT) or report_base.suffix
                    or not report_base.parent.is_dir()):
                raise SystemExit("HOLD: unsafe native report base")
            contract_path = report_base.with_name(report_base.name + ".contract.json")
            temporary = contract_path.with_name(contract_path.name + ".tmp")
            snapshot = dict(schema="native-stage-c-launch-contract-v1", inputs=inputs,
                            code=code, command=full,
                            limits=[a.native_job_memory_bytes, a.native_job_output_bytes,
                                    a.native_job_min_free_bytes, a.native_job_wall_seconds,
                                    a.native_job_cpu_count])
            if temporary.exists():
                raise SystemExit("HOLD: incomplete native launch contract")
            if contract_path.exists():
                if json.loads(contract_path.read_text(encoding="utf-8")) != snapshot:
                    raise SystemExit("HOLD: native code, inputs, runtime or limits changed")
            else:
                if any(report_base.parent.glob(report_base.name + "_[0-9][0-9][0-9][0-9].*")):
                    raise SystemExit("HOLD: owner attempt exists without launch contract")
                COMPLETE._atomic_write_json(contract_path, snapshot)
        if native_source and not (out_dir / "COMPLETE.json").exists():''')
    body = once(body, '"-m", "world_model.owned_process_v1",',
                '"-m", "world_model.owned_process_v2",')
    ast.parse(body, filename=str(TARGET))
    if "RUN_ENABLED = False" not in body or body.count('"world_model.owned_process_v2"') != 2:
        raise SystemExit("REFUSED: source-only hold or owner selection changed")
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v29 exists with different content")
    else:
        tmp = TARGET.with_name(TARGET.name + ".tmp")
        with tmp.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
        tmp.replace(TARGET)
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
