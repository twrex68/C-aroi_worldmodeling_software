"""Bind seam calibration and its two accepted predecessors on the same chain.

REUSE CHECK (18 October 2026): searched the code inventory, generation
registry, S13 handoff, current chain and LP reuse record. Extend the held
c1_s12_medium_chain_v10.py. Reuse s13_complete_v2.py for exact predecessor
acceptance and cearoi_provenance_v1.py for identities. No existing contract
binds seam v7's Earth reference windows and optional pass-file selection.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v10.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v11.py"
EXPECTED = "69eb2cf125afa07831ede27ba03bc2e2b400a43e38b41c80c9f6f41876955fdc"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v10 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v10 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        "c1_s12_medium_chain_v10.py — held Stage D source-input closure from v9.",
        "c1_s12_medium_chain_v11.py — held seam input closure from v10.")
    text = replace_once(text,
        '''def _signatures(name, slug, part, cmd, needs):''',
        '''def _seam_signatures(slug, part, cmd, needs):
    """Exact files used by the full-sheet seam v7 calibration branch."""
    if cmd[0] != "l3_seam_grade_v7.py" or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: seam producer or data-root branch differs from audit")
    contract_path = HERE / "s13_seam_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: seam input contract status changed")
    for name, expected in contract["audited_selector_sha256"].items():
        if PV.sha256(HERE / name) != expected:
            raise SystemExit(f"HOLD: audited seam selector changed: {name}")
    if len(needs) != 2:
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


def _signatures(name, slug, part, cmd, needs):''')
    text = replace_once(text,
        '''    if name == "stageD":
        return _stage_d_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''',
        '''    if name == "stageD":
        return _stage_d_signatures(slug, part, cmd, needs)
    if name == "seam":
        return _seam_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''')
    text = replace_once(text,
        '''["--plateau-core-guard", "0.40", "--range-apron", "0.30", "--out", SG], needs=[LEM])''',
        '''["--plateau-core-guard", "0.40", "--range-apron", "0.30", "--out", SG], needs=[LEM, FLD])''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v11 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"v11 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
