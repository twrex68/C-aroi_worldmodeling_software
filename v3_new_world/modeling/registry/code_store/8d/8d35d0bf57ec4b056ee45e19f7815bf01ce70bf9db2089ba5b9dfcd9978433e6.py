# REUSE CHECK v10: parse actual inventory/use and numeric members; see patcher.
# s13_complete_v5: exact identities, bundle binding and fail-closed gate contract.
# REUSE CHECK: _s12_patchers/make_s13_complete_v5.py and
# ChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md.
"""
s13_complete_v5.py -- same-line malformed-evidence refusal.

Plan: CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md r2 §5.0 proof 4, §7, Appendix A4.
Codex review findings A10/P9: chain v3's step() (c1_s12_medium_chain_v3.py) treats
`Path(HERE / out).exists()` as "this stage is done" -- a directory that exists for any
reason (a partial write, a stale run, a cold-moved-away generation with only a pointer
stub left behind) is wrongly accepted as a finished stage and skipped. This version supplies exact identity and accepted-state checks for the held
medium chain v6. It does not qualify any terrain stage for execution or reuse.

Everything below is bookkeeping schema, not a modeling decision: field names, the
"COMPLETE" status string, the moved-pointer filename, and the ACCEPTANCE states are all
[PROPOSED] -- the author has not ruled on this schema (plan r2 §7 asks for it at the next
review). No gate is relaxed and no gate semantics are added beyond what the brief states:
"ok" requires every named gate to be non-false; this module invents no new gate meaning.

COMPLETE.json is written atomically: the record is written to a temp file in the same
directory (same filesystem -> os.replace is atomic on both Windows and POSIX) and only
then swapped into place with os.replace. A reader can therefore never observe a partially
written COMPLETE.json; the worst case after a crash mid-write is a leftover
COMPLETE.json.tmp beside a MISSING COMPLETE.json, which validate_complete reports as not
reusable (case f).
"""
import hashlib
import json
import os
import time
from pathlib import Path

SCHEMA_COMPLETE = "cearoi_complete_v1"          # [PROPOSED]
SCHEMA_ACCEPTANCE = "cearoi_acceptance_v1"      # [PROPOSED]
COMPLETE_NAME = "COMPLETE.json"
TMP_SUFFIX = ".tmp"
ACCEPTANCE_NAME = "ACCEPTANCE.json"
MOVED_NAME = "MOVED_TO_F.json"                  # [PROPOSED] cold-move pointer stub (A4)

STATUS_COMPLETE = "COMPLETE"                    # the only status write_complete emits
STATE_REVIEW_PENDING = "REVIEW_PENDING"         # [PROPOSED]
STATE_VALID = "VALID"
STATE_INVALIDATED = "INVALIDATED"


def sha256_file(path) -> str:
    """Streaming sha256 of a file's bytes (does not load the whole file in memory)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_json(final_path: Path, record: dict) -> Path:
    final_path = Path(final_path)
    final_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = final_path.with_name(final_path.name + TMP_SUFFIX)
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, final_path)  # atomic swap on win32 (MoveFileExW) and POSIX
    return final_path


def write_complete(stage_dir, *, schema=SCHEMA_COMPLETE, generation_id, status,
                    input_hashes: dict, code_hashes: dict, parameters: dict, seeds,
                    output_hashes: dict, shapes: dict, completed_stages: list,
                    dependency_bundle: dict, acceptance_state, gates: dict = None):
    """Write stage_dir/COMPLETE.json atomically (tmp file + os.replace).

    `output_hashes` keys are filenames; relative names resolve against stage_dir,
    absolute paths are kept as given. `gates` is optional [PROPOSED]: a dict of
    gate-name -> bool; validate_complete fails the record if any value is False.
    Returns the Path written.
    """
    stage_dir = Path(stage_dir)
    record = dict(
        schema=schema,
        generation_id=generation_id,
        status=status,
        written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        input_hashes=dict(input_hashes),
        code_hashes=dict(code_hashes),
        parameters=dict(parameters),
        seeds=seeds,
        output_hashes=dict(output_hashes),
        shapes=dict(shapes),
        completed_stages=list(completed_stages),
        dependency_bundle=dict(dependency_bundle),
        acceptance_state=acceptance_state,
        gates=dict(gates or {}),
    )
    return _atomic_write_json(stage_dir / COMPLETE_NAME, record)


def _resolve_output_path(stage_dir: Path, name: str) -> Path:
    p = Path(name)
    return p if p.is_absolute() else (stage_dir / p)


def _compare_exact_hashes(label, recorded, current, reasons):
    """Reject omitted as well as changed identities; no subset comparison."""
    if current is None:
        reasons.append(f"{label} current identity set not supplied")
        return
    if not isinstance(recorded, dict) or not isinstance(current, dict):
        reasons.append(f"{label} identities must be dictionaries")
        return
    missing = sorted(set(current) - set(recorded))
    extra = sorted(set(recorded) - set(current))
    if missing:
        reasons.append(f"{label} missing recorded identities: {missing}")
    if extra:
        reasons.append(f"{label} unverified recorded identities: {extra}")
    for name in sorted(set(current) & set(recorded)):
        if recorded[name] != current[name]:
            reasons.append(f"{label} {name!r} hash is stale")


def validate_complete(stage_dir, current_input_hashes: dict, current_code_hashes: dict):
    """Returns (ok: bool, reasons: list[str]).

    ok is True only if: COMPLETE.json exists and parses as JSON; status ==
    "COMPLETE"; the caller supplies exactly the recorded input/code identities and hashes; every file named in output_hashes exists AND its
    current sha256 matches the recorded one; and no gates field is False.
    Never raises -- any read/parse failure is reported as a reason, not an
    exception (case f).
    """
    stage_dir = Path(stage_dir)
    complete_path = stage_dir / COMPLETE_NAME
    tmp_path = stage_dir / (COMPLETE_NAME + TMP_SUFFIX)
    reasons = []

    if not complete_path.exists():
        if tmp_path.exists():
            return False, ["no COMPLETE.json (a .tmp file is present: a prior write never finished)"]
        return False, ["no COMPLETE.json"]

    try:
        with open(complete_path, "r", encoding="utf-8") as f:
            record = json.load(f)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        return False, [f"COMPLETE.json unreadable/corrupt: {e.__class__.__name__}: {e}"]

    if not isinstance(record, dict):
        return False, ["COMPLETE.json did not parse to an object"]

    if record.get("schema") != SCHEMA_COMPLETE:
        reasons.append("completion schema missing or unsupported")
    if record.get("generation_id") != stage_dir.name:
        reasons.append("generation id differs from stage directory")

    if record.get("status") != STATUS_COMPLETE:
        reasons.append(f"status is {record.get('status')!r}, not {STATUS_COMPLETE!r}")

    gates = record.get("gates") or {}
    if not isinstance(gates, dict) or not gates:
        reasons.append("no named completion gates")
        gates = {}
    red = sorted(k for k, v in gates.items() if v is not True)
    if red:
        reasons.append(f"red gate(s): {red}")

    _compare_exact_hashes("input", record.get("input_hashes"), current_input_hashes, reasons)
    _compare_exact_hashes("code", record.get("code_hashes"), current_code_hashes, reasons)

    rec_outputs = record.get("output_hashes") or {}
    if not isinstance(rec_outputs, dict) or not rec_outputs:
        reasons.append("no named output hashes")
        rec_outputs = {}
    for name, rec_hash in rec_outputs.items():
        if not isinstance(name, str) or not name or not isinstance(rec_hash, str):
            reasons.append("invalid output identity or hash")
            continue
        out_path = _resolve_output_path(stage_dir, name)
        if not out_path.resolve().is_relative_to(stage_dir.resolve()):
            reasons.append(f"output outside stage directory: {name}")
            continue
        if not out_path.exists():
            reasons.append(f"output file missing: {name}")
            continue
        try:
            actual = sha256_file(out_path)
        except OSError as e:
            reasons.append(f"output file unreadable: {name} ({e.__class__.__name__})")
            continue
        if actual != rec_hash:
            reasons.append(f"output file hash mismatch: {name}")

    return (len(reasons) == 0), reasons


def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None,
                   *, require_accepted=True, gate_contract=None):
    """The single entry chain v4 calls instead of `Path(out).exists()`.

    Returns (reusable: bool, reasons: list[str]). A directory that holds only a
    MOVED_TO_F.json pointer (the generation was cold-moved to the archive/F:) and
    no COMPLETE.json is reported as not reusable with reason "moved" rather than
    being treated as a present-but-unvalidated output.
    """
    stage_dir = Path(stage_dir)
    if not stage_dir.exists():
        return False, ["stage directory does not exist"]
    complete_path = stage_dir / COMPLETE_NAME
    moved_path = stage_dir / MOVED_NAME
    if moved_path.exists() and not complete_path.exists():
        return False, ["moved"]
    ok, reasons = validate_complete(stage_dir, current_input_hashes, current_code_hashes)
    if require_accepted:
        try:
            record = json.loads(complete_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return False, reasons or ["completion record unreadable"]
        if not isinstance(record, dict):
            return False, reasons or ["completion record is not an object"]
        if record.get("acceptance_state") != STATE_VALID:
            reasons.append("scientific acceptance is not VALID")
        state, changed = validate_acceptance(stage_dir, expected_outputs=record.get("output_hashes"),
                                             require_complete=True, gate_contract=gate_contract)
        if state != STATE_VALID:
            reasons.extend(f"scientific acceptance: {item}" for item in changed)
    return (ok and not reasons), reasons


def acceptance_stub(stage_dir, bundle: dict):
    """Hash every member file of `bundle` (member name -> file path) and write
    stage_dir/ACCEPTANCE.json with state REVIEW_PENDING.

    [PROPOSED API NOTE] the brief gives this as `acceptance_stub(bundle: dict)`
    paired with `validate_acceptance(dir)`. For the second call to re-hash the
    same bundle from a bare directory, the first call must record where the
    bundle's members live; `stage_dir` is therefore an explicit first argument
    here (ACCEPTANCE.json itself carries each member's path, so validate_acceptance
    needs only the directory it was written into). See the final report's API
    notes for the alternative considered (a `_dir` key inside `bundle`).
    """
    stage_dir = Path(stage_dir)
    members = {}
    for name, path in bundle.items():
        path = Path(path)
        members[name] = dict(path=str(path), sha256=sha256_file(path))
    record = dict(
        schema=SCHEMA_ACCEPTANCE,
        state=STATE_REVIEW_PENDING,
        written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        members=members,
    )
    return _atomic_write_json(stage_dir / ACCEPTANCE_NAME, record)


def validate_acceptance(stage_dir, *, expected_outputs=None, require_complete=False,
                        gate_contract=None):
    """Re-hash the bundle recorded in stage_dir/ACCEPTANCE.json.

    Returns (state, changed): state is "VALID" only for a VALID record with
    nonempty true gates and unchanged members; otherwise
    "INVALIDATED" with changed listing exactly the member names whose file is
    missing or whose hash no longer matches. Never raises.
    """
    stage_dir = Path(stage_dir)
    acc_path = stage_dir / ACCEPTANCE_NAME
    if not acc_path.exists():
        return STATE_INVALIDATED, ["ACCEPTANCE.json missing"]
    try:
        with open(acc_path, "r", encoding="utf-8") as f:
            record = json.load(f)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        return STATE_INVALIDATED, [f"ACCEPTANCE.json unreadable/corrupt: {e.__class__.__name__}"]

    if not isinstance(record, dict) or record.get("schema") != SCHEMA_ACCEPTANCE or record.get("state") != STATE_VALID:
        return STATE_INVALIDATED, ["acceptance record is not VALID"]
    gates = record.get("gates")
    if not isinstance(gates, dict) or not gates or any(v is not True for v in gates.values()):
        return STATE_INVALIDATED, ["independent scientific gates absent or red"]
    members = record.get("members")
    if not isinstance(members, dict) or not members:
        return STATE_INVALIDATED, ["acceptance members absent"]
    # The caller must supply a reviewed, stage-specific contract. A self-declared
    # list of all-true gate names in ACCEPTANCE.json is never authority.
    if not isinstance(gate_contract, dict) or gate_contract.get("status") != "QUALIFIED":
        return STATE_INVALIDATED, ["qualified independent gate contract not supplied"]
    required = gate_contract.get("gates")
    if not isinstance(required, dict) or not required:
        return STATE_INVALIDATED, ["qualified contract has no required gates"]
    try:
        canonical = json.dumps(gate_contract, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError):
        return STATE_INVALIDATED, ["qualified gate contract is not canonical JSON"]
    contract_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if record.get("gate_contract_sha256") != contract_hash:
        return STATE_INVALIDATED, ["acceptance gate contract identity mismatch"]
    if set(gates) != set(required):
        return STATE_INVALIDATED, ["acceptance gate names differ from required contract"]
    evidence = record.get("gate_evidence")
    if not isinstance(evidence, dict) or set(evidence) != set(required):
        return STATE_INVALIDATED, ["independent gate evidence missing or extra"]
    for gate_id, specification in required.items():
        proof = evidence.get(gate_id)
        if not isinstance(specification, dict) or not isinstance(proof, dict):
            return STATE_INVALIDATED, [f"malformed independent gate: {gate_id}"]
        checker_hash = specification.get("checker_sha256")
        if not isinstance(checker_hash, str) or len(checker_hash) != 64:
            return STATE_INVALIDATED, [f"checker identity absent: {gate_id}"]
        if proof.get("checker_sha256") != checker_hash:
            return STATE_INVALIDATED, [f"checker identity mismatch: {gate_id}"]
        checker_raw = proof.get("checker_path")
        report_raw = proof.get("report_path")
        if not isinstance(checker_raw, str) or not checker_raw or not isinstance(report_raw, str) or not report_raw:
            return STATE_INVALIDATED, [f"checker or report path absent: {gate_id}"]
        checker_path = Path(checker_raw)
        report_path = Path(report_raw)
        if not checker_path.is_absolute():
            checker_path = stage_dir / checker_path
        if not report_path.is_absolute():
            report_path = stage_dir / report_path
        if not checker_path.is_file() or not report_path.is_file():
            return STATE_INVALIDATED, [f"checker or report missing: {gate_id}"]
        try:
            if sha256_file(checker_path) != checker_hash or sha256_file(report_path) != proof.get("report_sha256"):
                return STATE_INVALIDATED, [f"checker or report changed: {gate_id}"]
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return STATE_INVALIDATED, [f"gate report unreadable: {gate_id}"]
        if (not isinstance(report, dict) or report.get("criterion_id") != gate_id
                or report.get("passed") is not True
                or report.get("contract_sha256") != contract_hash):
            return STATE_INVALIDATED, [f"gate report does not prove pass: {gate_id}"]
    changed = []
    if require_complete:
        complete_path = (stage_dir / COMPLETE_NAME).resolve()
        expected = {complete_path: sha256_file(complete_path)} if complete_path.is_file() else {}
        if not expected:
            changed.append("COMPLETE.json missing")
        if not isinstance(expected_outputs, dict) or not expected_outputs:
            changed.append("stage outputs absent")
        else:
            for name, digest in expected_outputs.items():
                if not isinstance(name, str) or not name or not isinstance(digest, str):
                    changed.append("invalid stage output identity")
                    continue
                path = _resolve_output_path(stage_dir, name).resolve()
                if not path.is_relative_to(stage_dir.resolve()):
                    changed.append(f"output outside stage directory: {name}")
                    continue
                if path in expected and expected[path] != digest:
                    changed.append(f"conflicting output identity: {name}")
                expected[path] = digest
        accepted = {}
        for name, info in members.items():
            if not isinstance(info, dict) or not isinstance(info.get("path"), str):
                continue
            path = Path(info["path"])
            if not path.is_absolute():
                path = stage_dir / path
            path = path.resolve()
            if path in accepted and accepted[path] != info.get("sha256"):
                changed.append(f"conflicting acceptance member: {name}")
            accepted[path] = info.get("sha256")
        for path, digest in expected.items():
            if accepted.get(path) != digest:
                changed.append(f"acceptance omits or misbinds {path.name}")
    for name, info in members.items():
        if not isinstance(name, str) or not isinstance(info, dict):
            changed.append(str(name))
            continue
        raw_path = info.get("path")
        if not isinstance(raw_path, str) or not raw_path:
            changed.append(name)
            continue
        path = Path(raw_path)
        if not path.is_absolute():
            path = stage_dir / path
        if not path.is_file():
            changed.append(name)
            continue
        try:
            actual = sha256_file(path)
        except OSError:
            changed.append(name)
            continue
        if actual != info.get("sha256"):
            changed.append(name)

    if changed:
        return STATE_INVALIDATED, sorted(changed)
    return STATE_VALID, []


# AUTHOR 2026-10-31: ALL terrain types/families, including future/unlisted ones,
# START and STOP with 6–12 geographically varied high-fidelity Earth DEM and
# scientific-image examples per SUBCLASS. Use transformed seeds/inspiration, NEVER
# exact Earth copies. Metrics, topology and inspected morphology all matter.
# This validates evidence binding/coverage; it cannot certify visual truth itself.
# Taxonomy is an extensible modelling inventory, NOT a claim that Earth reference
# banks or physical solvers for these subclasses have already been qualified.
# Sources: author's Geographical_feature, Glossary_of_landforms, Geomorphology,
# Orogeny, Drainage_system_(geomorphology), Physiographic_region links (2026-10-31).
EARTH_TERRAIN_SUBCLASSES = {
    'alpine_mountains': ('glaciated_massif', 'carbonate_massif', 'crystalline_massif', 'paraglacial_massif'),
    'andean_mountains': ('volcanic_arc', 'arid_high_plateau_margin', 'humid_dissected_front', 'glaciated_cordillera'),
    'other_mountains': ('collision_front', 'fold_thrust_belt', 'accretionary_belt', 'old_eroded_orogen', 'fault_block'),
    'hills_roughlands': ('rounded_dendritic', 'structural_trellis', 'rocky_knob_basin', 'badlands', 'loess_gullies'),
    'plains': ('rolling_dendritic', 'humid_dissected', 'dry_dissected', 'rolling_loess', 'till_plain', 'outwash', 'alluvial', 'lacustrine', 'coastal'),
    'plateaus': ('sedimentary_dissected', 'basaltic', 'crystalline', 'karstic', 'uplifted_peneplain'),
    'canyonlands': ('layered_rock', 'bedrock_gorge', 'slot_canyon', 'incised_meander', 'badland_transition'),
    'river_valleys': ('confined_bedrock', 'terraced_alluvial', 'meandering_floodplain', 'braided', 'anabranching', 'ephemeral'),
    'drainage_networks': ('dendritic', 'parallel', 'trellis', 'rectangular', 'radial', 'centripetal', 'deranged', 'annular', 'angular'),
    'lakes': ('tectonic', 'glacial_overdeepened', 'moraine_dammed', 'volcanic', 'karst', 'oxbow', 'endorheic_playa'),
    'rifts': ('asymmetric_half_graben', 'symmetric_graben', 'volcanic_rift', 'rift_lake_corridor', 'uplifted_rift_shoulder'),
    'coasts': ('rocky_headland', 'soft_cliff', 'barrier_lagoon', 'ria', 'tidal_flat', 'deltaic', 'mangrove', 'reef_fringed'),
    'fjords': ('branching_alpine', 'trough_sill', 'skerry_fjard', 'glaciated_plateau_margin'),
    'islands': ('continental_fragment', 'young_volcanic', 'eroded_volcanic', 'barrier', 'coral_atoll', 'uplifted_reef', 'glacial_archipelago'),
    'glacial_depositional': ('moraine', 'drumlin_field', 'esker_kame', 'outwash_fan'),
    'periglacial': ('thermokarst', 'patterned_ground', 'solifluction', 'rock_glacier'),
    'aeolian': ('barchan_field', 'linear_dunes', 'star_dunes', 'parabolic_dunes', 'yardang', 'deflation_basin'),
    'karst': ('doline_field', 'cockpit', 'tower', 'polje', 'karst_valley'),
    'volcanic': ('shield', 'stratovolcano', 'caldera', 'lava_plateau', 'maar', 'lava_flow_field'),
    'hillslope': ('talus', 'landslide', 'debris_flow_fan', 'soil_mantled', 'bedrock_scarp'),
    'wetlands': ('riverine', 'lacustrine', 'peatland', 'salt_marsh', 'mangrove_tidal'),
    'submarine': ('shelf', 'slope_canyon', 'submarine_fan', 'abyssal_plain', 'ridge', 'trench', 'seamount', 'reef_platform'),
    'impact': ('simple_crater', 'complex_crater', 'eroded_crater'),
    'transitions': ('mountain_piedmont', 'escarpment_apron', 'valley_wall_floor', 'shoreface', 'basin_margin')
}



def _earth_array(record, asset):
    """Verify a numeric member's content, separate from its enclosing file."""
    import numpy as np
    path = asset(record)
    if path.suffix.lower() == '.npz':
        member = record.get('member')
        if not isinstance(member, str) or not member:
            raise ValueError('EARTH REFERENCE HOLD: NPZ member required')
        with np.load(path, allow_pickle=False) as source:
            if member not in source.files:
                raise ValueError('EARTH REFERENCE HOLD: absent NPZ member')
            data = source[member]
    elif path.suffix.lower() == '.npy' and record.get('member') is None:
        data = np.load(path, allow_pickle=False)
    else:
        raise ValueError('EARTH REFERENCE HOLD: numeric NPY/NPZ evidence required')
    if data.ndim != 2 or not data.size or data.dtype.kind not in 'biuf' or not np.isfinite(data).all():
        raise ValueError('EARTH REFERENCE HOLD: invalid numeric evidence array')
    # Shape and dtype are part of the identity; a byte string alone is ambiguous.
    header = json.dumps(dict(shape=list(data.shape), dtype=data.dtype.str), sort_keys=True).encode()
    h = hashlib.sha256(header + b'\0' + np.ascontiguousarray(data).tobytes()).hexdigest()
    if record.get('array_sha256') != h:
        raise ValueError('EARTH REFERENCE HOLD: numeric member content changed')
    return data, h


def _earth_inventory(row, families, stage, asset, input_hashes, project):
    import numpy as np
    inv = json.loads(asset(row.get('family_inventory')).read_text(encoding='utf-8-sig'))
    if not isinstance(inv, dict) or inv.get('schema') != 'earth-family-inventory-v1':
        raise ValueError('EARTH REFERENCE HOLD: unparsed/unknown family inventory')
    generation = row.get('generation_id')
    if not isinstance(generation, str) or not generation or (inv.get('stage'), inv.get('generation_id')) != (stage, generation):
        raise ValueError('EARTH REFERENCE HOLD: family inventory stage/generation mismatch')
    labels, _ = _earth_array(inv.get('labels'), asset)
    affected, _ = _earth_array(row.get('affected_mask'), asset)
    if affected.dtype.kind != 'b' or labels.dtype.kind not in 'iu' or labels.shape != affected.shape or not affected.any():
        raise ValueError('EARTH REFERENCE HOLD: invalid actual class/affected masks')
    codes = inv.get('family_codes', {})
    if (not isinstance(codes, dict) or set(codes) != set(families)
        or any(type(v) is not int or v <= 0 for v in codes.values())
        or len(set(codes.values())) != len(codes)):
        raise ValueError('EARTH REFERENCE HOLD: ambiguous family codes')
    counts = {family: int(np.count_nonzero(affected & (labels == code))) for family, code in codes.items()}
    if any(n == 0 for n in counts.values()) or sum(counts.values()) != int(affected.sum()) or inv.get('affected_counts') != counts:
        raise ValueError('EARTH REFERENCE HOLD: missing/extra/miscounted affected family coverage')
    terrain = inv.get('terrain')
    p = asset(terrain)
    if input_hashes is not None:
        actual = {str((Path(project)/name).resolve()): value for name, value in input_hashes.items()}
        if actual.get(str(p)) != terrain['sha256']:
            raise ValueError('EARTH REFERENCE HOLD: inventory is not bound to a stage input')
    return inv


def _earth_usage(row, refs, families, stage, asset):
    """Read prior/current use and enumerate overlap, without inventing a reuse quota."""
    import math
    rec = row.get('reference_usage_ledger')
    ledger = json.loads(asset(rec).read_text(encoding='utf-8-sig'))
    if not isinstance(ledger, dict) or ledger.get('schema') != 'earth-reference-usage-v1' or not isinstance(ledger.get('entries'), list):
        raise ValueError('EARTH REFERENCE HOLD: unparsed/unknown reference usage history')
    entries = ledger['entries']; ids = set(); current = []
    leaves = {major+'/'+sub for major, subs in EARTH_TERRAIN_SUBCLASSES.items() for sub in subs}
    def bounds(b):
        if (not isinstance(b, list) or len(b) != 4 or any(type(x) not in (int, float) or not math.isfinite(x) for x in b)
            or not (-180 <= b[0] < b[2] <= 180 and -90 <= b[1] < b[3] <= 90)):
            raise ValueError('EARTH REFERENCE HOLD: invalid bounds; split antimeridian footprints explicitly')
        return b
    for entry in entries:
        if not isinstance(entry, dict) or any(not isinstance(entry.get(k), str) or not entry[k] for k in
                ('usage_id', 'generation_id', 'stage', 'family', 'reference_id', 'example_key', 'transform_id')):
            raise ValueError('EARTH REFERENCE HOLD: incomplete typed reference use')
        if entry['usage_id'] in ids or entry['family'] not in leaves or entry.get('status') not in ('planned', 'retained', 'rejected'):
            raise ValueError('EARTH REFERENCE HOLD: duplicate/unclassified use history')
        ids.add(entry['usage_id']); bounds(entry.get('bounds_wgs84'))
        if (entry['generation_id'], entry['stage'], entry['status']) == (row['generation_id'], stage, 'planned'):
            current.append(entry)
    expected = {(f, r) for f in families for r in row['seed_adaptation'][f]['reference_ids']}
    if {(e['family'], e['reference_id']) for e in current} != expected:
        raise ValueError('EARTH REFERENCE HOLD: use history omits/substitutes planned seed assignment')
    for e in current:
        ref = next(r for r in refs[e['family']] if r['id'] == e['reference_id'])
        b = bounds(ref.get('bounds_wgs84')); a = e['bounds_wgs84']
        if e['example_key'] != ref['example_key'] or not (b[0] <= a[0] < a[2] <= b[2] and b[1] <= a[1] < a[3] <= b[3]):
            raise ValueError('EARTH REFERENCE HOLD: use outside declared source geography')
    overlaps = set()
    for a in current:
        for b in entries:
            if a['usage_id'] == b['usage_id'] or b['status'] == 'rejected':
                continue
            x, y = a['bounds_wgs84'], b['bounds_wgs84']
            if max(x[0], y[0]) < min(x[2], y[2]) and max(x[1], y[1]) < min(x[3], y[3]):
                overlaps.add(tuple(sorted((a['usage_id'], b['usage_id']))))
    return dict(ledger_sha256=rec['sha256'], overlapping_uses=[list(p) for p in sorted(overlaps)])


def earth_reference_evidence(contract_path, stage, phase, command, outputs=None, input_hashes=None, project=None):
    def need(value, message):
        if not value:
            raise ValueError('EARTH REFERENCE HOLD: ' + message)
    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    need(phase in ('before', 'after'), 'invalid lifecycle phase')
    need(contract_path, 'reference contract required for every shaping stage')
    path = Path(contract_path).resolve(strict=True)
    cfg = json.loads(path.read_text(encoding='utf-8-sig'))
    need(cfg.get('schema') == 'earth-reference-lifecycle-v1', 'unknown contract')
    row = cfg.get('stages', {}).get(stage)
    need(isinstance(row, dict), 'uncovered stage ' + stage)
    families = row.get('families', [])
    need(families and len(set(families)) == len(families), 'missing/duplicate affected families')
    leaves = {major + '/' + sub for major, subs in EARTH_TERRAIN_SUBCLASSES.items() for sub in subs}
    need(set(families) <= leaves, 'declare registered major/subclass leaves; broad or unknown classes are held')
    need(row.get('coverage_reviewed') is True, 'affected-family inventory not reviewed')
    bound = {str(path): sha256_file(path)}
    def asset(record, require_hash=True):
        need(isinstance(record, dict), 'missing evidence asset')
        p = Path(record['path'])
        need(p.is_absolute(), 'evidence paths must be absolute')
        p = p.resolve(strict=True)
        need(p.is_file() and p.stat().st_size > 0, 'empty evidence')
        h = sha256_file(p)
        need(not require_hash or h == record.get('sha256'), 'changed evidence: ' + str(p))
        bound[str(p)] = h
        return p
    _earth_inventory(row, families, stage, asset, input_hashes, project)
    process = row.get('process_model', {})
    need(all(process.get(k) for k in ('geological_context', 'structure_and_lithology',
         'climate_and_water', 'process_sequence', 'sediment_sources_and_sinks',
         'boundary_conditions', 'time_and_length_scales', 'resolution_limits', 'primary_sources')),
         'missing process-based geomorphology context/sequence/source basis')
    refs = {}
    reference_sets = set()
    for family in families:
        examples = cfg.get('families', {}).get(family, [])
        need(6 <= len(examples) <= 12, family + ' requires 6–12 Earth examples')
        ids, places, dem_hashes = set(), set(), set()
        for ref in examples:
            identity = ref.get('id')
            place = ref.get('example_key')
            need(identity and identity not in ids and place and place not in places,
                 'repeated identity/geographic example in ' + family)
            ids.add(identity); places.add(place)
            need(all(ref.get(k) for k in ('source_url', 'bounds_wgs84', 'vertical_datum',
                 'native_resolution_m', 'effective_resolution_m', 'family_match', 'limitations')),
                 'incomplete scientific metadata for ' + identity)
            need(ref.get('high_fidelity_reviewed') is True, 'unqualified resolution/source')
            dem = ref.get('dem')
            dem_path = asset(dem); asset(ref.get('scientific_image'))
            if dem_path.suffix.lower() in ('.npz', '.npy'):
                _, dem_identity = _earth_array(dem, asset)
            else:
                need(dem.get('member') is None, 'member selection only supported on verified NPZ')
                dem_identity = dem['sha256']
            need(dem_identity not in dem_hashes, 'duplicate DEM example')
            dem_hashes.add(dem_identity)
            need(all(isinstance(ref[k], (int, float)) and ref[k] > 0 for k in
                     ('native_resolution_m', 'effective_resolution_m')), 'invalid spatial resolution')
        need(len({r.get('geographic_region') for r in examples if r.get('geographic_region')}) >= 2,
             'examples lack geographic diversity')
        key = frozenset(places)
        need(key not in reference_sets, 'subclasses cannot reuse an identical reference bank')
        reference_sets.add(key)
        refs[family] = examples
        seed = row.get('seed_adaptation', {}).get(family, {})
        need(seed.get('reference_ids') and set(seed['reference_ids']) <= ids,
             'missing Earth-derived seed assignment')
        need(seed.get('exact_copy') is False and seed.get('transform') and seed.get('geography_binding'),
             'seed must be transformed for authored geography, not copied')
        need(seed.get('reuse_limits') and seed.get('selection_rationale'), 'seed diversity/reuse plan absent')
    usage = _earth_usage(row, refs, families, stage, asset)
    # The AFTER receipt is published after compute at its predeclared path. Its
    # hash cannot be known beforehand; bind the measured hash in COMPLETE below.
    proof_path = asset(row.get(phase), require_hash=(phase == 'before'))
    proof = json.loads(proof_path.read_text(encoding='utf-8-sig'))
    need(proof.get('stage') == stage and proof.get('phase') == phase, 'wrong comparison phase/stage')
    need(proof.get('command_sha256') == digest(command), 'comparison belongs to another command')
    need(proof.get('reference_set_sha256') == digest(refs), 'comparison uses another reference set')
    reuse = proof.get('reuse_assessment', {})
    need(reuse.get('ledger_sha256') == usage['ledger_sha256']
         and reuse.get('overlapping_uses') == usage['overlapping_uses']
         and isinstance(reuse.get('rationale'), str) and reuse['rationale'].strip(),
         'reuse assessment omits or misbinds measured geographic overlap')
    terrain = proof.get('terrain', [])
    need(terrain, 'comparison has no terrain identity')
    for member in terrain: asset(member)
    compared = {str(Path(p['path']).resolve()): p['sha256'] for p in terrain}
    if input_hashes is not None:
        need(phase == 'before' and project is not None, 'invalid input binding request')
        need(proof.get('input_hashes') == input_hashes, 'pre-comparison does not bind actual stage inputs')
        actual_inputs = {str((Path(project)/p).resolve()): h for p,h in input_hashes.items()}
        need(all(actual_inputs.get(p) == h for p,h in compared.items()), 'compared terrain is not a stage input')
    if outputs is not None:
        actual = {str(Path(p).resolve()): h for p, h in outputs.items()}
        need(proof.get('output_artifacts') == actual, 'final proof does not bind exact output artifacts')
        need(all(actual.get(p) == h for p,h in compared.items()), 'compared terrain is not an output artifact')
    for family, examples in refs.items():
        comparison = proof.get('comparisons', {}).get(family, {})
        need(set(comparison) == {r['id'] for r in examples}, 'incomplete family comparison')
        for identity, check in comparison.items():
            need(check.get('matched_physical_scale') is True and check.get('matched_effective_resolution') is True,
                 'unmatched comparison geometry/resolution')
            need(check.get('metrics') and check.get('topology') and check.get('visual_reviewed') is True,
                 'metrics, topology and visual inspection are all required')
            asset(check.get('comparison_image'))
            if phase == 'after':
                need(check.get('morphology_pass') is True, 'reference fidelity failed: ' + identity)
        if phase == 'after':
            novelty = proof.get('seed_transformation_checks', {}).get(family, {})
            need(novelty.get('passed') is True and novelty.get('method') and novelty.get('measurements')
                 and novelty.get('cross_region_repetition_checked') is True,
                 'missing measured exact-copy/repetition and transformation checks')
    return bound

def earth_reference_reuse(folder, before, after):
    record = json.loads((Path(folder)/'COMPLETE.json').read_text(encoding='utf-8-sig'))
    params = record.get('parameters', {})
    if params.get('earth_before') != before or params.get('earth_after') != after:
        raise ValueError('EARTH REFERENCE HOLD: missing or changed completed comparison binding; historical outputs need explicit requalification')



def validate_comparison_readback(report_path, task_path, phase):
    """Independent saved-receipt identity/coverage checks, not scientific approval."""
    report_path=Path(report_path);task_path=Path(task_path)
    rec=json.loads(report_path.read_text(encoding='utf-8'))
    task=json.loads(task_path.read_text(encoding='utf-8'))
    if (rec.get('schema')!='earth-comparison-readback-v2' or rec.get('phase')!=phase
        or rec.get('task_sha256')!=sha256_file(task_path)
        or rec.get('scope')!='discovery-readback-only' or rec.get('shaping_admitted') is not False):
        raise ValueError('comparison receipt identity/scope mismatch')
    expected=task['references']+([task['terrain'][phase]] if task['terrain'][phase] else [])
    if [r['source'] for r in rec['records']]!=expected or rec.get('calculation_completed') is not True:
        raise ValueError('comparison omitted or substituted source')
    source_paths={str(Path(r['path']).resolve()):r['sha256'] for r in expected}
    for r in expected:
        if r.get('class_inventory'):
            a=r['class_inventory'];source_paths[str(Path(a['path']).resolve())]=a['sha256']
    if rec.get('source_hashes')!=source_paths:
        raise ValueError('comparison source closure mismatch')
    for group in ('source_hashes','code_hashes'):
        if not rec.get(group):raise ValueError('empty comparison closure')
        for name,digest in rec[group].items():
            if sha256_file(name)!=digest:raise ValueError('stale comparison '+name)
    for row in rec['records']:
        if row['source']['format']=='cearoi_native_npy':
            inv=row['geometry']['class_inventory']
            if inv['core_cells']!=inv['eligible_core_cells'] or inv['core_cells']<16:
                raise ValueError('wrong or protected terrain in comparison core')
        geo=row['geometry'];m=row['metrics']
        if geo['support_km']!=[task['support_km']]*2 or geo['spacing_km']!=[task['spacing_km']]*2:
            raise ValueError('mismatched physical comparison support')
        if m['spacing_km']!=geo['spacing_km'] or m.get('morphology_accepted') is not False:
            raise ValueError('unqualified metrics or acceptance assertion')
    if task.get('render'):
        image=rec['comparison_image']
        if sha256_file(image['path'])!=image['sha256']:raise ValueError('changed comparison image')
    return rec


def execute_saved_comparisons(task_path, output, *, stop_after_before=False):
    """Resumable real comparator invocation; cannot execute a terrain producer.

    PENDING_COMPARISON is retained on interruption or failure. A ready comparison
    is not COMPLETE terrain and never creates terrain COMPLETE/ACCEPTANCE records.
    """
    import subprocess
    import sys
    import cearoi_provenance_v1 as PV
    task_path=Path(task_path).resolve(strict=True);output=Path(output).resolve()
    task=json.loads(task_path.read_text(encoding='utf-8'))
    if task.get('scope')!='discovery-readback-only' or task.get('schema')!='earth-saved-comparison-v2':
        raise ValueError('qualified shaping workflow remains held')
    tool=Path(__file__).with_name('c1_dem_anchors_v4.py')
    code={str(p.resolve()):sha256_file(p) for p in [tool,Path(__file__),*PV.local_imports(tool)]}
    identity={'task_path':str(task_path),'task_sha256':sha256_file(task_path),'code_hashes':code}
    pending=output/'PENDING_COMPARISON.json'
    if output.exists():
        if not pending.is_file() or json.loads(pending.read_text())!=identity:
            raise ValueError('retained work belongs to different command/input/code')
    else:
        output.mkdir()
        _atomic_write_json(pending,identity)
    for phase in ('before','after'):
        report=output/(phase+'.json')
        if report.exists():
            validate_comparison_readback(report,task_path,phase)
        else:
            command=[sys.executable,'-B',str(tool),'--comparison-task',str(task_path),
                     '--phase',phase,'--report',str(report)]
            result=subprocess.run(command,cwd=tool.parent)
            if result.returncode:
                raise RuntimeError('comparison failed; retained PENDING_COMPARISON, no terrain COMPLETE')
            validate_comparison_readback(report,task_path,phase)
        if phase=='before' and stop_after_before:
            return 'PENDING_COMPARISON'
    final=output/'COMPARISON_READBACK.json'
    receipt={'schema':'saved-comparison-cycle-v1','identity':identity,'status':'READY_FOR_REVIEW',
             'terrain_complete':False,'shaping_admitted':False,
             'reports':{p:sha256_file(output/(p+'.json')) for p in ('before','after')}}
    if final.exists():
        if json.loads(final.read_text())!=receipt:raise ValueError('changed saved comparison cycle')
    else:
        _atomic_write_json(final,receipt)
    return 'READY_FOR_REVIEW'
