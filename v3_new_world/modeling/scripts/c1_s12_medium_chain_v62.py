"""c1_s12_medium_chain_v62.py - the chain owns an opt-in route to the typed slice.
REUSE CHECK: v61 unchanged except one new exempted branch, --receiving-join-slice,
which verifies the manifest's plains_fit pin (candidate name equals this runner's
declaration; producer sha equals the manifest code pin) and invokes the producer's
own --receiving-join-profile route. Every other invocation still hits the
EARTH_WORKFLOW_HOLD. See _s12_patchers/make_medium_chain_v62.py.

c1_s12_medium_chain_v61.py - the plains_fit binding adopts the typed slice producer.
REUSE CHECK: v60 unchanged except the three opt-in plains_fit literals, which move
from l3_plains_stage_v126.py to l3_plains_stage_v127.py (v126 plus the supported
--receiving-join-profile route, kernel byte-identical; unit-1 replay bit-exact to
the accepted attempt-7 payload). No --bind flag still presents exactly runner
v59's selections. See _s12_patchers/make_medium_chain_v61.py.

c1_s12_medium_chain_v60.py - manifest-bound production integration candidates.
REUSE CHECK: v59 owns the held chain, review branches and every hold; the pinned
production manifest owns candidate identities (LP_VERSION_RECONCILIATION_2026-11-08.md,
LP_ALIGNMENT_REVIEW_2026-11-07.md phase 2). With no --bind flag every selection and
guard is v59's; the hold wording now reads the retained land spacing from the
manifest instead of a hard-coded figure. Each swap is opt-in per stage, verified
against the manifest's pinned candidate identity before any selection is honored,
and its window proof is pending: binding changes selection evidence, never
qualification, acceptance or launch. See _s12_patchers/make_medium_chain_v60.py.

c1_s12_medium_chain_v36.py — verified selective carving review.
REUSE CHECK: extend v35 owner/contracts with pinned copied-checkpoint admission.
Default commands and downstream holds remain intact.

c1_s12_medium_chain_v35.py — opt-in verified bed derivative review.
REUSE CHECK: v34 owns the runner/recovery; v7 binds the verified derivative.
All default scientific commands remain unchanged; downstream stays held.

c1_s12_medium_chain_v34.py — checked R149 recovery of the v61 Stage D review candidate.
REUSE CHECK: v33 owns the frozen scientific command, source receipt and owner
contract. Owner v3 already resumes retained work. v34 only verifies the saved
restart/checkpoint evidence and spends the residual R148 wall budget.

c1_s12_medium_chain_v33.py — v61 Stage D review candidate.
REUSE CHECK: v32 owns the held runner; v33 binds only v61 and contract v6.

c1_s12_medium_chain_v32.py — repaired lone-height Stage D review candidate.
REUSE CHECK: v31 owns the held verified-source runner; v32
binds only the author-directed v60 height-budget option.

c1_s12_medium_chain_v31.py — exact-anomaly Stage D review candidate.
REUSE CHECK: v30 owns the one held runner and review branch;
v59 owns the author-directed count/height exception.

c1_s12_medium_chain_v30.py — opt-in Stage D review candidate.
REUSE CHECK: v29 owns the single runner and C34 source receipt;
v56 owns terrain and owner v3 owns checked retained-work retry.

c1_s12_medium_chain_v29.py — source-only release with host-restart binding.
REUSE CHECK: v28 owns C34, v9, tracker v3 and owner attempts; owner v2
checks the stopped Windows job. Other stages stay held.

c1_s12_medium_chain_v28.py — held native owner retry guard from v27.
REUSE CHECK: v27 owns C34, v9 retry, tracked-run v3 and Windows job limits.
This same-line version binds fresh owner attempts and checks stopped state.

c1_s12_medium_chain_v27.py — held native resource-owner binding from v26.
REUSE CHECK: v26 owns tracked native import and retry; the existing world_model Windows job owns limits.

c1_s12_medium_chain_v26.py — held native scratch provenance repair from v25.
REUSE CHECK: v25 selects C34; tracked-run v3 keeps retained scratch out of generation provenance.

c1_s12_medium_chain_v25.py — held C34 source-only import selection from v24.
REUSE CHECK: existing v24 runner and v9 retry, C34 full-native branch; same-line selection only.

c1_s12_medium_chain_v20.py — held approved physical-lake input binding from v19.
REUSE CHECK: v19 runner and Stage F signature; same runner line, launch held.

c1_s12_medium_chain_v19.py — held fjord-mask shape guard from v18.

REUSE CHECK: _s12_patchers/make_medium_chain_v6.py and
ChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md. The same installed
parameterized chain is extended; no parallel runner or producer is added.

The producer choices and terrain mathematics are unchanged from v3. A stage is
reused only through a validated, hash-bound mechanical COMPLETE record. Invalid
or partial existing output causes a stop; it is never overwritten. The producer
launch is held until implicit dependencies are audited; once enabled, only one
tracked attempt is made without nested retries. COMPLETE means structurally verified
stage artifacts, not scientific/visual terrain acceptance. No sheet run is
authorized merely by this script's installation.

REUSE CHECK: see _s12_patchers/make_medium_chain_v4.py and
ChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md.
"""
import argparse, ast, hashlib, importlib.metadata, json, os, struct, subprocess, sys, time, zipfile


def _hold_spacing_text():
    # v60: the retained land spacing comes from the production manifest
    # (land_spacing_m), retiring v59's hard-coded 250 m wording. A read
    # failure names the manifest rather than guessing a number.
    from pathlib import Path as _P
    try:
        selected = None
        argv = sys.argv[1:]
        for i, token in enumerate(argv[:-1]):
            if token == "--production-bindings":
                selected = _P(argv[i + 1])
        if selected is None:
            selected = (_P(__file__).resolve().parents[3]
                        / "ChatGPT/world_model/profiles/lp_production_manifest_v2.json")
        spacing = json.loads(selected.read_text(encoding="utf-8"))["land_spacing_m"]
        return f"retained {spacing} m"
    except Exception:
        return "the production manifest's retained land-spacing"


def _require_qualified_earth_workflow():
    # ALL terrain types/families: 6–12 varied, qualified Earth examples per
    # affected subclass must seed adapted structure and support real pre/post
    # comparisons. No exact copies. Preserve the manifest's retained land
    # spacing through downstream/export.
    # Audit F1: v43 has no post-comparison producer. Refuse BEFORE scientific work.
    # No flag/receipt bypass: a later version must qualify the real lifecycle.
    raise SystemExit("EARTH_WORKFLOW_HOLD: post-comparison execution and native "
                     f"{_hold_spacing_text()} workflow are not qualified; no producer launched")


if __name__ == "__main__" and "--compare-saved" not in sys.argv and "--fine-review" not in sys.argv and "--receiving-join-slice" not in sys.argv:
    _require_qualified_earth_workflow()

import cearoi_provenance_v1 as PV
import s13_complete_v10 as COMPLETE
import cearoi_districts_loader_v1 as DL
import cearoi_districts_loader_v2 as DL2
import cearoi_sheet_geom_v2 as SG2
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
RF = "../intermediates/rf1"
ARGS = json.loads((HERE / "s12_medium_stage_args_v1.json").read_text(encoding="utf-8"))["sheets"]
FJORD_SHEETS = {"lp", "kethara", "kal_torith", "arisca_ulthwain", "ela_tarem", "maris", "sironia"}
G5_SET = "rel=24:0;kvar=0;peakfit=1;t=50"
DISTRICTS = f"{RF}/fjord_districts_20261002_v1/fjord_districts.npz"
MF = {"ela_tarem": "0.35", "lp": "0.35"}                                   # R124-1; others 0.45
ALTB_MASK = f"{RF}/alturasia_low_basin_20261003_v1/alturasia_low_basin_mask.npz"   # R124-2 (to be tracked before Alturasia)
INTERIORS_COMMON = ["--floor-soft-band", "0.03", "--vfloor-pct", "5", "--lake-r12-all", "--lake-r12-delta", "--lake-r12-orig",
                    "--floor-crest-cap", "0.70", "--stable-seed", "--outlet-to-sea", "--outlet-side-deg", "25",
                    "--outlet-fill-spill", "--outlet-slope-limit", "30", "--outlet-path-smooth", "8",
                    "--interior-hill-texture", "100", "--lift-remap", "--pass-open-grade", "0.05", "--pass-flank-min", "0.4",
                    "--outlet-sanctioned-mtn", "--outlet-mode", "valley", "--outlet-max-notch-m", "1000",
                    "--outlet-pace-m-per-km", "4", "--outlet-fill-basin-mask", "--fill-texture", "100"]
AUTH = "R120, R121-R125 (the medium update); audit F104-F120"
RUN_ENABLED = False  # Stage C input inventory is audit-only; no producer launch or reuse

# v60: per-stage production-manifest bindings (LP_VERSION_RECONCILIATION_2026-11-08.md;
# alignment review phase 2). Every swap is opt-in: with no --bind flag the selections
# below leave v59's behavior unchanged. The declarations are recorded statements for
# the static extractor, never launch sites; per-swap window proofs remain pending and
# belong to the integration allowance, which these bindings do not grant or spend.
PRODUCTION_BINDING_STAGES = ("controls", "uplift", "mountain_carve", "fit_floor", "seams",
                             "glacial", "plains_fit", "interiors", "drainage",
                             "comparison", "gis_export")
PRODUCTION_STAGE_DECLARATIONS = {
    "controls": "l3_source_support_v26.py",
    "uplift": "l3_uplift_field_v35.py",
    "mountain_carve": "l3_mountain_lem_v63.py",
    "fit_floor": "l3_mountain_lem_v64.py",
    "seams": "l3_seam_grade_v15.py",
    "glacial": "l3_glacial_v12.py",
    "plains_fit": "l3_plains_stage_v127.py",
    "interiors": "l3_mountain_interiors_v14.py",
    "drainage": "l3_drainage_integrity_v14.py",
    "comparison": "c1_dem_anchors_v8.py",
    "gis_export": "ChatGPT/gis_conversion_pilot_20261002_v1/run_pilot_v3.py",
}
_BOUND = frozenset()


def _producer_path(raw):
    """A producer literal with a '/' is repository-relative (the GIS pilot); others live beside this runner."""
    return (PV.PROJECT / raw).resolve() if "/" in raw else (HERE / raw).resolve()


def _verified_binding_manifest(raw, bound):
    """Verify each opted-in stage's pinned candidate identity before any selection is honored."""
    path = Path(raw) if Path(raw).is_absolute() else (PV.PROJECT / raw)
    path = path.resolve()
    if not path.is_file() or not path.is_relative_to(PV.PROJECT):
        raise SystemExit("HOLD: production bindings manifest missing or outside the project")
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("schema") != "terrain-production-readiness-v1" or doc.get("production_authorized") is not False:
        raise SystemExit("HOLD: production bindings manifest schema or authorization mismatch")
    code = {row["path"]: row["sha256"] for row in doc.get("code", [])}
    stages = {row["id"]: row for row in doc.get("stages", [])}
    for stage in sorted(bound):
        row = stages.get(stage)
        declared = PRODUCTION_STAGE_DECLARATIONS.get(stage)
        if row is None or declared is None:
            raise SystemExit(f"HOLD: {stage} is not a bindable manifest stage")
        candidate = row["candidate_path"]
        if PurePosixPath(candidate).name != PurePosixPath(declared).name:
            raise SystemExit(f"HOLD: {stage} manifest candidate differs from this runner's declaration")
        target = (PV.PROJECT / candidate).resolve()
        if not target.is_file() or code.get(candidate) != PV.sha256(target):
            raise SystemExit(f"HOLD: {stage} candidate identity differs from the pinned manifest")
    return doc


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _flag_values(cmd, flag):
    """Read one-token path flags; --extra consumes paths until the next flag."""
    values = []
    for i, token in enumerate(cmd):
        if token != flag:
            continue
        if flag == "--extra":
            j = i + 1
            while j < len(cmd) and not str(cmd[j]).startswith("--"):
                values.append(cmd[j]); j += 1
        else:
            if i + 1 >= len(cmd) or str(cmd[i + 1]).startswith("--"):
                raise SystemExit(f"STOPPED: {flag} lacks a path")
            values.append(cmd[i + 1])
    return values


def _one_flag(cmd, flag, required=False):
    values = _flag_values(cmd, flag)
    if len(values) > 1 or (required and len(values) != 1):
        raise SystemExit(f"STOPPED: expected {'one' if required else 'at most one'} {flag} path")
    return values[0] if values else None


def _native_owner_report_attempt(report_raw, out_dir, work_dir, command, limits,
                                 profile_sha256, producer_name):
    """Bind a fresh owner report to all earlier stopped attempts before retry."""
    raw = HERE / report_raw
    if raw.is_symlink() or not raw.parent.is_dir():
        raise SystemExit("HOLD: native owner report parent is missing or linked")
    base = raw.resolve()
    if (not base.is_relative_to(PV.PROJECT) or base.parent == out_dir.parent
            or base.suffix or base.exists()):
        raise SystemExit("HOLD: native owner report base is unsafe or occupied")
    expected_limits = dict(zip(("memory_bytes", "output_bytes", "min_free_bytes",
                                "wall_seconds", "cpu_count"), limits))
    if any(v is None or v <= 0 for v in limits):
        raise SystemExit("HOLD: native source needs positive owned-job limits")
    attempt = 1
    while attempt <= 9999:
        stem = base.with_name(f"{base.name}_{attempt:04d}")
        start = stem.with_name(stem.name + ".start.json")
        result = stem.with_name(stem.name + ".result.json")
        lock = stem.with_name(stem.name + ".lock")
        present = [p.exists() for p in (start, result, lock)]
        if not any(present):
            break
        if present == [True, False, True]:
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
            raise SystemExit("HOLD: native owner attempt has incomplete or linked records")
        try:
            began = json.loads(start.read_text(encoding="utf-8"))
            ended = json.loads(result.read_text(encoding="utf-8"))
            prior_start = Path(ended["start_record"]).resolve()
            active = ended["accounting"]["active_processes"]
            recorded_limits = began["limits"]
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"HOLD: native owner record unreadable: {exc}")
        if (began.get("schema") != "owned-process-start-v1"
                or ended.get("schema") != "owned-process-result-v1"
                or began.get("command") != command
                or Path(began.get("project", "")).resolve() != PV.PROJECT.resolve()
                or Path(began.get("cwd", "")).resolve() != HERE
                or Path(began.get("work", "")).resolve() != work_dir
                or Path(began.get("out", "")).resolve() != out_dir
                or prior_start != start
                or any(recorded_limits.get(k) != v for k, v in expected_limits.items())
                or type(active) is not int or active != 0
                or not (ended.get("state") == "HOST_INTERRUPTED"
                        and ended.get("reconciled_after_host_event") is True
                        and ended.get("exit_code") is None)):
            raise SystemExit("HOLD: native owner identity, limits or stopped state mismatch")
        if attempt >= 2:
            raise SystemExit("HOLD: one retained-source restart exhausted")
        attempt += 1
    if attempt > 9999:
        raise SystemExit("HOLD: native owner attempt count exhausted")
    for path in base.parent.glob(base.name + "_[0-9][0-9][0-9][0-9].*"):
        index = int(path.name[len(base.name) + 1:len(base.name) + 5])
        if index >= attempt:
            raise SystemExit("HOLD: native owner attempt sequence has a gap")
    archives = sorted(out_dir.parent.glob("_recovery_" + out_dir.name +
                                       "_verified_native_[0-9][0-9][0-9][0-9]"))
    for archive in archives:
        manifest = archive / "RETAINED_ATTEMPT.json"
        if archive.is_symlink() or not archive.is_dir() or not manifest.is_file():
            raise SystemExit("HOLD: native recovery archive is incomplete")
        try:
            saved = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            raise SystemExit(f"HOLD: native recovery manifest unreadable: {exc}")
        if (saved.get("schema") != "verified-native-retained-attempt-v1"
                or Path(saved.get("work", "")).resolve() != work_dir
                or Path(saved.get("output", "")).resolve() != out_dir
                or saved.get("selected_profile_sha256") != profile_sha256
                or saved.get("selected_producer") != producer_name):
            raise SystemExit("HOLD: native recovery archive identity mismatch")
    if attempt == 1 and (work_dir.exists() or out_dir.exists() or archives):
        raise SystemExit("HOLD: unowned native work or output cannot be retried")
    if attempt > 1 and not (work_dir.exists() or out_dir.exists() or archives):
        raise SystemExit("HOLD: prior native attempt has no retained evidence")
    return stem


def _verified_review_source(evidence_raw, field, slug, bed_completion=False):
    """Bind a pending C34 field to an independent source receipt, not acceptance."""
    if not evidence_raw:
        raise SystemExit("HOLD: review Stage D needs independent source evidence")
    receipt = (HERE / evidence_raw).resolve()
    if not receipt.is_file() or not receipt.is_relative_to(PV.PROJECT):
        raise SystemExit("HOLD: source receipt missing or outside project")
    proof = json.loads(receipt.read_text(encoding="utf-8"))
    if bed_completion:
        cfg = json.loads((HERE / "s13_stage_d_input_contract_v7.json").read_text(encoding="utf-8"))
        binding = cfg.get("verified_derivative_sources", {}).get(slug)
        if not binding or cfg.get("status") != "REVIEW_CANDIDATE":
            raise SystemExit("HOLD: no verified derivative binding for selected sheet")
        if (receipt != (PV.PROJECT / binding["receipt"]).resolve()
                or field != (PV.PROJECT / binding["generation"]).resolve()
                or proof.get("schema") != "native-source-bed-derivative-readback-v1"
                or proof.get("passed") is not True or proof.get("terrain_complete") is not False
                or proof.get("generation") != field.name
                or proof.get("held_water_bank_changes") != 0 or proof.get("range_changes") != 0):
            raise SystemExit("HOLD: derivative source receipt does not bind exact pending field")
        for relative, expected in binding["artifacts"].items():
            member = (PV.PROJECT / relative).resolve()
            if (not member.is_relative_to(PV.PROJECT) or not member.is_file()
                    or PV.sha256(member) != expected):
                raise SystemExit(f"HOLD: verified derivative artifact changed: {relative}")
        if proof.get("npz_sha256") != PV.sha256(field / f"{slug}_uplift_field.npz"):
            raise SystemExit("HOLD: derivative field differs from independent readback")
        return PV.sha256(receipt)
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


def _review_recovery_evidence(raw, contract, start, result, work_dir):
    """Admit only the recorded restart and unchanged, independently audited work."""
    import datetime
    import xml.etree.ElementTree as ET
    p = (HERE / raw).resolve()
    if not p.is_relative_to(PV.PROJECT) or not p.is_file() or p.is_symlink():
        raise SystemExit("HOLD: recovery evidence path invalid")
    e = json.loads(p.read_text(encoding="utf-8"))
    if e.get("schema") != "stage-d-review-recovery-evidence-v1" or e.get("author_ruling") != "R149":
        raise SystemExit("HOLD: recovery evidence schema/ruling invalid")
    expected = {contract.resolve(), start.resolve(), result.resolve()}
    seen = set()
    event = None
    for item in e.get("files", []):
        f = (PV.PROJECT / item["path"]).resolve()
        if (not f.is_relative_to(PV.PROJECT) or not f.is_file() or f.is_symlink()
                or PV.sha256(f) != item["sha256"] or f in seen):
            raise SystemExit("HOLD: recovery evidence member changed")
        seen.add(f)
        if f.suffix == ".xml":
            event = f
    if seen != expected | ({event} if event else set()) or event is None:
        raise SystemExit("HOLD: recovery evidence members incomplete")
    ns = {"x": "http://schemas.microsoft.com/win/2004/08/events/event"}
    root = ET.parse(event).getroot()
    eid = root.findtext("x:System/x:EventID", namespaces=ns)
    record = root.findtext("x:System/x:EventRecordID", namespaces=ns)
    stamp = root.find("x:System/x:TimeCreated", ns).attrib.get("SystemTime", "")
    data = {n.attrib.get("Name"): n.text for n in root.findall("x:EventData/x:Data", ns)}
    ended = json.loads(result.read_text(encoding="utf-8"))
    end_utc = datetime.datetime.fromisoformat(ended["written_utc"])
    event_utc = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if (eid != "1074" or record != str(e.get("event_record_id"))
            or "MoUsoCoreWorker.exe" not in data.get("param1", "")
            or data.get("param5") != "restart"
            or abs((end_utc - event_utc).total_seconds()) > 10
            or ended.get("state") != "WORKER_FAILURE" or ended.get("exit_code") != 1
            or ended.get("scientific_completion") is not False
            or ended.get("elapsed_seconds") != e.get("owner_elapsed_seconds")):
        raise SystemExit("HOLD: host restart does not match failed owner attempt")
    if (PV.PROJECT / e.get("work", "")).resolve() != work_dir:
        raise SystemExit("HOLD: retained work path differs")
    tiles = e.get("tiles", [])
    names = [t.get("name") for t in tiles]
    if (len(names) != 153 or len(set(names)) != 153
            or names != sorted(names)
            or names.count("tile_0001_part.npz") != 1
            or "tile_0001.npz" in names
            or sum(n.endswith("_part.npz") for n in names) != 1):
        raise SystemExit("HOLD: retained checkpoint manifest invalid")
    actual = {p.name for p in work_dir.glob("tile_*.npz")}
    if actual != set(names):
        raise SystemExit("HOLD: retained checkpoint set changed")
    for t in tiles:
        f = work_dir / t["name"]
        if (not f.is_file() or f.is_symlink() or f.stat().st_size != t["bytes"]
                or PV.sha256(f) != t["sha256"]):
            raise SystemExit("HOLD: retained checkpoint changed: " + t["name"])
    audit = e.get("structural_audit", {})
    if (audit.get("completed"), audit.get("partial"), audit.get("partial_step"),
            audit.get("partial_step_limit"), audit.get("missing_complete_tile"),
            audit.get("complete_checkpoint_binding")) != (
            152, 1, 250, 300, 1,
            "535c47ca69c0b30d736881470f89c5ac80b5950c5db6eb675e5f0923be6df864"):
        raise SystemExit("HOLD: structural checkpoint audit changed")
    return ended["elapsed_seconds"]


def _carve_review_inputs(raw, slug, work=None):
    contract = json.loads((HERE / 's13_stage_d_input_contract_v8.json').read_text(encoding='utf-8'))
    binding = contract['carving_review']
    path = (HERE / raw).resolve()
    if path != (PV.PROJECT / binding['path']).resolve() or PV.sha256(path) != binding['sha256']:
        raise SystemExit('HOLD: carving review binding differs')
    cfg = json.loads(path.read_text(encoding='utf-8'))
    if cfg.get('schema') != 'stage-d-carving-review-binding-v1' or cfg.get('slug') != slug or len(cfg['carve_specs']) != 1:
        raise SystemExit('HOLD: carving review schema/sheet/variant differs')
    for rel, digest in cfg['artifacts'].items():
        member = (PV.PROJECT / rel).resolve()
        if not member.is_relative_to(PV.PROJECT) or member.is_symlink() or not member.is_file() or PV.sha256(member) != digest:
            raise SystemExit('HOLD: carving qualification artifact changed: ' + rel)
    old = json.loads((PV.PROJECT / cfg['baseline_plan']).read_text(encoding='utf-8'))['tiles']
    new = json.loads((PV.PROJECT / cfg['candidate_plan']).read_text(encoding='utf-8'))['tiles']
    if len(old) != len(new) or [r['tile'] for r in old] != list(range(len(old))):
        raise SystemExit('HOLD: plan coverage differs')
    changed = [a['tile'] for a,b in zip(old,new) if any(a[k] != b[k] for k in ('tile','bbox','sig','h_dep'))]
    if changed != cfg['changed_tiles']:
        raise SystemExit('HOLD: changed tile scope differs')
    expected = {f"tile_{r['tile']:04d}.npz" for r in old if r['tile'] not in changed}
    if set(cfg['checkpoints']) != expected:
        raise SystemExit('HOLD: copied checkpoint inventory differs')
    if work is not None:
        if work != (PV.PROJECT / cfg['work']).resolve() or work.is_symlink() or not work.is_dir() or {p.name for p in work.iterdir()} != expected:
            raise SystemExit('HOLD: seeded work does not contain exactly the qualified checkpoints')
        for name,digest in cfg['checkpoints'].items():
            member = work / name
            if member.is_symlink() or not member.is_file() or PV.sha256(member) != digest:
                raise SystemExit('HOLD: copied checkpoint changed: ' + name)
    return cfg


def _review_owner_attempt(report_raw, out_dir, work_dir, command, limits, snapshot,
                          recovery_evidence=None, seeded_work=False):
    """One stopped-host retry; retain partial output and exact Stage D work."""
    base = (HERE / report_raw).resolve()
    if (not base.is_relative_to(PV.PROJECT) or base.suffix
            or not base.parent.is_dir() or base.exists()):
        raise SystemExit("HOLD: unsafe review owner report base")
    contract = base.with_name(base.name + ".contract.json")
    if contract.exists():
        frozen = json.loads(contract.read_text(encoding="utf-8"))
        if frozen != snapshot:
            prior = json.loads(json.dumps(snapshot))
            current_key = PV.rel(Path(__file__))
            old_key = PV.rel(HERE / "c1_s12_medium_chain_v33.py")
            if (not recovery_evidence or current_key not in prior["code"]
                    or PV.sha256(HERE / "c1_s12_medium_chain_v33.py") !=
                    "5b4a9c726b52498753d0b510e6124bab4f3efd10966d641e3604cbcccf252219"):
                raise SystemExit("HOLD: review launch command, inputs, code or limits changed")
            del prior["code"][current_key]
            prior["code"][old_key] = "5b4a9c726b52498753d0b510e6124bab4f3efd10966d641e3604cbcccf252219"
            if frozen != prior:
                raise SystemExit("HOLD: frozen review contract differs beyond runner version")
    elif any(base.parent.glob(base.name + "_????.*")):
        raise SystemExit("HOLD: owner attempts without frozen review contract")
    else:
        COMPLETE._atomic_write_json(contract, snapshot)
    expected_limits = dict(zip(("memory_bytes", "output_bytes", "min_free_bytes",
                                "wall_seconds", "cpu_count"), limits))
    remaining_wall = limits[3]
    for attempt in (1, 2):
        stem = base.with_name(f"{base.name}_{attempt:04d}")
        start = stem.with_name(stem.name + ".start.json")
        result = stem.with_name(stem.name + ".result.json")
        lock = stem.with_name(stem.name + ".lock")
        if not any(p.exists() for p in (start, result, lock)):
            if attempt == 1 and (out_dir.exists() or (work_dir.exists() and not seeded_work)):
                raise SystemExit("HOLD: review work or output exists without owner")
            if attempt == 2 and (not work_dir.is_dir() or not any(work_dir.iterdir())):
                raise SystemExit("HOLD: no retained Stage D checkpoint evidence")
            return stem, attempt == 2 or seeded_work, remaining_wall
        if not start.is_file() or not lock.is_file() or start.is_symlink() or lock.is_symlink():
            raise SystemExit("HOLD: incomplete or linked review owner records")
        began = json.loads(start.read_text(encoding="utf-8"))
        expected_limits["wall_seconds"] = remaining_wall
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
        if ended.get("state") == "WORKER_FAILURE" and recovery_evidence and attempt == 1:
            elapsed = _review_recovery_evidence(recovery_evidence, contract, start, result, work_dir)
        elif (ended.get("state") == "HOST_INTERRUPTED"
                and ended.get("reconciled_after_host_event") is True):
            elapsed = ended.get("elapsed_seconds")
        else:
            raise SystemExit("HOLD: prior review attempt failed or hit a resource limit")
        if not isinstance(elapsed, (int, float)) or not 0 < elapsed < remaining_wall - 60:
            raise SystemExit("HOLD: aggregate review wall exhausted or invalid")
        remaining_wall -= elapsed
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


def _code_signatures(producer, tracked_run="c1_tracked_run_v2.py"):
    files = [producer, *PV.local_imports(producer), Path(__file__),
             Path(COMPLETE.__file__), HERE / tracked_run,
             HERE / "cearoi_provenance_v1.py"]
    return {PV.rel(p): PV.sha256(p) for p in files}


def _base_input_signatures(cmd):
    versions = {pkg: importlib.metadata.version(pkg)
                for pkg in ("numpy", "scipy", "numba", "Pillow")}
    runtime = {"executable": str(Path(sys.executable).resolve()),
               "executable_sha256": PV.sha256(Path(sys.executable)),
               "python": sys.version, "packages": versions}
    return {"command": _digest(cmd),
            "stage_args": PV.sha256(HERE / "s12_medium_stage_args_v1.json"),
            "runtime": _digest(runtime)}



# SOURCE/BED, HILLS, PLATEAUS, ISLANDS and every other source family: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _stage_c_native_signatures(slug, part, cmd, needs):
    """Close every selected saved source tile and original input by hash."""
    if cmd[0] != ("l3_uplift_field_v35.py" if "uplift" in _BOUND else "l3_uplift_field_v34.py") \
            or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: verified native Stage C branch changed")
    if needs or any(flag in cmd for flag in ("--source-support", "--ruled", "--atlas")):
        raise SystemExit("HOLD: native source import takes no fjord or tuning producer inputs")
    selected = _one_flag(cmd, "--verified-native-source", True)
    profile = (HERE / selected).resolve()
    if not profile.is_relative_to(PV.PROJECT) or not profile.is_file():
        raise SystemExit("HOLD: verified native source profile missing or outside project")
    cfg = json.loads(profile.read_text(encoding="utf-8"))
    if (cfg.get("schema") != "verified-native-stage-c-source-contract-v1"
            or cfg.get("sheet") != slug
            or cfg.get("claims", {}).get("approved_source_retained") is not True
            or cfg.get("claims", {}).get("terrain_complete") is not False):
        raise SystemExit("HOLD: verified native source contract mismatch")
    part_dir = (HERE / _one_flag(cmd, "--part", True)).resolve()
    if part_dir.name != part:
        raise SystemExit("HOLD: native source partition differs from configured stage")
    inputs = _base_input_signatures(cmd)
    code = _code_signatures((HERE / cmd[0]).resolve(), "c1_tracked_run_v3.py")
    owner_package = PV.PROJECT / "ChatGPT/world_model"
    code.update({PV.rel(p): PV.sha256(p) for p in sorted(owner_package.glob("*.py"))})
    def add_ref(ref):
        path = (PV.PROJECT / ref["path"]).resolve()
        if not path.is_relative_to(PV.PROJECT) or not path.is_file():
            raise SystemExit("HOLD: verified native input missing or outside project")
        digest = PV.sha256(path)
        if digest != ref["sha256"]:
            raise SystemExit(f"HOLD: verified native input identity changed: {path}")
        inputs[PV.rel(path)] = digest
        return path
    inputs[PV.rel(profile)] = PV.sha256(profile)
    original = add_ref(cfg["legacy_inputs"]["partition"])
    if original.parent != part_dir:
        raise SystemExit("HOLD: command partition is not the Carry's original")
    add_ref(cfg["legacy_inputs"]["reference"])
    add_ref(cfg["adapter"])
    add_ref(cfg["assembler"])
    rollout_path = add_ref(cfg["rollout"])
    rollout = json.loads(rollout_path.read_text(encoding="utf-8"))
    if rollout.get("passed") is not True or rollout.get("full_native_source_tiles_complete") is not True:
        raise SystemExit("HOLD: native source rollout has no passing full coverage")
    if rollout.get("tiles") != cfg["rollout"]["tiles"] or rollout.get("native_cells") != cfg["native_cells"]:
        raise SystemExit("HOLD: native rollout extent differs from source contract")
    tile_count = 0
    for group in rollout["groups"]:
        add_ref(group["verifier_control"])
        producer = add_ref(group["producer_control"])
        control = json.loads(producer.read_text(encoding="utf-8"))
        if control.get("passed") is not True:
            raise SystemExit("HOLD: native source group is not passing")
        for tile in control["tiles"]:
            add_ref(tile["payload"])
            tile_count += 1
    if tile_count != cfg["rollout"]["tiles"]:
        raise SystemExit("HOLD: native source tile inventory incomplete")
    return inputs, code


# UPLIFT, ISLAND, VOLCANIC and other source landforms: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _stage_c_signatures(slug, part, cmd, needs):
    """Exact external files for the audited Stage C command branch."""
    if cmd[0] in ("l3_uplift_field_v34.py", "l3_uplift_field_v35.py"):
        return _stage_c_native_signatures(slug, part, cmd, needs)
    if cmd[0] != "l3_uplift_field_v26.py" or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: Stage C producer or data-root branch differs from audit")
    contract_path = HERE / "s13_stage_c_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: Stage C input contract status changed")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited Stage C selector changed: {name}")
    if _flag_values(cmd, "--source-support"):
        raise SystemExit("HOLD: registered support-pack payload closure is not audited")
    root = (HERE / RF).resolve()
    producer = (HERE / cmd[0]).resolve()
    code = _code_signatures(producer)
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: Stage C selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    def arg_path(flag, required=False):
        raw = _one_flag(cmd, flag, required)
        return (HERE / raw).resolve() if raw is not None else None
    part_dir = arg_path("--part", True)
    if part_dir.name != part:
        raise SystemExit("HOLD: Stage C --part differs from stage configuration")
    add(part_dir / f"{slug}_partition.npz")
    add(part_dir / f"{slug}_elev_feathered.npy")
    add(arg_path("--ruled", True) / "range_types_ruled.json")
    add(arg_path("--atlas", True) / "range_atlas.json")
    ranges = arg_path("--ranges") or root / contract["ranges_default"]
    add(ranges / f"{slug}_ranges.npz")
    for raw in _flag_values(cmd, "--extra"):
        add(HERE / raw)
    for flag in ("--fjord-zone", "--island-contract", "--island-contract-plain-pin"):
        p = arg_path(flag)
        if p is not None:
            add(p)
    fjord = arg_path("--fjord-regions")
    if fjord is not None:
        add(fjord / f"{slug}_fjord_regions.npz")
    h13 = root / contract["h13_overrides"].get(slug, contract["h13_default"])
    for suffix in ("elev_v13.npy", "elev_v13_aux.npz", "elev_v13.json"):
        add(h13 / f"{slug}_{suffix}")
    add(root / contract["opstruct_generation"] / f"{slug}_struct.npz")
    add(root / contract["gazetteer"])
    if slug == contract["polar_slug"]:
        add(root / contract["polar_fit"])
    else:
        add(root / contract["native_transform"].format(slug=slug))
    if arg_path("--regions") is not None:
        add(arg_path("--regions"))
        add(arg_path("--regions-ledger") or root / contract["rough_ledger_default"])
        locator = ast.parse((HERE / "c1_rough_country_locator_v1.py").read_text(encoding="utf-8"))
        matches = [n.value for n in locator.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "PART" for t in n.targets)]
        if len(matches) != 1 or ast.literal_eval(matches[0]).get(slug) != part:
            raise SystemExit("HOLD: rough-province partition differs from Stage C partition")
    selector = []
    chosen = None
    for generation in contract["district_generation_chain"]:
        base = root / generation
        j = base / f"{slug}_districts.json"
        z = base / f"{slug}_districts.npz"
        selector.append((generation, j.is_file(), z.is_file()))
        if j.is_file() != z.is_file():
            raise SystemExit(f"HOLD: incomplete district candidate: {generation}/{slug}")
        if chosen is None and j.is_file():
            chosen = (j, z)
    inputs["district_selection"] = _digest(selector)
    if chosen is None:
        raise SystemExit(f"STOPPED: no district pair for {slug}")
    for p in chosen:
        add(p)
    add(root / contract["district_freeze"])
    add(root / contract["district_contracts"])
    try:
        DL.load_districts(slug, purpose="terrain")
    except DL.DistrictContractError as exc:
        raise SystemExit(f"HOLD: district terrain contract is red: {exc}") from exc
    return inputs, code


# MOUNTAIN, RIDGE, VALLEY and all erosion/glacial landforms: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _stage_d_signatures(slug, part, cmd, needs):
    """Exact external files of the selected fresh full-sheet driver branch."""
    if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py", "l3_mountain_lem_v63.py") or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: Stage D producer or data-root branch differs from audit")
    review_driver = cmd[0] in ("l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py", "l3_mountain_lem_v63.py")
    exception_driver = cmd[0] == "l3_mountain_lem_v59.py"
    budget_driver = cmd[0] in ("l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py", "l3_mountain_lem_v63.py")
    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py", "l3_mountain_lem_v63.py")
    contract_path = HERE / ("s13_stage_d_input_contract_v8.json" if cmd[0] == "l3_mountain_lem_v63.py" else
                            "s13_stage_d_input_contract_v7.json" if cmd[0] == "l3_mountain_lem_v62.py" else
                            "s13_stage_d_input_contract_v6.json" if budget_driver else
                            "s13_stage_d_input_contract_v4.json" if exception_driver else
                            "s13_stage_d_input_contract_v3.json" if review_driver else
                            "s13_stage_d_input_contract_v2.json" if native_driver else
                            "s13_stage_d_input_contract_v1.json")
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != ("REVIEW_CANDIDATE" if review_driver else "AUDIT_ONLY"):
        raise SystemExit("HOLD: Stage D input contract status changed")
    if review_driver and "--lone-cone-local-ceiling" not in cmd:
        raise SystemExit("HOLD: review Stage D lacks approved local-ceiling option")
    if exception_driver and _one_flag(cmd, "--lone-ceiling-review-exception", True) != contract.get("review_exception_limit"):
        raise SystemExit("HOLD: measured review exception differs from contract")
    if budget_driver and (any(flag not in cmd for flag in contract["required_review_flags"])
                          or any(flag in cmd for flag in contract["forbidden_review_flags"])):
        raise SystemExit("HOLD: repaired lone-height flags differ from review contract")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited Stage D selector changed: {name}")
    for flag in (*contract["held_branches"], "--tile-plan"):
        if flag in cmd:
            raise SystemExit(f"HOLD: Stage D branch {flag} is not source-audited")
    if len(needs) != 1 or not _one_flag(cmd, "--field", True):
        raise SystemExit("HOLD: Stage D requires one verified Stage C field")
    field = (HERE / _one_flag(cmd, "--field", True)).resolve()
    if field != (HERE / needs[0]).resolve():
        raise SystemExit("HOLD: Stage D field differs from verified predecessor")
    if _one_flag(cmd, "--work", True) is None:
        raise SystemExit("HOLD: Stage D requires a fresh work path")
    root = (HERE / RF).resolve()
    code = _code_signatures((HERE / cmd[0]).resolve())
    if review_driver:
        owner = PV.PROJECT / "ChatGPT/world_model/owned_process_v3.py"
        code[PV.rel(owner)] = PV.sha256(owner)
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: Stage D selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    table_path = field / f"{slug}_uplift_table.json"
    add(field / f"{slug}_uplift_field.npz")
    add(table_path)
    table = json.loads(table_path.read_text(encoding="utf-8"))
    if cmd[0] == 'l3_mountain_lem_v63.py':
        binding = contract['carving_review']
        cfg = _carve_review_inputs(str(PV.PROJECT / binding['path']), slug)
        if _one_flag(cmd, '--lone-carve', True) != cfg['carve_specs'][0] or (HERE / _one_flag(cmd, '--tile-plan-ref', True)).resolve() != (PV.PROJECT / cfg['baseline_plan']).resolve():
            raise SystemExit('HOLD: carving command differs from qualified binding')
        add(PV.PROJECT / binding['path'])
        for rel in cfg['artifacts']: add(PV.PROJECT / rel)
    if native_driver:
        source_import = table.get("verified_native_import")
        if (not isinstance(source_import, dict)
                or source_import.get("terrain_complete") is not False
                or not set(contract["source_field_requirements"]).issubset(source_import.get("fields", {}))):
            raise SystemExit("HOLD: Stage D native field has incomplete source provenance")
    selected_part = table["inputs"]["partition"]
    if selected_part != part or Path(selected_part).name != selected_part:
        raise SystemExit("HOLD: Stage D table partition differs from configured predecessor")
    add(root / selected_part / f"{slug}_partition.npz")
    add(root / selected_part / f"{slug}_elev_feathered.npy")
    region_kinds = _one_flag(cmd, "--region-kinds", True)
    add(HERE / region_kinds)
    add(root / contract["anchors"])
    if slug == contract["polar_slug"]:
        add(root / contract["polar_fit"])
    else:
        add(root / contract["native_transform"].format(slug=slug))
    return inputs, code


# JOINS, ESCARPMENTS and all transition landforms: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _seam_signatures(slug, part, cmd, needs):
    """Exact files used by the full-sheet seam v7 calibration branch."""
    if cmd[0] != ("l3_seam_grade_v15.py" if "seams" in _BOUND else "l3_seam_grade_v7.py") or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: seam producer or data-root branch differs from audit")
    contract_path = HERE / "s13_seam_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: seam input contract status changed")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited seam selector changed: {name}")
    if len(needs) != (3 if "fit_floor" in _BOUND else 2):
        raise SystemExit("HOLD: seam requires verified Stage D and Stage C predecessors")
    lem = (HERE / _one_flag(cmd, "--lem", True)).resolve()
    field = (HERE / _one_flag(cmd, "--field", True)).resolve()
    if lem != (HERE / needs[0]).resolve() or field != (HERE / needs[1]).resolve():
        raise SystemExit("HOLD: seam input differs from a verified predecessor")
    prt = (HERE / _one_flag(cmd, "--part", True)).resolve()
    if prt.name != part:
        raise SystemExit("HOLD: seam partition differs from configured predecessor")
    root = (HERE / RF).resolve()
    code = _code_signatures((HERE / cmd[0]).resolve())
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: seam selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    report_path = lem / "report.json"
    table_path = field / f"{slug}_uplift_table.json"
    add(report_path); add(table_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    table = json.loads(table_path.read_text(encoding="utf-8"))
    if report.get("partition") != part or table["inputs"]["partition"] != part:
        raise SystemExit("HOLD: seam partition conflicts with Stage D report or Stage C table")
    if report.get("field") != field.name:
        raise SystemExit("HOLD: seam Stage D report names a different field")
    for suffix in ("lem.npy", "lem_domain.npy", "lem_start.npy"):
        add(lem / f"{slug}_{suffix}")
    add(field / f"{slug}_uplift_field.npz")
    add(prt / f"{slug}_partition.npz")
    add(prt / f"{slug}_elev_feathered.npy")
    if "fit_floor" in _BOUND:
        repaired = (HERE / needs[2]).resolve() / f"{slug}_elev_fit_floor.npy"
        if (HERE / _one_flag(cmd, "--input-heights", True)).resolve() != repaired:
            raise SystemExit("HOLD: seam input heights differ from the fit-floor stage output")
        add(repaired)
    selection = []
    for filename in contract["optional_pass_files"]:
        path = lem / filename
        selection.append((filename, path.is_file()))
        if path.is_file():
            add(path)
    inputs["seam_optional_pass_selection"] = _digest(selection)
    for name in contract["etopo_windows"]:
        add(root / contract["etopo_generation"] / f"{name}.npz")
    if slug == contract["polar_slug"]:
        add(root / contract["polar_fit"])
    else:
        add(root / contract["native_transform"].format(slug=slug))
    return inputs, code


# GLACIAL, FJORD, LAKE and associated valley families: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _glacial_signatures(slug, part, cmd, needs):
    """Exact files of glacial v10's no-control, full-sheet branch."""
    if cmd[0] != ("l3_glacial_v12.py" if "glacial" in _BOUND else "l3_glacial_v10.py") or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: glacial producer or data-root branch differs from audit")
    contract_path = HERE / "s13_glacial_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: glacial input contract status changed")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited glacial selector changed: {name}")
    if "--control" in cmd or "--control-set" in cmd:
        raise SystemExit("HOLD: authored glacial control pair is not yet source-bound")
    if len(needs) != 2:
        raise SystemExit("HOLD: glacial requires verified seam and Stage C predecessors")
    lem = (HERE / _one_flag(cmd, "--lem", True)).resolve()
    field = (HERE / _one_flag(cmd, "--field", True)).resolve()
    if lem != (HERE / needs[0]).resolve() or field != (HERE / needs[1]).resolve():
        raise SystemExit("HOLD: glacial input differs from a verified predecessor")
    root = (HERE / RF).resolve()
    code = _code_signatures((HERE / cmd[0]).resolve())
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: glacial selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    report_path = lem / "report.json"
    add(report_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("partition") != part or report.get("field") != field.name:
        raise SystemExit("HOLD: glacial seam report names a different partition or field")
    add(field / f"{slug}_uplift_field.npz")
    add(lem / f"{slug}_lem.npy")
    add(lem / f"{slug}_lem_domain.npy")
    add(root / part / f"{slug}_partition.npz")
    chosen = None; selection = []
    for generation in contract["district_generation_chain"]:
        base = root / generation
        j = base / f"{slug}_districts.json"
        z = base / f"{slug}_districts.npz"
        selection.append((generation, j.is_file(), z.is_file()))
        if j.is_file() != z.is_file():
            raise SystemExit(f"HOLD: incomplete glacial district candidate: {generation}/{slug}")
        if chosen is None and j.is_file():
            chosen = (j, z)
    inputs["glacial_district_selection"] = _digest(selection)
    if chosen is None:
        raise SystemExit(f"STOPPED: no glacial district pair for {slug}")
    for path in chosen:
        add(path)
    add(root / contract["district_freeze"])
    add(root / contract["district_contracts"])
    try:
        DL2.load_districts(slug, purpose="terrain")
    except DL2.DistrictContractError as exc:
        raise SystemExit(f"HOLD: glacial district terrain contract is red: {exc}") from exc
    overlay = root / contract["glacial_overlay_generation"] / f"{slug}_glacial.npz"
    inputs["glacial_overlay_selected"] = _digest(overlay.is_file())
    if overlay.is_file():
        add(overlay)
    add(root / contract["l8_generation_template"].format(slug=slug))
    if slug == contract["polar_slug"]:
        add(root / contract["polar_fit"])
    else:
        add(root / contract["native_transform"].format(slug=slug))
    return inputs, code


# PLAINS, RIVERS, FLOODPLAINS, DELTAS and all downstream families: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _plains_signatures(slug, part, cmd, needs):
    """Exact external files of plains v11, including opt-in approved beds."""
    if cmd[0] != ("l3_plains_stage_v127.py" if "plains_fit" in _BOUND else "l3_plains_stage_v11.py") or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: plains producer or data-root branch differs from audit")
    contract_path = HERE / "s13_plains_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: plains input contract status changed")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited plains selector changed: {name}")
    for flag in contract["held_optional_flags"]:
        if flag in cmd:
            raise SystemExit(f"HOLD: plains optional branch {flag} is not source-audited")
    if len(needs) != 3:
        raise SystemExit("HOLD: plains requires verified glacial, seam and Stage C predecessors")
    glacial = (HERE / _one_flag(cmd, "--glacial", True)).resolve()
    lem = (HERE / _one_flag(cmd, "--lem", True)).resolve()
    field = (HERE / _one_flag(cmd, "--field", True)).resolve()
    if [glacial, lem, field] != [(HERE / n).resolve() for n in needs]:
        raise SystemExit("HOLD: plains input differs from a verified predecessor")
    root = (HERE / RF).resolve()
    code = _code_signatures((HERE / cmd[0]).resolve())
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: plains selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    seam_report = lem / "report.json"
    glacial_report = glacial / "report.json"
    add(seam_report); add(glacial_report)
    srep = json.loads(seam_report.read_text(encoding="utf-8"))
    grep = json.loads(glacial_report.read_text(encoding="utf-8"))
    if srep.get("partition") != part or srep.get("field") != field.name:
        raise SystemExit("HOLD: plains seam report names a different partition or field")
    ginputs = grep.get("inputs", {})
    if (ginputs.get("partition") != part or ginputs.get("field") != field.name
            or ginputs.get("lem") != lem.name):
        raise SystemExit("HOLD: plains glacial report names different predecessors")
    add(field / f"{slug}_uplift_field.npz")
    add(lem / f"{slug}_lem_domain.npy")
    add(glacial / f"{slug}_glacial.npy")
    add(glacial / f"{slug}_glacial_touched.npy")
    add(root / part / f"{slug}_partition.npz")
    add(root / part / f"{slug}_elev_feathered.npy")
    approval_arg = _one_flag(cmd, "--physical-lake-approval")
    if approval_arg is not None:
        approval_path = (HERE / approval_arg).resolve()
        if not approval_path.is_relative_to(PV.PROJECT.resolve()):
            raise SystemExit("HOLD: physical-lake approval lies outside project")
        add(approval_path)
        approval = json.loads(approval_path.read_text(encoding="utf-8"))
        rows = approval.get("accepted_lakes")
        if approval.get("approved") is not True or not isinstance(rows, list) or not rows:
            raise SystemExit("HOLD: physical-lake approval is absent or empty")
        for key in ("review", "plate"):
            if key in approval:
                selected = (PV.PROJECT / approval[key]["path"]).resolve()
                if not selected.is_relative_to(PV.PROJECT.resolve()):
                    raise SystemExit("HOLD: physical-lake review input lies outside project")
                add(selected)
                if inputs[PV.rel(selected)] != approval[key]["sha256"]:
                    raise SystemExit("HOLD: physical-lake review input hash changed")
        for row in rows:
            for key in ("control", "payload"):
                selected = (PV.PROJECT / row[key]["path"]).resolve()
                if not selected.is_relative_to(PV.PROJECT.resolve()):
                    raise SystemExit("HOLD: approved physical-lake input lies outside project")
                add(selected)
                if inputs[PV.rel(selected)] != row[key]["sha256"]:
                    raise SystemExit("HOLD: approved physical-lake input hash changed")
    h13_arg = _one_flag(cmd, "--h13")
    h13 = ((HERE / h13_arg).resolve() if h13_arg else
           root / contract["h13_overrides"].get(slug, contract["h13_default"]))
    add(h13 / f"{slug}_elev_v13_aux.npz")
    add(h13 / f"{slug}_elev_v13.npy")
    h14_arg = _one_flag(cmd, "--h14")
    add((HERE / h14_arg).resolve() if h14_arg else SG2.elev_path(slug))
    selection = []; chosen = None
    for generation in contract["district_generation_chain"]:
        base = root / generation
        j = base / f"{slug}_districts.json"
        z = base / f"{slug}_districts.npz"
        selection.append((generation, j.is_file(), z.is_file()))
        if j.is_file() != z.is_file():
            raise SystemExit(f"HOLD: incomplete plains district candidate: {generation}/{slug}")
        if chosen is None and j.is_file():
            chosen = (j, z)
    inputs["plains_district_selection"] = _digest(selection)
    if chosen is None:
        raise SystemExit(f"STOPPED: no plains district pair for {slug}")
    for path in chosen:
        add(path)
    add(root / contract["district_freeze"])
    add(root / contract["district_contracts"])
    try:
        DL2.load_districts(slug, purpose="terrain")
    except DL2.DistrictContractError as exc:
        raise SystemExit(f"HOLD: plains district terrain contract is red: {exc}") from exc
    add(root / contract["l8_generation_template"].format(slug=slug))
    if slug == contract["polar_slug"]:
        add(root / contract["polar_fit"])
    else:
        add(root / contract["native_transform"].format(slug=slug))
    if slug == contract["rift_scope_slug"]:
        add(SG2.canyon_path())
        add(SG2.elev_path(slug).with_suffix(".json"))
        add(root / contract["rift_h15"])
        add(SG2.elev_path(slug))
    return inputs, code


# INTERIORS, RIVERS, VALLEYS, COASTS, ISLANDS and other downstream families: start AND stop with 6–12 high-fidelity Earth DEM/
# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.
# Universal rule: unlisted/future families are equally covered; no generic fallback.
def _postplains_signatures(name, slug, part, cmd, needs):
    """Exact source-selected files for the audited whole-sheet stage branches."""
    versions = {"interiors": "l3_mountain_interiors_v14.py" if "interiors" in _BOUND else "l3_mountain_interiors_v11.py",
                "integrity": "l3_drainage_integrity_v14.py" if "drainage" in _BOUND else "l3_drainage_integrity_v6.py",
                "routingQA": "c1_terrain_routing_qa_v4.py"}
    if cmd[0] != versions[name] or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit(f"HOLD: {name} producer or data-root branch differs from audit")
    contract_path = HERE / "s13_postplains_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: post-plains source contract status changed")
    for source, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / source) != expected:
            raise SystemExit(f"HOLD: audited post-plains selector changed: {source}")
    for flag in contract["held_branches"]:
        if flag in cmd:
            raise SystemExit(f"HOLD: {name} branch {flag} is not source-audited")
    root = (HERE / RF).resolve()
    code = _code_signatures((HERE / cmd[0]).resolve())
    inputs = _base_input_signatures(cmd)
    inputs[PV.rel(contract_path)] = PV.sha256(contract_path)
    predecessors = {(HERE / raw).resolve() for raw in needs}

    def add(path):
        p = Path(path).resolve()
        if not p.is_file():
            raise SystemExit(f"STOPPED: {name} selected input missing: {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
        return p

    def arg_path(flag, required=False):
        raw = _one_flag(cmd, flag, required)
        return (HERE / raw).resolve() if raw is not None else None

    def predecessor(path):
        if path not in predecessors:
            raise SystemExit(f"HOLD: {name} reads an unverified predecessor: {path}")

    def unique_glob(folder, pattern, expected_name):
        matches = list(folder.glob(pattern))
        if len(matches) != 1 or matches[0].name != expected_name:
            raise SystemExit(f"HOLD: {name} ambiguous source glob {folder / pattern}: {[p.name for p in matches]}")
        return add(matches[0])

    def npz_shape(path, key):
        try:
            with zipfile.ZipFile(path) as archive, archive.open(f"{key}.npy") as stream:
                magic = stream.read(8)
                if magic[:6] != b"\x93NUMPY" or magic[6] not in (1, 2, 3):
                    raise ValueError("unsupported NPY header")
                nbytes = 2 if magic[6] == 1 else 4
                size = struct.unpack("<H" if nbytes == 2 else "<I", stream.read(nbytes))[0]
                header = ast.literal_eval(stream.read(size).decode("latin1"))
                return tuple(header["shape"])
        except (OSError, KeyError, ValueError, SyntaxError, zipfile.BadZipFile) as exc:
            raise SystemExit(f"HOLD: unreadable {key} mask header in {path}: {exc}") from exc

    def geometry():
        if slug == contract["polar_slug"]:
            add(root / contract["polar_fit"])
        else:
            add(root / contract["native_transform"].format(slug=slug))

    height = arg_path("--heights", True)
    add(height)
    predecessor(height.parent)
    field = arg_path("--field", True)
    predecessor(field)
    add(field / f"{slug}_uplift_field.npz")
    geometry()

    if name == "interiors":
        partition = arg_path("--partition", True)
        if partition.name != part:
            raise SystemExit("HOLD: interiors partition differs from stage configuration")
        part_file = unique_glob(partition, "*_partition.npz", f"{slug}_partition.npz")
        full_shape = npz_shape(part_file, "cls")
        fjord = arg_path("--fjord-mask")
        if fjord is not None:
            add(fjord)
            with zipfile.ZipFile(fjord) as archive:
                if f"{slug}.npy" not in archive.namelist():
                    raise SystemExit(f"HOLD: fjord mask has no {slug} key")
            if npz_shape(fjord, slug) != full_shape:
                raise SystemExit(f"HOLD: fjord mask shape differs from partition for {slug}")
        for raw in _flag_values(cmd, "--exempt-mask"):
            p = add(HERE / raw)
            if p.suffix == ".npz":
                with zipfile.ZipFile(p) as archive:
                    keys = archive.namelist()
                    if "raw.npy" not in keys and f"{slug}.npy" not in keys:
                        raise SystemExit(f"HOLD: exempt mask has no raw or {slug} key")
        rift = arg_path("--riftlands-l8")
        if rift is not None:
            unique_glob(rift, "*_l8.npz", f"{slug}_l8.npz")
            if slug == contract["rift_scope_slug"]:
                add(SG2.elev_path(slug).with_suffix(".json"))
        basin = arg_path("--basin-report")
        l8 = arg_path("--l8")
        if "--basin-outlets" in cmd:
            if basin is None or l8 is None:
                raise SystemExit("HOLD: outlet pass lacks basin report or L8")
            predecessor(basin)
            add(basin / "integrity.json")
            unique_glob(basin, "*_integrity_basins.npy", f"{slug}_integrity_basins.npy")
            unique_glob(l8, "*_l8.npz", f"{slug}_l8.npz")
        elif basin is not None or l8 is not None:
            raise SystemExit("HOLD: unreviewed interiors basin/L8 branch")
    else:
        partition_arg = _one_flag(cmd, "--partition", True)
        if partition_arg != part:
            raise SystemExit(f"HOLD: {name} partition differs from stage configuration")
        add(root / part / f"{slug}_partition.npz")
        add(root / contract["l8_generation_template"].format(slug=slug))
        if name == "integrity":
            h13 = root / contract["h13_overrides"].get(slug, contract["h13_default"])
            add(h13 / f"{slug}_elev_v13_aux.npz")
            if slug == contract["rift_scope_slug"]:
                add(SG2.elev_path(slug).with_suffix(".json"))
        else:
            lem = arg_path("--lem", True)
            predecessor(lem)
            add(lem / "report.json")
            add(lem / f"{slug}_lem_domain.npy")
            for flag, suffix in (("--sinks", "integrity_sinks.npy"),
                                 ("--basins", "integrity_basins.npy")):
                p = arg_path(flag, True)
                if p.name != f"{slug}_{suffix}" or p.parent != height.parent:
                    raise SystemExit(f"HOLD: QA {flag} differs from verified integrity output")
                add(p)
    return inputs, code


def _fit_floor_signatures(slug, cmd):
    """The approved v64 floor repair on the carve surface (the r5 contract pattern)."""
    if cmd[0] != "l3_mountain_lem_v64.py" or "--repair-fit-floor" not in cmd or "fit_floor" not in _BOUND:
        raise SystemExit("HOLD: fit-floor branch requires the v64 manifest binding")
    inputs = _base_input_signatures(cmd)
    field = (HERE / _one_flag(cmd, "--field", True)).resolve()
    lem = (HERE / _one_flag(cmd, "--lem", True)).resolve()
    for p in [(HERE / _one_flag(cmd, "--input-heights", True)).resolve(),
              field / f"{slug}_uplift_field.npz", lem / "report.json",
              lem / f"{slug}_lem_start.npy", lem / f"{slug}_lem_raw.npy", lem / f"{slug}_lem_domain.npy"]:
        if not p.is_file():
            raise SystemExit(f"STOPPED: fit-floor input missing {p}")
        inputs[PV.rel(p)] = PV.sha256(p)
    return inputs, _code_signatures(HERE / cmd[0])


def _poststage_signatures(name, cmd):
    """Identity closure of the two manifest post-stages; no scientific claim."""
    if name not in _BOUND:
        raise SystemExit(f"HOLD: {name} runs only under its manifest binding")
    producer = _producer_path(cmd[0])
    if not producer.is_file():
        raise SystemExit(f"HOLD: {name} producer missing: {cmd[0]}")
    inputs = _base_input_signatures(cmd)
    profile_flag = "--comparison-task" if name == "comparison" else "--lock"
    profile = (HERE / _one_flag(cmd, profile_flag, True)).resolve()
    if not profile.is_file() or not profile.is_relative_to(PV.PROJECT):
        raise SystemExit(f"HOLD: {name} profile missing or outside the project")
    inputs[PV.rel(profile)] = PV.sha256(profile)
    return inputs, _code_signatures(producer)


def _signatures(name, slug, part, cmd, needs):
    """Bind exact first-stage inputs; refuse any stage without a checked closure."""
    if name == "stageC":
        return _stage_c_signatures(slug, part, cmd, needs)
    if name == "stageD":
        return _stage_d_signatures(slug, part, cmd, needs)
    if name == "seam":
        return _seam_signatures(slug, part, cmd, needs)
    if name == "stageE":
        return _glacial_signatures(slug, part, cmd, needs)
    if name == "stageF":
        return _plains_signatures(slug, part, cmd, needs)
    if name in ("interiors_a", "interiors_b", "interiors_b2"):
        return _postplains_signatures("interiors", slug, part, cmd, needs)
    if name in ("integrity_a", "integrity_b", "drainage_integrity"):
        return _postplains_signatures("integrity", slug, part, cmd, needs)
    if name == "routingQA":
        return _postplains_signatures("routingQA", slug, part, cmd, needs)
    if name == "fit_floor":
        return _fit_floor_signatures(slug, cmd)
    if name in ("comparison", "gis_export"):
        return _poststage_signatures(name, cmd)
    if name != "fjord_regions":
        raise SystemExit(f"HOLD: {name} has no source-checked implicit-input contract")
    if "--districts" not in cmd or "--zone" in cmd or "--extend" in cmd:
        raise SystemExit("HOLD: fjord source branch differs from audited districts branch")
    if os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: CEAROI_PROJECT changes the producer's internal data root")
    producer = (HERE / cmd[0]).resolve()
    tree = ast.parse(producer.read_text(encoding="utf-8"))
    part_nodes = [node.value for node in tree.body if isinstance(node, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "PARTS" for t in node.targets)]
    if len(part_nodes) != 1:
        raise SystemExit("HOLD: fjord producer partition selector is not uniquely auditable")
    selected_part = ast.literal_eval(part_nodes[0]).get(slug, f"partition_20260924_v17d_{slug}")
    if selected_part != part:
        raise SystemExit(f"HOLD: stage config partition {part} differs from producer choice {selected_part}")
    code = _code_signatures(producer)
    inputs = _base_input_signatures(cmd)
    paths = list(needs)
    paths.extend((f"{RF}/{part}/{slug}_partition.npz",
                  f"{RF}/c1/refit_drymatched_20260918/{slug}/candidate_transform.json"))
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
            if tok == "--partition" and "/" not in val and "\\" not in val:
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
            or len(recorded_cmd) != len(cmd) or Path(recorded_cmd[0]).name != Path(cmd[0]).name
            or recorded_cmd[1:] != cmd[1:] or producer_hash != PV.sha256(_producer_path(cmd[0]))):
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
    seeds = rec.get("seeds", {})
    if not isinstance(seeds, dict):
        raise SystemExit(f"STOPPED: provenance seeds are malformed in {p}")
    return outputs, seeds


def main():
    _require_qualified_earth_workflow()
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("tag"); ap.add_argument("work")
    ap.add_argument("--stop-after", choices=["C", "D", "integrity"], default=None)
    ap.add_argument("--earth-reference-contract", help="Required pre/post Earth evidence for ALL affected terrain families")
    ap.add_argument("--dry", action="store_true", help="print the commands, run nothing")
    ap.add_argument("--physical-lake-approval", default=None, help="approved sparse physical beds for Stage F")
    ap.add_argument("--verified-native-source", default=None, help="approved verified native Stage C source profile")
    ap.add_argument("--allow-native-source-run", action="store_true", help="opt-in Stage C only; other stages remain held")
    ap.add_argument("--allow-native-review-stage-d", action="store_true", help="opt-in verified-source Stage D review candidate only")
    ap.add_argument("--native-source-evidence", default=None, help="independent pending C34 source receipt")
    ap.add_argument("--native-review-workers", type=int, default=4)
    ap.add_argument("--upstream-tag", default=None, help="reuse the fjord regions and Stage C field of this tag (so Stage D reuses its grown tiles)")
    ap.add_argument("--native-job-memory-bytes", type=int)
    ap.add_argument("--native-job-output-bytes", type=int)
    ap.add_argument("--native-job-min-free-bytes", type=int)
    ap.add_argument("--native-job-wall-seconds", type=float)
    ap.add_argument("--native-job-cpu-count", type=int)
    ap.add_argument("--native-job-report", default=None)
    ap.add_argument("--native-review-recovery-evidence", default=None)
    ap.add_argument("--bed-completion-review", action="store_true", help="select the independently bound bed derivative and counter-ramp; review only")
    ap.add_argument("--lone-carve-review", default=None, help="pinned carving review and copied checkpoint binding")
    ap.add_argument("--production-bindings", default=None, help="v60: the pinned production manifest (v2+) that --bind selects from; reading it changes nothing by itself")
    ap.add_argument("--bind", action="append", default=[], choices=PRODUCTION_BINDING_STAGES, metavar="STAGE", help="v60: opt in one manifest stage binding; repeatable; no flag = v59 selections")
    ap.add_argument("--comparison-task", default=None, help="v60: saved pre/post comparison profile for the bound comparison post-stage")
    ap.add_argument("--gis-export-lock", default=None, help="v60: the GIS pilot's lock profile for the bound gis_export post-stage")
    a = ap.parse_args()
    global _BOUND
    bound = frozenset(a.bind)
    if bound and not a.production_bindings:
        raise SystemExit("HOLD: --bind requires --production-bindings (the pinned manifest)")
    if a.production_bindings:
        _verified_binding_manifest(a.production_bindings, bound)
    _BOUND = bound
    if a.lone_carve_review and not a.bed_completion_review:
        raise SystemExit("HOLD: carving review requires verified bed-review branch")
    if a.bed_completion_review and not a.allow_native_review_stage_d:
        raise SystemExit("HOLD: bed derivative requires the held native review branch")
    s, G = a.slug, a.tag
    if s not in ARGS:
        raise SystemExit(f"unknown slug {s} (the medium update covers {sorted(ARGS)})")
    A = ARGS[s]; part = A["partition"]; fj = s in FJORD_SHEETS
    uplift_native_script = "l3_uplift_field_v35.py" if "uplift" in bound else "l3_uplift_field_v34.py"
    seam_script = "l3_seam_grade_v15.py" if "seams" in bound else "l3_seam_grade_v7.py"
    glacial_script = "l3_glacial_v12.py" if "glacial" in bound else "l3_glacial_v10.py"
    plains_script = "l3_plains_stage_v127.py" if "plains_fit" in bound else "l3_plains_stage_v11.py"
    interiors_script = "l3_mountain_interiors_v14.py" if "interiors" in bound else "l3_mountain_interiors_v11.py"
    integrity_script = "l3_drainage_integrity_v14.py" if "drainage" in bound else "l3_drainage_integrity_v6.py"
    if a.allow_native_source_run and (not a.verified_native_source or a.stop_after != "C" or a.upstream_tag):
        raise SystemExit("HOLD: source release requires verified native source and stop-after C")
    if a.allow_native_review_stage_d and (not a.verified_native_source or a.stop_after != "D"
            or a.allow_native_source_run or a.upstream_tag or not 1 <= a.native_review_workers <= 4):
        raise SystemExit("HOLD: review Stage D requires verified source, stop-after D and 1..4 workers")
    if a.verified_native_source and a.stop_after != ("D" if a.allow_native_review_stage_d else "C"):
        raise SystemExit("HOLD: verified native branch has the wrong stop stage")
    if a.stop_after == "C" and not a.verified_native_source:
        raise SystemExit("HOLD: Stage C stop requires verified native source")
    gen = lambda name: f"{RF}/{name}_{G}_{s}"
    FR, FLD, LEM, SG, GLA, V17 = (gen("fjord_regions"), gen("uplift_field"), gen("mountain_lem"), gen("seam_grade"),
                                  gen("glacial"), gen("heights_v17"))
    if a.allow_native_review_stage_d:
        if not a.native_source_evidence:
            raise SystemExit("HOLD: review source receipt required")
        receipt_path = (HERE / a.native_source_evidence).resolve()
        if not receipt_path.is_file() or not receipt_path.is_relative_to(PV.PROJECT):
            raise SystemExit("HOLD: review source receipt path invalid")
        selected = json.loads(receipt_path.read_text(encoding="utf-8"))
        source_root = (HERE / RF).resolve() if a.bed_completion_review else PV.PROJECT
        FLD = str((source_root / selected.get("generation", "")).resolve())
    if a.upstream_tag and not a.dry:
        raise SystemExit("--upstream-tag is held until the external generation has a validated complete dependency contract")
    if a.upstream_tag:                                  # v2: reuse an earlier tag's fjord regions + field (Stage D then reuses its tiles)
        FR, FLD = f"{RF}/fjord_regions_{a.upstream_tag}_{s}", f"{RF}/uplift_field_{a.upstream_tag}_{s}"
    SPK, CC = gen("spike_grade"), gen("sea_cliff_collapse")
    IA, INA, IB, INB, IB2, INT = (gen("interiors_a"), gen("integrity_a"), gen("interiors_b"), gen("integrity_b"),
                                  gen("interiors_b2"), gen("drainage_integrity"))
    QA, PL, SITES, PLR, FRV, HCC, SCC = (gen("routing_qa"), gen("plates_v17"), gen("review_sites"), gen("plates_review"),
                                         gen("plates_fjord_review"), gen("hill_cap_check_v4"), gen("sea_cliff_check_v2"))
    L8 = f"{RF}/l8_routing_20260924_v16_p2d_{s}"
    log = []
    verified_stages = {}

    def step(name, out, why, cmd, needs=()):
        out_dir = (HERE / out).resolve()
        print(f"== PLAN {name}: " + " ".join(str(c) for c in cmd)[:1200], flush=True)
        if a.dry:
            return True
        if not RUN_ENABLED and not ((a.allow_native_source_run and name == "stageC"
                                     and a.verified_native_source and a.stop_after == "C")
                                    or (a.allow_native_review_stage_d and name == "stageD"
                                        and a.verified_native_source and a.stop_after == "D")):
            raise SystemExit(f"HOLD before {name}: dependency and completion audit is open; no launch or reuse")
        for n in needs:
            dep = (HERE / n).resolve()
            identity = verified_stages.get(dep)
            if identity is None:
                raise SystemExit(f"STOPPED before {name}: dependency {n} has no verified current identity")
            if not (a.allow_native_review_stage_d and name == "stageD" and dep == (HERE / FLD).resolve()):
                ok, reasons = COMPLETE.stage_reusable(dep, *identity)
                if not ok:
                    raise SystemExit(f"STOPPED before {name}: dependency {n} is not accepted: {reasons}")
        inputs, code = _signatures(name, s, part, cmd, needs)
        earth_before = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "before", cmd, input_hashes=inputs, project=PV.PROJECT)
        native_source = name == "stageC" and cmd[0] == uplift_native_script
        native_review = name == "stageD" and a.allow_native_review_stage_d
        tracked_name = "c1_tracked_run_v3.py" if native_source else "c1_tracked_run_v2.py"
        retained_arg = (["--retained-scratch", str(out_dir.parent /
                         f"_work_{out_dir.name}_verified_native")] if native_source else [])
        full = ([sys.executable, tracked_name, "--retries", "0", *retained_arg,
                 "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"]
                + [str(_producer_path(cmd[0])) if "/" in cmd[0] else cmd[0]]
                + [str(c) for c in cmd[1:]])
        owner_report = None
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
        if native_source and not (out_dir / "COMPLETE.json").exists():
            if not a.native_job_report:
                raise SystemExit("HOLD: native source needs an owner report base")
            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"
            source_profile = (HERE / _one_flag(cmd, "--verified-native-source", True)).resolve()
            owner_report = _native_owner_report_attempt(
                a.native_job_report, out_dir, work_native, full,
                (a.native_job_memory_bytes, a.native_job_output_bytes,
                 a.native_job_min_free_bytes, a.native_job_wall_seconds,
                 a.native_job_cpu_count), PV.sha256(source_profile), cmd[0])
        if native_source:
            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"
            final_table = out_dir / f"{s}_uplift_table.json"
            if not (out_dir / "COMPLETE.json").exists() and (work_native.exists() or out_dir.exists()):
                import l3_source_support_v9 as NATIVE_RECOVERY
                source_profile = (HERE / _one_flag(cmd, "--verified-native-source", True)).resolve()
                retained = NATIVE_RECOVERY.prepare_verified_native_retry(
                    PV.PROJECT, work_native, out_dir,
                    f"{s}_uplift_field.npz", final_table.name,
                    PV.sha256(source_profile), cmd[0])
                if retained is not None:
                    print(f"== RETAINED interrupted Stage C attempt: {retained}", flush=True)
        if native_review:
            inputs["source_evidence"] = source_receipt_hash
            full = [sys.executable, tracked_name, "--retries", "0",
                    "--authority", ("R151; bed-derivative review" if a.bed_completion_review else AUTH), "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]
            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,
                      a.native_job_min_free_bytes, a.native_job_wall_seconds,
                      a.native_job_cpu_count)
            if any(v is None or v <= 0 for v in limits) or not a.native_job_report:
                raise SystemExit("HOLD: review Stage D needs positive owned limits and report")
            snapshot = dict(schema="stage-d-review-launch-contract-v1", inputs=inputs,
                            code=code, command=full, limits=list(limits),
                            source_receipt_sha256=source_receipt_hash)
            seeded_review = False
            if a.lone_carve_review:
                _carve_review_inputs(a.lone_carve_review, s, (HERE / _one_flag(cmd, '--work', True)).resolve())
                seeded_review = True
            owner_report, resume_review, review_wall = _review_owner_attempt(
                a.native_job_report, out_dir, (HERE / _one_flag(cmd, "--work", True)).resolve(),
                full, limits, snapshot, a.native_review_recovery_evidence, seeded_work=seeded_review)
        if out_dir.exists():
            existing_outputs, _ = _outputs_from_provenance(out_dir, cmd)
            earth_after = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "after", cmd,
                {str(out_dir/k):v for k,v in existing_outputs.items()})
            COMPLETE.earth_reference_reuse(out_dir, earth_before, earth_after)
            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)
            if not ok:
                raise SystemExit(f"STOPPED before {name}: existing output is not reusable: {reasons}; use a fresh tag after diagnosis")
            verified_stages[out_dir] = (inputs, code)
            print(f"== SKIP {name} (validated COMPLETE and scientific acceptance)", flush=True)
            return True
        if name == "stageD" and "--work" in cmd and not native_review:
            work_dir = (HERE / cmd[cmd.index("--work") + 1]).resolve()
            if work_dir.exists() and any(work_dir.iterdir()):
                raise SystemExit(f"STOPPED before {name}: work directory is not fresh: {work_dir}")
        print(f"== START {name} {time.strftime('%H:%M:%S')}", flush=True)
        if native_review:
            work_review = (HERE / _one_flag(cmd, "--work", True)).resolve()
            owner_cmd = [sys.executable, "-m", "world_model.owned_process_v3",
                "--project", str(PV.PROJECT), "--cwd", str(HERE),
                "--work", str(work_review), "--out", str(out_dir),
                "--report", str(owner_report),
                *(["--resume-work"] if resume_review else []),
                "--memory-bytes", str(a.native_job_memory_bytes),
                "--output-bytes", str(a.native_job_output_bytes),
                "--min-free-bytes", str(a.native_job_min_free_bytes),
                "--wall-seconds", str(review_wall),
                "--cpu-count", str(a.native_job_cpu_count), "--", *full]
            r = subprocess.run(owner_cmd, cwd=str(PV.PROJECT / "ChatGPT"))
        elif native_source:
            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,
                      a.native_job_min_free_bytes, a.native_job_wall_seconds,
                      a.native_job_cpu_count)
            if any(v is None or v <= 0 for v in limits) or owner_report is None:
                raise SystemExit("HOLD: native source needs checked owner report and limits")
            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"
            owner_cmd = [sys.executable, "-m", "world_model.owned_process_v2",
                "--project", str(PV.PROJECT), "--cwd", str(HERE),
                "--work", str(work_native), "--out", str(out_dir),
                "--report", str(owner_report),
                "--memory-bytes", str(a.native_job_memory_bytes),
                "--output-bytes", str(a.native_job_output_bytes),
                "--min-free-bytes", str(a.native_job_min_free_bytes),
                "--wall-seconds", str(a.native_job_wall_seconds),
                "--cpu-count", str(a.native_job_cpu_count), "--", *full]
            r = subprocess.run(owner_cmd, cwd=str(PV.PROJECT / "ChatGPT"))
        else:
            r = subprocess.run(full, cwd=str(HERE))
        print(f"== END {name} exit {r.returncode} {time.strftime('%H:%M:%S')}", flush=True)
        if r.returncode != 0 or not out_dir.is_dir():
            raise SystemExit(f"STOPPED at {name}: one attempt failed or output missing; retain failed artifacts")
        outputs, seeds = _outputs_from_provenance(out_dir, cmd)
        inputs_after, code_after = _signatures(name, s, part, cmd, needs)
        if native_review:
            inputs_after["source_evidence"] = _verified_review_source(
                a.native_source_evidence, (HERE / FLD).resolve(), s, a.bed_completion_review)
        if inputs_after != inputs or code_after != code:
            raise SystemExit(f"STOPPED at {name}: inputs or code changed during producer execution")
        if COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "before", cmd) != earth_before:
            raise SystemExit("EARTH REFERENCE HOLD: pre-comparison evidence changed during shaping")
        earth_after = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "after", cmd,
            {str(out_dir/k):v for k,v in outputs.items()})
        COMPLETE.write_complete(out_dir, generation_id=out_dir.name, status="COMPLETE",
            input_hashes=inputs, code_hashes=code, parameters={"command": cmd, "earth_before": earth_before, "earth_after": earth_after}, seeds=seeds,
            output_hashes=outputs, shapes={}, completed_stages=[name],
            dependency_bundle={"scope": "source-checked exact branch inputs, runtime and local code closure",
                               "closed_stage": name},
            acceptance_state="REVIEW_PENDING", gates={"tracked_zero_exit": True,
            "provenance_outputs_exact": True})
        ok, reasons = COMPLETE.validate_complete(out_dir, inputs, code)
        if not ok:
            raise SystemExit(f"STOPPED at {name}: structural completion readback failed: {reasons}")
        raise SystemExit(f"HOLD after {name}: independent scientific gate and acceptance record pending")
        return True

    # 0 fjord regions (the author's districts)
    if fj and not a.verified_native_source:
        ext = ["--axis", "spine"] if s == "kal_torith" else ["--axis", "snap"]
        if s == "kethara":
            ext += ["--centre", "terrain"]
        step("fjord_regions", FR, "fjord regions v5 from the author's districts (R122-1, R125)",
             ["c1_fjord_regions_v5.py", "--slug", s, "--districts", DISTRICTS, "--taper-km", "150"] + ext + ["--out", FR])
    # 1 Stage C v23
    c_args = A["stageC"]["args"] + (["--fjord-regions", FR] if fj else []) + ["--stamp-base-rise"] + \
        ["--family-warp", "25,120", "--family-blend-km", "12", "--support-taper", "8"]
    if a.verified_native_source:
        if a.upstream_tag:
            raise SystemExit("HOLD: verified native source and upstream-tag cannot be combined")
        source_profile = (HERE / a.verified_native_source).resolve()
        part_arg = _one_flag(A["stageC"]["args"], "--part", True)
        if a.allow_native_review_stage_d:
            source_receipt_hash = _verified_review_source(a.native_source_evidence,
                (HERE / FLD).resolve(), s, a.bed_completion_review)
            verified_stages[(HERE / FLD).resolve()] = ({"source_evidence": source_receipt_hash}, {})
        else:
            step("stageC", FLD, "Stage C v34: exact verified native source import with verified retained-source restart; no recomputation or terrain acceptance",
                 [uplift_native_script, "--slug", s, "--part", part_arg,
                  "--verified-native-source", str(source_profile), "--out", FLD])
    else:
        step("stageC", FLD, "Stage C v26: S13 stamp-base-rise plus recorded arguments; source support remains opt-in and held",
             ["l3_uplift_field_v26.py", "--slug", s] + c_args + ["--out", FLD], needs=([FR] if fj else []))
    if a.stop_after == "C":
        print("== STOP after Stage C source import (as asked)"); return
    # 2 Stage D v39
    d_args = list(A["driver"]["args"])
    if fj and s != "lp" and "--fjord-detail" not in d_args:
        d_args += ["--fjord-detail", "--fjord-detail-set", G5_SET]
    d_args += ["--fit-texture-preserve", "--ftp-guard"]   # v3: NO erodibility bands (F124); v40/v41's guard (F123)
    driver_name = ("l3_mountain_lem_v63.py" if a.lone_carve_review or "mountain_carve" in bound else
                   "l3_mountain_lem_v62.py" if a.bed_completion_review else
                   "l3_mountain_lem_v61.py" if a.allow_native_review_stage_d else
                   "l3_mountain_lem_v45.py" if a.verified_native_source else
                   "l3_mountain_lem_v44.py")
    if a.allow_native_review_stage_d:
        wi = d_args.index("--workers")
        d_args[wi + 1] = str(a.native_review_workers)
        d_args += ["--lone-cone-local-ceiling", "--lone-roughness-budget"]
    if a.bed_completion_review:
        d_args += ["--pass-counter-ramp"]
    if a.lone_carve_review:
        carve_cfg = _carve_review_inputs(a.lone_carve_review, s)
        d_args += ['--lone-carve', *carve_cfg['carve_specs'], '--tile-plan-ref', str(PV.PROJECT / carve_cfg['baseline_plan'])]
    step("stageD", LEM, "Stage D: recorded arguments with exact native class when selected; scientific gates remain held",
         [driver_name, "--slug", s, "--field", FLD, "--out", LEM, "--work",
          str((HERE / LEM).resolve().parent / ("_work_" + Path(LEM).name))
          if a.allow_native_review_stage_d else f"{a.work}/{s}"] + d_args +
         ["--tag", f"medium_{s}_{a.upstream_tag or G}"], needs=[FLD])
    if a.stop_after == "D":
        print("== STOP after Stage D (as asked)"); return
    # 3-7
    FF = gen("fit_floor")
    if "fit_floor" in bound:
        step("fit_floor", FF, "approved fit-floor repair of the carve (v64 --repair-fit-floor; the r5 contract is the qualification record)",
             ["l3_mountain_lem_v64.py", "--repair-fit-floor", "--slug", s, "--field", FLD, "--lem", LEM,
              "--input-heights", f"{LEM}/{s}_lem.npy", "--fit-texture-preserve", "env=10;types=1,2",
              "--ftp-guard", "--out", FF], needs=[LEM, FLD])
    step("seam", SG, "seam grade v6 + the plateau-core guard and range apron (R121-3, ADQ-137 a)",
         [seam_script, "--slug", s, "--lem", LEM, "--field", FLD] + A["seam"]["args"] +
         ["--plateau-core-guard", "0.40", "--range-apron", "0.30"] +
         (["--input-heights", f"{FF}/{s}_elev_fit_floor.npy"] if "fit_floor" in bound else []) +
         ["--out", SG], needs=([LEM, FLD, FF] if "fit_floor" in bound else [LEM, FLD]))
    step("stageE", GLA, "Stage E v10: S13 receiving-water controls require separate author-approved inputs",
         [glacial_script, "--slug", s, "--field", FLD, "--lem", SG] + A["glacial"]["args"] + ["--out", GLA], needs=[SG, FLD])
    physical_args = (["--physical-lake-approval", str((PV.PROJECT / a.physical_lake_approval).resolve())]
                     if a.physical_lake_approval else [])
    step("stageF", V17, "Stage F plains v11: optional approved physical beds; upstream water must match",
         [plains_script, "--slug", s, "--field", FLD, "--lem", SG, "--glacial", GLA] + A["plains"]["args"] +
         physical_args + ["--out", V17], needs=[GLA, SG, FLD])
    # v3: the spike grade and the sea-cliff collapse run after interiors pass B2, before the final integrity pass
    # 8 interiors v11, three passes with the integrity pass after each
    i_sheet = ["--partition", f"{RF}/{part}", "--field", FLD, "--mf-thresh", MF.get(s, "0.45")]
    if fj:
        i_sheet += ["--fjord-mask", DISTRICTS]
    if s == "lp":
        i_sheet += ["--riftlands-l8", L8]
    if s == "alturasia":
        i_sheet += ["--exempt-mask", ALTB_MASK]
    keep = "0" if s == "alturasia" else "1"
    integ = lambda h, out, why: step(Path(out).name.split("_" + G)[0], out, why,
                                     [integrity_script, "--slug", s, "--heights", h, "--partition", part,
                                      "--field", FLD, "--out", out], needs=[Path(h).parent.as_posix(), FLD])
    step("interiors_a", IA, "interiors v11 pass A: raised interiors, pass plains, lakes by R12 (R121-2, R123, R124, R117-7)",
         [interiors_script, "--slug", s, "--heights", f"{V17}/{s}_elev_v17.npy"] + i_sheet +
         INTERIORS_COMMON + ["--interior-floor", "--pass-plains", "--out", IA], needs=[V17, FLD])
    integ(f"{IA}/{s}_elev_interiors.npy", INA, "drainage integrity v5 after interiors pass A")
    for P_, BR, OUTP, INTO, why in ((IB, INA, IB, INB, "interiors v11 pass B: outlet valleys (R117-9)"),
                                    (IB2, INB, IB2, INT, "interiors v11 pass B2: the outlet re-pass")):
        src = f"{IA}/{s}_elev_interiors.npy" if P_ == IB else f"{IB}/{s}_elev_interiors.npy"
        step(Path(P_).name.split("_" + G)[0], P_, why,
             [interiors_script, "--slug", s, "--heights", src] + i_sheet + INTERIORS_COMMON +
             ["--basin-outlets", "--basin-report", BR, "--l8", L8, "--keep-endorheic", keep, "--out", P_],
             needs=[BR, Path(src).parent.as_posix(), FLD])
        if INTO == INT:
            # v3: spike grade + the 1,100 m collapse on the B2 surface, then the final integrity pass
            step("spike", SPK, "isolated spikes graded (R110-1), after interiors",
                 ["l3_spike_grade_v1.py", "--slug", s, "--heights", f"{P_}/{s}_elev_interiors.npy", "--partition", part,
                  "--out", SPK, "--min-excess-m", "1100", "--max-cells", "3"], needs=[P_])
            step("collapse", CC, "the 1,100 m sea-cliff limit (R107-7, R108-1), after interiors",
                 ["l3_sea_cliff_collapse_v1.py", "--slug", s, "--heights", f"{SPK}/{s}_elev_despiked.npy", "--partition", part,
                  "--field", FLD, "--out", CC, "--limit-m", "1100", "--talus-deg", "35"], needs=[SPK])
            integ(f"{CC}/{s}_elev_collapsed.npy", INTO, "drainage integrity v5 after the collapse = THE CANDIDATE")
        else:
            integ(f"{P_}/{s}_elev_interiors.npy", INTO, "drainage integrity v5 after " + Path(P_).name.split("_" + G)[0])
    if a.stop_after == "integrity":
        print("== STOP after the final integrity pass (as asked)"); return
    # 9 QA, plates, checks
    H = f"{INT}/{s}_elev_integrity.npy"
    step("routingQA", QA, "routing QA v4",
         ["c1_terrain_routing_qa_v4.py", "--slug", s, "--heights", H, "--partition", part, "--lem", SG, "--field", FLD,
          "--sinks", f"{INT}/{s}_integrity_sinks.npy", "--basins", f"{INT}/{s}_integrity_basins.npy", "--out", QA],
         needs=[INT, SG, FLD])
    step("plates", PL, "sheet plates of the medium update's final surface",
         ["plates_sheet_build_v4.py", "--slug", s, "--v17", V17, "--lem", SG, "--glacial", GLA, "--field", FLD, "--heights", H,
          "--pub-dir", f"S12_medium_{G}", "--out", PL], needs=[INT])
    step("review_sites", SITES, "review sites chosen from the medium build",
         ["c1_review_sites_v1.py", "--slug", s, "--field", FLD, "--v17", V17, "--integrity", INT, "--partition", part,
          "--out", SITES], needs=[INT])
    if a.dry or Path(HERE / SITES).exists():
        crops = []
        for line in ((HERE / SITES / "crops.txt").read_text(encoding="utf-8").splitlines() if not a.dry else []):
            if line.strip():
                crops += ["--crop", line.strip()]
        step("plates_review", PLR, "review crops of the medium build beside their references",
             ["plates_review_v2.py", "--slug", s, "--heights", H, "--partition", part, "--out", PLR,
              "--title", f"{s} MEDIUM UPDATE {G} (final surface): review sites chosen from the build"] + crops)
    if fj:
        step("plates_fjord_review", FRV, "R94 fjord review of the medium build",
             ["plates_fjord_review_v1.py", "--slug", s, "--origin", "0", "0", "--field", FLD, "--regions", FR,
              "--start", f"{SG}/{s}_lem_start.npy", "--lem", f"{SG}/{s}_lem.npy", "--glacial", f"{GLA}/{s}_glacial.npy",
              "--final", H, "--partition", part, "--out", FRV,
              "--title", f"{s} MEDIUM UPDATE {G}: the district fjord upland, seam v6, Stage E, F v9, interiors v11"], needs=[INT])
    step("hill_cap_check", HCC, "the D27/D28 measure (v4)",
         ["_s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py", "--slug", s, "--field", FLD, "--partition", part,
          "--lem", SG, "--integrity", INT, "--out", HCC], needs=[INT])
    step("sea_cliff_check", SCC, "the 1,100 m sea-cliff gate on the final surface",
         ["c1_sea_cliff_check_v2.py", "--slug", s, "--heights", H, "--partition", part, "--out", SCC], needs=[INT])
    if "comparison" in bound:
        if not a.comparison_task:
            raise SystemExit("HOLD: the comparison stage needs --comparison-task (saved pre/post profile)")
        CMP = gen("dem_anchor_comparison")
        step("comparison", CMP, "post-stage DEM anchor comparison (dem anchors v8; evidence, not acceptance)",
             ["c1_dem_anchors_v8.py", "--comparison-task", a.comparison_task, "--phase", "after",
              "--report", f"{CMP}/comparison_report.json"], needs=[INT])
    if "gis_export" in bound:
        if not a.gis_export_lock:
            raise SystemExit("HOLD: the GIS export stage needs --gis-export-lock (the pilot's lock profile)")
        GIS = gen("gis_export")
        step("gis_export", GIS, "post-stage 25 m GIS export readback (pilot v3; production qualification pending)",
             ["ChatGPT/gis_conversion_pilot_20261002_v1/run_pilot_v3.py", "--lock", a.gis_export_lock,
              "--out", GIS], needs=[INT])
    print(f"== MEDIUM {s} {G} HELD; every stage requires independent science gates")



def _downstream_signatures(name, slug, part, cmd):
    """Extend audited selectors; current native metadata is an additional input."""
    parent=cmd.copy()
    for value_flag in ('--detail-samples','--plain-scale-shares'):
        if value_flag in parent:
            i=parent.index(value_flag);del parent[i:i+2]
    for flag in ('--native-source','--no-plate','--no-plates','--preserve-carved-domain','--preserve-source-routes'):
        if flag in parent: parent.remove(flag)
    def path(flag): return (HERE / _one_flag(cmd,flag,True)).resolve()
    field,lem=path('--field'),path('--lem')
    if name=='fit_floor':
        inputs=_base_input_signatures(cmd)
        for p in [path('--input-heights'),field/f'{slug}_uplift_field.npz',lem/'report.json',
                  lem/f'{slug}_lem_start.npy',lem/f'{slug}_lem_raw.npy',lem/f'{slug}_lem_domain.npy']:
            inputs[PV.rel(p)]=PV.sha256(p)
    elif name=='seam':
        parent[0]='l3_seam_grade_v7.py'
        for flag in ('--input-descent','--require-joins','--preserve-spill'):
            if flag in parent:parent.remove(flag)
        i=parent.index('--input-heights');del parent[i:i+2]
        inputs,_=_seam_signatures(slug,part,parent,[lem,field])
        inputs[PV.rel(path('--input-heights'))]=PV.sha256(path('--input-heights'))
    elif name=='stageE':
        parent[0]='l3_glacial_v10.py'
        inputs,_=_glacial_signatures(slug,part,parent,[lem,field])
    elif name=='stageF':
        parent[0]='l3_plains_stage_v11.py' 
        inputs,_=_plains_signatures(slug,part,parent,[path('--glacial'),lem,field])
    elif name.startswith('interiors') or 'integrity' in name or name=='routingQA':
        kind='interiors' if name.startswith('interiors') else 'integrity' if 'integrity' in name else 'routingQA'
        parent[0]={'interiors':'l3_mountain_interiors_v11.py','integrity':'l3_drainage_integrity_v6.py','routingQA':'c1_terrain_routing_qa_v4.py'}[kind]
        if kind!='routingQA':
            i=parent.index('--lem');del parent[i:i+2]
        needs=[path('--heights').parent,field,lem]
        if '--basin-report' in cmd:needs.append(path('--basin-report'))
        inputs,_=_postplains_signatures(kind,slug,part,parent,needs)
    elif name in ('spike','collapse'):
        inputs=_base_input_signatures(cmd)
        inputs[PV.rel(path('--heights'))]=PV.sha256(path('--heights'))
        inputs[PV.rel(field/f'{slug}_uplift_field.npz')]=PV.sha256(field/f'{slug}_uplift_field.npz')
        pp=(HERE/RF/part/f'{slug}_partition.npz').resolve();inputs[PV.rel(pp)]=PV.sha256(pp)
        c=json.loads((HERE/'s13_postplains_input_contract_v1.json').read_text())
        geometry=(HERE/RF/(c['polar_fit'] if slug==c['polar_slug'] else c['native_transform'].format(slug=slug))).resolve()
        inputs[PV.rel(geometry)]=PV.sha256(geometry)
    else:raise ValueError('Unqualified downstream stage '+name)
    if '--preserve-carved-domain' in cmd:
        p=lem/f'{slug}_lem_domain.npy';inputs[PV.rel(p)]=PV.sha256(p)
    inputs.update(_base_input_signatures(cmd))
    for filename in ('pass_routes_v19.json','pass_frame_v19.npz'):
        p=lem/filename
        inputs['selection:'+PV.rel(p)]=_digest(p.is_file())
        if p.exists():inputs[PV.rel(p)]=PV.sha256(p)
    code=_code_signatures(HERE/cmd[0],tracked_run='c1_tracked_run_v4.py')
    checker=HERE/'_scratch/bed_full_contacts_20261031_v3.py'
    for p in [checker,*PV.local_imports(checker)]:code[PV.rel(p)]=PV.sha256(p)
    return inputs,code


def _downstream_review():
    _require_qualified_earth_workflow()
    ap=argparse.ArgumentParser()
    ap.add_argument('--downstream-review',required=True)
    a=ap.parse_args();profile_path=Path(a.downstream_review).resolve()
    cfg=json.loads(profile_path.read_text(encoding='utf8'))
    assert cfg['approved'] is True and cfg['scope']=='downstream-review-only'
    slug,part=cfg['slug'],cfg['partition'];bundle=Path(cfg['output_root']).resolve()
    assert bundle.parent==(HERE/RF).resolve() and not bundle.exists()
    assert len(cfg['stages'])==13
    expected=['fit_floor','seam','stageE','stageF','interiors_a','integrity_a','interiors_b','integrity_b','interiors_b2','spike','collapse','final_integrity','routingQA']
    assert [r['stage'] for r in cfg['stages']]==expected
    for group in ('frozen_inputs','frozen_code'):
        for rel,digest in cfg[group].items():assert PV.sha256(PV.PROJECT/rel)==digest,(group,rel)
    # Prior review completion can support the next authorized stage without being
    # mistaken for final visual acceptance. Rehash its complete input/code closure.
    for raw in cfg['verified_predecessors']:
        folder=Path(raw);rec=json.loads((folder/'COMPLETE.json').read_text())
        for group in ('input_hashes','code_hashes'):
            for rel,digest in rec[group].items():
                p=PV.PROJECT/rel
                if p.is_file():assert PV.sha256(p)==digest,rel
        ok,reasons=COMPLETE.stage_reusable(folder,rec['input_hashes'],rec['code_hashes'],require_accepted=False)
        assert ok,reasons
    if not cfg.get('earth_reference_contract'):
        raise SystemExit('EARTH REFERENCE HOLD: all shaping families need pre/post evidence')
    bundle.mkdir()
    for row in cfg['stages']:
        name=row['stage'];cmd=row['command'];out=(HERE/_one_flag(cmd,'--out',True)).resolve()
        earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'], name, 'before', cmd)
        if name in cfg.get('reuse_stages',[]):
            assert str(out) in cfg['verified_predecessors']
            rec=json.loads((out/'COMPLETE.json').read_text())
            assert rec['parameters']['command']==cmd,'Reuse command differs'
            assert json.loads((out/'READBACK.json').read_text())['passed']
            old_outputs, _ = _outputs_from_provenance(out,cmd)
            earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd, input_hashes=rec['input_hashes'],project=PV.PROJECT)
            earth_after = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'after',cmd,
                {str(out/k):v for k,v in old_outputs.items()})
            COMPLETE.earth_reference_reuse(out,earth_before,earth_after)
            print(f'== REUSED VERIFIED {name}',flush=True)
            continue
        assert out.parent==bundle and not out.exists()
        assert ('--native-source' in cmd or name=='fit_floor') and _one_flag(cmd,'--slug',True)==slug
        inputs,code=_downstream_signatures(name,slug,part,cmd)
        inputs[PV.rel(profile_path)]=PV.sha256(profile_path)
        earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd,input_hashes=inputs,project=PV.PROJECT)
        # Verify every implicit static source still matches the frozen profile.
        for rel,digest in inputs.items():
            p=PV.PROJECT/rel
            if p.is_file() and not p.is_relative_to(bundle) and p!=profile_path:
                assert cfg['frozen_inputs'].get(rel)==digest,('unfrozen source',rel)
        for rel,digest in code.items():assert cfg['frozen_code'].get(rel)==digest,('unfrozen code',rel)
        full=[sys.executable,'-B','c1_tracked_run_v4.py','--declared-output',str(out),'--retries','0','--authority',cfg['authority'],'--why',f'Approved native downstream review: {name}','--',*cmd]
        print(f'== START {name}',flush=True)
        r=subprocess.run(full,cwd=HERE)
        if r.returncode:raise SystemExit(f'STOPPED {name}: retained failed attempt')
        outputs,seeds=_outputs_from_provenance(out,cmd)
        again,again_code=_downstream_signatures(name,slug,part,cmd)
        again[PV.rel(profile_path)]=PV.sha256(profile_path)
        assert inputs==again and code==again_code,'Input/code changed during stage'
        contract=dict(producer_command=cmd,inputs=inputs,code=code,stage=name)
        receipt=out/'READBACK.json'
        check=[sys.executable,'-B','-m','_scratch.bed_full_contacts_20261031_v3','--downstream-check',
            '--slug',slug,'--heights',row['height_output'],'--before',row['before'],
            '--field',_one_flag(cmd,'--field',True),'--lem',_one_flag(cmd,'--lem',True),
            '--receipt',str(receipt),'--contract-json',json.dumps(contract,separators=(',',':')),
            '--generation',str(out),'--subject-bbox',*map(str,cfg['subject_bbox']),
            '--subject-point',*map(str,cfg['subject_point'])]
        r=subprocess.run(check,cwd=HERE)
        if r.returncode:raise SystemExit(f'STOPPED {name}: independent check failed; retained')
        proof=json.loads(receipt.read_text());assert proof['passed'] is True
        outputs[receipt.name]=PV.sha256(receipt)
        if COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd) != earth_before:
            raise SystemExit('EARTH REFERENCE HOLD: pre-comparison evidence changed during shaping')
        earth_after = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'after',cmd,
            {str(out/k):v for k,v in outputs.items()})
        COMPLETE.write_complete(out,generation_id=out.name,status='COMPLETE',input_hashes=inputs,code_hashes=code,
            parameters={'command':cmd,'earth_before':earth_before,'earth_after':earth_after},seeds=seeds,output_hashes=outputs,shapes={},completed_stages=[name],
            dependency_bundle={'scope':'Approved downstream review; independent source/effective-control/local-outlet check',
                               'readback_sha256':PV.sha256(receipt)},acceptance_state='REVIEW_PENDING',
            gates={'tracked_zero_exit':True,'provenance_outputs_exact':True,'independent_readback':True})
        ok,reasons=COMPLETE.validate_complete(out,inputs,code);assert ok,reasons
        print(f'== VERIFIED {name}; visual/final acceptance pending',flush=True)
        if cfg.get('stop_after')==name:
            print(f'== QUALIFICATION STOP after verified {name}; later stages unexecuted',flush=True)
            return
    print('== Downstream review stages verified; final prescribed-network review and comparison still required',flush=True)



def _fine_plains_review():
    """Same tracked chain; fine review still requires actual Earth evidence."""
    ap=argparse.ArgumentParser();ap.add_argument('--fine-review',required=True);a=ap.parse_args()
    profile=Path(a.fine_review).resolve();cfg=json.loads(profile.read_text(encoding='utf-8'))
    production=cfg.get('scope')=='approved-25m-production-profile-repair'
    repair=production or cfg.get('scope')=='approved-25m-physical-drainage-repair'
    physical=cfg.get('scope')=='approved-25m-holistic-physical-first-step'
    transition=cfg.get('scope')=='approved-25m-rolling-plains-transition'
    fine25=repair or physical or transition or cfg.get('scope')=='approved-25m-rolling-plains-review'
    if cfg.get('scope') not in ('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition','approved-25m-holistic-physical-first-step','approved-25m-physical-drainage-repair','approved-25m-production-profile-repair') or cfg.get('approved') is not True:raise SystemExit('HOLD: fine scope')
    out=Path(cfg['output']).resolve()
    if out.exists() or not out.is_relative_to((HERE/RF).resolve()):raise SystemExit('HOLD: fresh tracked generation required')
    for group in ('inputs','code'):
        for path,digest in cfg[group].items():
            if PV.sha256(Path(path))!=digest:raise SystemExit('HOLD: changed '+path)
    command=['l3_plains_stage_v95.py' if production else 'l3_plains_stage_v94.py' if repair else 'l3_plains_stage_v93.py' if physical else 'l3_plains_stage_v78.py' if transition else 'l3_plains_stage_v75.py' if fine25 else 'l3_plains_stage_v58.py','--fine-review',str(profile),'--out',str(out)]
    before=COMPLETE.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=PV.PROJECT)
    full=[sys.executable,'-B','c1_tracked_run_v4.py','--declared-output',str(out),'--retries','0','--authority',cfg['authority'],'--why',('Approved retained 25m rolling-plains GIS-seeded pilot' if fine25 else 'Approved retained 75m rolling-plains GIS-seeded pilot'),'--',*command]
    result=subprocess.run(full,cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: preserved fine candidate failure')
    if COMPLETE.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=PV.PROJECT)!=before:raise SystemExit('HOLD: changed pre-comparison')
    if repair:
        print('Saved-step connection repair retained; independent drainage, profile and six-source visual review required. No erosion or COMPLETE.',flush=True)
        return
    if physical:
        print('Retained first physical step; independent readback and six-source visual review required. No continuation or COMPLETE.',flush=True)
        return
    # Comparison output is prepared in the same existing inspector line; it
    # cannot assert visual acceptance before actual image inspection.
    result=subprocess.run([sys.executable,'-B',cfg['inspector'],'--fine-pilot-review',str(profile),'--phase','after','--out',cfg['after_review']],cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: fine independent comparison failed')
    print('Fine candidate and independent comparison saved; visual/final acceptance pending. No COMPLETE or downstream release.',flush=True)

def _receiving_join_slice():
    """Chain-owned invocation of the typed slice; identity-gated, no launch authority."""
    ap=argparse.ArgumentParser()
    ap.add_argument('--receiving-join-slice',required=True,help='typed receiving-join slice profile (JSON)')
    ap.add_argument('--out',required=True)
    ap.add_argument('--work',default=None)
    ap.add_argument('--resume',action='store_true')
    ap.add_argument('--production-bindings',default='ChatGPT/world_model/profiles/lp_production_manifest_v2.json')
    a=ap.parse_args()
    manifest=Path(a.production_bindings) if Path(a.production_bindings).is_absolute() else (PV.PROJECT/a.production_bindings)
    manifest=manifest.resolve()
    if not manifest.is_file() or not manifest.is_relative_to(PV.PROJECT):raise SystemExit('HOLD: production bindings manifest missing or outside the project')
    doc=json.loads(manifest.read_text(encoding='utf-8'))
    if doc.get('schema')!='terrain-production-readiness-v1' or doc.get('production_authorized') is not False:raise SystemExit('HOLD: production bindings manifest schema or authorization mismatch')
    declared=PRODUCTION_STAGE_DECLARATIONS['plains_fit']
    stage=next((s for s in doc.get('stages',[]) if s.get('id')=='plains_fit'),None)
    if stage is None or Path(stage['candidate_path']).name!=declared:raise SystemExit('HOLD: manifest plains_fit candidate differs from this runner declaration')
    pinned={row['path']:row['sha256'] for row in doc.get('code',[])}.get(stage['candidate_path'])
    producer=_producer_path(declared)
    if pinned is None or not producer.is_file() or PV.sha256(producer)!=pinned:raise SystemExit('HOLD: plains_fit producer identity differs from the manifest pin')
    profile=Path(a.receiving_join_slice).resolve()
    if not profile.is_file():raise SystemExit('STOPPED: slice profile missing: %s'%profile)
    command=[sys.executable,'-B',str(producer),'--receiving-join-profile',str(profile),'--root',str(PV.PROJECT),'--out',str(Path(a.out).resolve())]
    if a.work:command+=['--work',str(Path(a.work).resolve())]
    if a.resume:command+=['--resume']
    result=subprocess.run(command,cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: preserved slice failure or refusal (exit %d)'%result.returncode)
    print('Chain-invoked typed slice saved; input identity, saved readback and regression are enforced by the producer route. Not bank admission, drainage, morphology or terrain acceptance; no COMPLETE or downstream release.',flush=True)

if __name__ == "__main__":
    if "--compare-saved" in sys.argv:
        ap=argparse.ArgumentParser()
        ap.add_argument('--compare-saved',required=True)
        ap.add_argument('--out',required=True)
        ap.add_argument('--stop-after-before',action='store_true')
        a=ap.parse_args()
        print(COMPLETE.execute_saved_comparisons(a.compare_saved,a.out,stop_after_before=a.stop_after_before))
    elif "--fine-review" in sys.argv: _fine_plains_review()
    elif "--downstream-review" in sys.argv: _downstream_review()
    elif "--receiving-join-slice" in sys.argv: _receiving_join_slice()
    else: main()
