"""Bind verified native source and driver candidates in the held installed runner.

REUSE CHECK: searched code_inventory.csv, installed runner v3-v20, Stage C/D
input contracts, full-native rollout provenance and source-support v4-v7.
v20 already owns exact signatures, completion/readback and hold behavior;
extend its Stage C/D selectors instead of building a launcher. No terrain
launch is enabled. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v20.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v21.py"
EXPECTED = "fb58d61b23af2c459bc6dd9f8d32bd5cd7d3c1d07446135d840e69c3708a969f"

NATIVE_SIGNATURE = r'''
def _stage_c_native_signatures(slug, part, cmd, needs):
    """Close every selected saved source tile and original input by hash."""
    if cmd[0] != "l3_uplift_field_v27.py" or os.environ.get("CEAROI_PROJECT"):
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
    code = _code_signatures((HERE / cmd[0]).resolve())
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


'''


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v20 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "def _stage_c_signatures(slug, part, cmd, needs):",
                        NATIVE_SIGNATURE + "def _stage_c_signatures(slug, part, cmd, needs):")
    body = replace_once(body,
        '''    """Exact external files for the audited default Stage C v26 command branch."""
    if cmd[0] != "l3_uplift_field_v26.py" or os.environ.get("CEAROI_PROJECT"):''',
        '''    """Exact external files for the audited Stage C command branch."""
    if cmd[0] == "l3_uplift_field_v27.py":
        return _stage_c_native_signatures(slug, part, cmd, needs)
    if cmd[0] != "l3_uplift_field_v26.py" or os.environ.get("CEAROI_PROJECT"):''')
    body = replace_once(body,
        '''    """Exact external files of v44's fresh full-sheet branch."""
    if cmd[0] != "l3_mountain_lem_v44.py" or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: Stage D producer or data-root branch differs from audit")
    contract_path = HERE / "s13_stage_d_input_contract_v1.json"''',
        '''    """Exact external files of the selected fresh full-sheet driver branch."""
    if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py") or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: Stage D producer or data-root branch differs from audit")
    native_driver = cmd[0] == "l3_mountain_lem_v45.py"
    contract_path = HERE / ("s13_stage_d_input_contract_v2.json" if native_driver else "s13_stage_d_input_contract_v1.json")''')
    body = replace_once(body,
        '''    table = json.loads(table_path.read_text(encoding="utf-8"))
    selected_part = table["inputs"]["partition"]''',
        '''    table = json.loads(table_path.read_text(encoding="utf-8"))
    if native_driver:
        source_import = table.get("verified_native_import")
        if (not isinstance(source_import, dict)
                or source_import.get("terrain_complete") is not False
                or not set(contract["source_field_requirements"]).issubset(source_import.get("fields", {}))):
            raise SystemExit("HOLD: Stage D native field has incomplete source provenance")
    selected_part = table["inputs"]["partition"]''')
    body = replace_once(body,
        '    ap.add_argument("--physical-lake-approval", default=None, help="approved sparse physical beds for Stage F")',
        '    ap.add_argument("--physical-lake-approval", default=None, help="approved sparse physical beds for Stage F")\n    ap.add_argument("--verified-native-source", default=None, help="approved verified native Stage C source profile; runner remains held")')
    body = replace_once(body,
        '''    if fj:
        ext = ["--axis", "spine"] if s == "kal_torith" else ["--axis", "snap"]''',
        '''    if fj and not a.verified_native_source:
        ext = ["--axis", "spine"] if s == "kal_torith" else ["--axis", "snap"]''')
    body = replace_once(body,
        '''    step("stageC", FLD, "Stage C v26: S13 stamp-base-rise plus recorded arguments; source support remains opt-in and held",
         ["l3_uplift_field_v26.py", "--slug", s] + c_args + ["--out", FLD], needs=([FR] if fj else []))''',
        '''    if a.verified_native_source:
        if a.upstream_tag:
            raise SystemExit("HOLD: verified native source and upstream-tag cannot be combined")
        source_profile = (HERE / a.verified_native_source).resolve()
        part_arg = _one_flag(A["stageC"]["args"], "--part", True)
        step("stageC", FLD, "Stage C v27: exact verified native source import; no recomputation or terrain acceptance",
             ["l3_uplift_field_v27.py", "--slug", s, "--part", part_arg,
              "--verified-native-source", str(source_profile), "--out", FLD])
    else:
        step("stageC", FLD, "Stage C v26: S13 stamp-base-rise plus recorded arguments; source support remains opt-in and held",
             ["l3_uplift_field_v26.py", "--slug", s] + c_args + ["--out", FLD], needs=([FR] if fj else []))''')
    body = replace_once(body,
        '''    step("stageD", LEM, "Stage D v44: recorded arguments + texture-preserving fit (+ G5 fjord detail); source carry opt-in",
         ["l3_mountain_lem_v44.py", "--slug", s, "--field", FLD, "--out", LEM, "--work", f"{a.work}/{s}"] + d_args +''',
        '''    driver_name = "l3_mountain_lem_v45.py" if a.verified_native_source else "l3_mountain_lem_v44.py"
    step("stageD", LEM, "Stage D: recorded arguments with exact native class when selected; scientific gates remain held",
         [driver_name, "--slug", s, "--field", FLD, "--out", LEM, "--work", f"{a.work}/{s}"] + d_args +''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v21 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("runner v21 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
