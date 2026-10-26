"""Extend the one held runner for an opt-in whole-sheet review Stage D.

REUSE CHECK: v29 owns C34 source selection, exact signatures, tracking,
completion holds and numbered Windows owner attempts. v56 owns Stage D terrain;
owned_process_v3 owns bounded retained-work entry. Extend these lines only.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s12_medium_chain_v29.py"
TARGET = HERE / "c1_s12_medium_chain_v30.py"
EXPECTED = "21bb07b3b64e7e4896bdaed2454b42cda8891bd9b0d5289029d79807db303b66"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: runner v29 edit site changed: " + old[:90])
    return body.replace(old, new, 1)


REVIEW_HELPERS = '''def _verified_review_source(evidence_raw, field, slug):
    """Bind a pending C34 field to an independent source receipt, not acceptance."""
    if not evidence_raw:
        raise SystemExit("HOLD: review Stage D needs independent source evidence")
    receipt = (HERE / evidence_raw).resolve()
    if not receipt.is_file() or not receipt.is_relative_to(PV.PROJECT):
        raise SystemExit("HOLD: source receipt missing or outside project")
    proof = json.loads(receipt.read_text(encoding="utf-8"))
    if (proof.get("schema") != "verified-native-stage-c-source-evidence-v1"
            or proof.get("passed") is not True
            or proof.get("terrain_accepted") is not False
            or proof.get("runner_scientific_reuse_valid") is not False
            or (PV.PROJECT / proof.get("generation", "")).resolve() != field
            or proof.get("fields") != 50):
        raise SystemExit("HOLD: source receipt does not bind pending exact field")
    npz = field / f"{slug}_uplift_field.npz"
    if not npz.is_file() or PV.sha256(npz) != proof.get("npz_sha256"):
        raise SystemExit("HOLD: source field differs from independent receipt")
    checks = proof.get("checks", {})
    for name in ("primary", "delayed", "checker", "source_profile",
                 "producer_table", "provenance", "owner_result", "pending_complete"):
        ref = checks.get(name, {})
        p = (PV.PROJECT / ref.get("path", "")).resolve()
        if (not p.is_relative_to(PV.PROJECT) or not p.is_file()
                or PV.sha256(p) != ref.get("sha256")):
            raise SystemExit(f"HOLD: source evidence member changed: {name}")
    return PV.sha256(receipt)


def _review_owner_attempt(report_raw, out_dir, work_dir, command, limits, snapshot):
    """One stopped-host retry; retain partial output and exact Stage D work."""
    base = (HERE / report_raw).resolve()
    if (not base.is_relative_to(PV.PROJECT) or base.suffix
            or not base.parent.is_dir() or base.exists()):
        raise SystemExit("HOLD: unsafe review owner report base")
    contract = base.with_name(base.name + ".contract.json")
    if contract.exists():
        if json.loads(contract.read_text(encoding="utf-8")) != snapshot:
            raise SystemExit("HOLD: review launch command, inputs, code or limits changed")
    elif any(base.parent.glob(base.name + "_????.*")):
        raise SystemExit("HOLD: owner attempts without frozen review contract")
    else:
        COMPLETE._atomic_write_json(contract, snapshot)
    expected_limits = dict(zip(("memory_bytes", "output_bytes", "min_free_bytes",
                                "wall_seconds", "cpu_count"), limits))
    for attempt in (1, 2):
        stem = base.with_name(f"{base.name}_{attempt:04d}")
        start = stem.with_name(stem.name + ".start.json")
        result = stem.with_name(stem.name + ".result.json")
        lock = stem.with_name(stem.name + ".lock")
        if not any(p.exists() for p in (start, result, lock)):
            if attempt == 1 and (work_dir.exists() or out_dir.exists()):
                raise SystemExit("HOLD: review work or output exists without owner")
            if attempt == 2 and (not work_dir.is_dir() or not any(work_dir.iterdir())):
                raise SystemExit("HOLD: no retained Stage D checkpoint evidence")
            return stem, attempt == 2
        if not start.is_file() or not lock.is_file() or start.is_symlink() or lock.is_symlink():
            raise SystemExit("HOLD: incomplete or linked review owner records")
        began = json.loads(start.read_text(encoding="utf-8"))
        if (began.get("schema") != "owned-process-start-v1"
                or began.get("command") != command
                or Path(began.get("work", "")).resolve() != work_dir
                or Path(began.get("out", "")).resolve() != out_dir
                or any(began.get("limits", {}).get(k) != v for k, v in expected_limits.items())):
            raise SystemExit("HOLD: prior review owner command, paths or limits differ")
        if not result.exists():
            r = subprocess.run([sys.executable, "-m", "world_model.owned_process_v3",
                                "--reconcile-report", str(stem), "--project", str(PV.PROJECT)],
                               cwd=str(PV.PROJECT / "ChatGPT"), capture_output=True,
                               text=True, timeout=30)
            if r.returncode:
                raise SystemExit("HOLD: stopped review owner cannot be reconciled: " + r.stderr[-400:])
        ended = json.loads(result.read_text(encoding="utf-8"))
        if (ended.get("schema") != "owned-process-result-v1"
                or Path(ended.get("start_record", "")).resolve() != start
                or ended.get("accounting", {}).get("active_processes") != 0):
            raise SystemExit("HOLD: review owner result differs or process remains active")
        if ended.get("state") == "WORKER_EXITED" and ended.get("exit_code") == 0:
            raise SystemExit("HOLD: review Stage D completed; independent readback pending")
        if (ended.get("state") != "HOST_INTERRUPTED"
                or ended.get("reconciled_after_host_event") is not True):
            raise SystemExit("HOLD: prior review attempt failed or hit a resource limit")
        if attempt == 2:
            raise SystemExit("HOLD: one review Stage D host retry exhausted")
        if out_dir.exists():
            archive = out_dir.with_name("_retained_" + out_dir.name + "_0001")
            if archive.exists() or out_dir.is_symlink() or not out_dir.is_dir():
                raise SystemExit("HOLD: partial review output cannot be retained safely")
            out_dir.rename(archive)
            COMPLETE._atomic_write_json(archive / "RETAINED_ATTEMPT.json",
                dict(schema="stage-d-review-retained-attempt-v1", output=str(out_dir),
                     work=str(work_dir), command_sha256=_digest(command),
                     owner_result_sha256=PV.sha256(result)))
    raise SystemExit("HOLD: review owner attempt count invalid")


'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v29 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '"""c1_s12_medium_chain_v29.py — source-only release with host-restart binding.',
                '"""c1_s12_medium_chain_v30.py — opt-in Stage D review candidate.\n'
                'REUSE CHECK: v29 owns the single runner and C34 source receipt;\n'
                'v56 owns terrain and owner v3 owns checked retained-work retry.\n\n'
                'c1_s12_medium_chain_v29.py — source-only release with host-restart binding.')
    body = once(body, '\ndef _code_signatures(', '\n' + REVIEW_HELPERS + 'def _code_signatures(')
    body = once(body,
                'if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py") or os.environ.get("CEAROI_PROJECT"):',
                'if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py") or os.environ.get("CEAROI_PROJECT"):')
    body = once(body,
                '    native_driver = cmd[0] == "l3_mountain_lem_v45.py"\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v2.json" if native_driver else "s13_stage_d_input_contract_v1.json")',
                '    review_driver = cmd[0] == "l3_mountain_lem_v56.py"\n'
                '    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py")\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v3.json" if review_driver else\n'
                '                            "s13_stage_d_input_contract_v2.json" if native_driver else\n'
                '                            "s13_stage_d_input_contract_v1.json")')
    start_d = body.index('def _stage_d_signatures(')
    end_d = body.index('\ndef _seam_signatures(', start_d)
    stage_d = once(body[start_d:end_d],
                   '    code = _code_signatures((HERE / cmd[0]).resolve())\n'
                   '    inputs = _base_input_signatures(cmd)',
                   '    code = _code_signatures((HERE / cmd[0]).resolve())\n'
                   '    if review_driver:\n'
                   '        owner = PV.PROJECT / "ChatGPT/world_model/owned_process_v3.py"\n'
                   '        code[PV.rel(owner)] = PV.sha256(owner)\n'
                   '    inputs = _base_input_signatures(cmd)')
    body = body[:start_d] + stage_d + body[end_d:]
    body = once(body, '    if contract.get("status") != "AUDIT_ONLY":\n        raise SystemExit("HOLD: Stage D input contract status changed")',
                '    if contract.get("status") != ("REVIEW_CANDIDATE" if review_driver else "AUDIT_ONLY"):\n'
                '        raise SystemExit("HOLD: Stage D input contract status changed")\n'
                '    if review_driver and "--lone-cone-local-ceiling" not in cmd:\n'
                '        raise SystemExit("HOLD: review Stage D lacks approved local-ceiling option")')
    body = once(body,
                '    ap.add_argument("--allow-native-source-run", action="store_true", help="opt-in Stage C only; other stages remain held")',
                '    ap.add_argument("--allow-native-source-run", action="store_true", help="opt-in Stage C only; other stages remain held")\n'
                '    ap.add_argument("--allow-native-review-stage-d", action="store_true", help="opt-in verified-source Stage D review candidate only")\n'
                '    ap.add_argument("--native-source-evidence", default=None, help="independent pending C34 source receipt")\n'
                '    ap.add_argument("--native-review-workers", type=int, default=4)')
    body = once(body,
                '    if a.verified_native_source and a.stop_after != "C":\n        raise SystemExit("HOLD: verified native import is source-only; select --stop-after C")',
                '    if a.allow_native_review_stage_d and (not a.verified_native_source or a.stop_after != "D"\n'
                '            or a.allow_native_source_run or a.upstream_tag or not 1 <= a.native_review_workers <= 4):\n'
                '        raise SystemExit("HOLD: review Stage D requires verified source, stop-after D and 1..4 workers")\n'
                '    if a.verified_native_source and a.stop_after != ("D" if a.allow_native_review_stage_d else "C"):\n'
                '        raise SystemExit("HOLD: verified native branch has the wrong stop stage")')
    body = once(body,
                '        if not RUN_ENABLED and not (a.allow_native_source_run and name == "stageC"\n'
                '                                    and a.verified_native_source and a.stop_after == "C"):',
                '        if not RUN_ENABLED and not ((a.allow_native_source_run and name == "stageC"\n'
                '                                     and a.verified_native_source and a.stop_after == "C")\n'
                '                                    or (a.allow_native_review_stage_d and name == "stageD"\n'
                '                                        and a.verified_native_source and a.stop_after == "D")):')
    body = once(body,
                '            ok, reasons = COMPLETE.stage_reusable(dep, *identity)\n'
                '            if not ok:\n'
                '                raise SystemExit(f"STOPPED before {name}: dependency {n} is not accepted: {reasons}")',
                '            if not (a.allow_native_review_stage_d and name == "stageD" and dep == (HERE / FLD).resolve()):\n'
                '                ok, reasons = COMPLETE.stage_reusable(dep, *identity)\n'
                '                if not ok:\n'
                '                    raise SystemExit(f"STOPPED before {name}: dependency {n} is not accepted: {reasons}")')
    body = once(body,
                '        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"',
                '        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"\n'
                '        native_review = name == "stageD" and a.allow_native_review_stage_d')
    body = once(body,
                '        if out_dir.exists():\n            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)',
                '        if native_review:\n'
                '            inputs["source_evidence"] = source_receipt_hash\n'
                '            full = [sys.executable, tracked_name, "--retries", "0",\n'
                '                    "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]\n'
                '            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,\n'
                '                      a.native_job_min_free_bytes, a.native_job_wall_seconds,\n'
                '                      a.native_job_cpu_count)\n'
                '            if any(v is None or v <= 0 for v in limits) or not a.native_job_report:\n'
                '                raise SystemExit("HOLD: review Stage D needs positive owned limits and report")\n'
                '            snapshot = dict(schema="stage-d-review-launch-contract-v1", inputs=inputs,\n'
                '                            code=code, command=full, limits=list(limits),\n'
                '                            source_receipt_sha256=source_receipt_hash)\n'
                '            owner_report, resume_review = _review_owner_attempt(\n'
                '                a.native_job_report, out_dir, (HERE / _one_flag(cmd, "--work", True)).resolve(),\n'
                '                full, limits, snapshot)\n'
                '        if out_dir.exists():\n            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)')
    body = once(body,
                '        if name == "stageD" and "--work" in cmd:',
                '        if name == "stageD" and "--work" in cmd and not native_review:')
    body = once(body,
                '        if native_source:\n            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,',
                '        if native_review:\n'
                '            work_review = (HERE / _one_flag(cmd, "--work", True)).resolve()\n'
                '            owner_cmd = [sys.executable, "-m", "world_model.owned_process_v3",\n'
                '                "--project", str(PV.PROJECT), "--cwd", str(HERE),\n'
                '                "--work", str(work_review), "--out", str(out_dir),\n'
                '                "--report", str(owner_report),\n'
                '                *(["--resume-work"] if resume_review else []),\n'
                '                "--memory-bytes", str(a.native_job_memory_bytes),\n'
                '                "--output-bytes", str(a.native_job_output_bytes),\n'
                '                "--min-free-bytes", str(a.native_job_min_free_bytes),\n'
                '                "--wall-seconds", str(a.native_job_wall_seconds),\n'
                '                "--cpu-count", str(a.native_job_cpu_count), "--", *full]\n'
                '            r = subprocess.run(owner_cmd, cwd=str(PV.PROJECT / "ChatGPT"))\n'
                '        elif native_source:\n            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,')
    body = once(body,
                '        inputs_after, code_after = _signatures(name, s, part, cmd, needs)\n'
                '        if inputs_after != inputs or code_after != code:',
                '        inputs_after, code_after = _signatures(name, s, part, cmd, needs)\n'
                '        if native_review:\n'
                '            inputs_after["source_evidence"] = _verified_review_source(\n'
                '                a.native_source_evidence, (HERE / FLD).resolve(), s)\n'
                '        if inputs_after != inputs or code_after != code:')
    body = once(body,
                '    FR, FLD, LEM, SG, GLA, V17 = (gen("fjord_regions"), gen("uplift_field"), gen("mountain_lem"), gen("seam_grade"),\n'
                '                                  gen("glacial"), gen("heights_v17"))',
                '    FR, FLD, LEM, SG, GLA, V17 = (gen("fjord_regions"), gen("uplift_field"), gen("mountain_lem"), gen("seam_grade"),\n'
                '                                  gen("glacial"), gen("heights_v17"))\n'
                '    if a.allow_native_review_stage_d:\n'
                '        if not a.native_source_evidence:\n'
                '            raise SystemExit("HOLD: review source receipt required")\n'
                '        receipt_path = (HERE / a.native_source_evidence).resolve()\n'
                '        if not receipt_path.is_file() or not receipt_path.is_relative_to(PV.PROJECT):\n'
                '            raise SystemExit("HOLD: review source receipt path invalid")\n'
                '        selected = json.loads(receipt_path.read_text(encoding="utf-8"))\n'
                '        FLD = str((PV.PROJECT / selected.get("generation", "")).resolve())')
    body = once(body,
                '    if a.verified_native_source:\n        if a.upstream_tag:',
                '    if a.verified_native_source:\n        if a.upstream_tag:')
    body = once(body,
                '        step("stageC", FLD, "Stage C v34: exact verified native source import with verified retained-source restart; no recomputation or terrain acceptance",\n'
                '             ["l3_uplift_field_v34.py", "--slug", s, "--part", part_arg,\n'
                '              "--verified-native-source", str(source_profile), "--out", FLD])',
                '        if a.allow_native_review_stage_d:\n'
                '            source_receipt_hash = _verified_review_source(a.native_source_evidence,\n'
                '                (HERE / FLD).resolve(), s)\n'
                '            verified_stages[(HERE / FLD).resolve()] = ({"source_evidence": source_receipt_hash}, {})\n'
                '        else:\n'
                '            step("stageC", FLD, "Stage C v34: exact verified native source import with verified retained-source restart; no recomputation or terrain acceptance",\n'
                '                 ["l3_uplift_field_v34.py", "--slug", s, "--part", part_arg,\n'
                '                  "--verified-native-source", str(source_profile), "--out", FLD])')
    body = once(body,
                '    driver_name = "l3_mountain_lem_v45.py" if a.verified_native_source else "l3_mountain_lem_v44.py"',
                '    driver_name = ("l3_mountain_lem_v56.py" if a.allow_native_review_stage_d else\n'
                '                   "l3_mountain_lem_v45.py" if a.verified_native_source else\n'
                '                   "l3_mountain_lem_v44.py")\n'
                '    if a.allow_native_review_stage_d:\n'
                '        wi = d_args.index("--workers")\n'
                '        d_args[wi + 1] = str(a.native_review_workers)\n'
                '        d_args += ["--lone-cone-local-ceiling"]')
    body = once(body,
                '         [driver_name, "--slug", s, "--field", FLD, "--out", LEM, "--work", f"{a.work}/{s}"] + d_args +',
                '         [driver_name, "--slug", s, "--field", FLD, "--out", LEM, "--work",\n'
                '          str((HERE / LEM).resolve().parent / ("_work_" + Path(LEM).name))\n'
                '          if a.allow_native_review_stage_d else f"{a.work}/{s}"] + d_args +')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v30 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
