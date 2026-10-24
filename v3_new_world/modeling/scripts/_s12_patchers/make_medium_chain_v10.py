"""Bind Stage D's selected files in the same held parameterized chain.

REUSE CHECK (18 October 2026): code inventory, generation registry, current
S13 handoff and LP reuse record were searched for the mountain driver input
contract. Closest assets are c1_s12_medium_chain_v9.py (extend in place),
s13_complete_v2.py (reuse exact accepted dependency checks), and
cearoi_provenance_v1.py (reuse recursive code closure and hashing). None
expresses the v44 driver's internally selected partition, anchors and
geometry inputs, so this version binds those files without a new runner.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v9.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v10.py"
EXPECTED = "42c15ae66063be81283d9a7c1e93fd0ebbf87c269302a5b112895b724e697e62"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v9 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v9 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        "c1_s12_medium_chain_v9.py — held exact predecessor reuse from v8.",
        "c1_s12_medium_chain_v10.py — held Stage D source-input closure from v9.")
    text = replace_once(text,
        '''def _signatures(name, slug, part, cmd, needs):''',
        '''def _stage_d_signatures(slug, part, cmd, needs):
    """Exact external files of v44's fresh full-sheet branch."""
    if cmd[0] != "l3_mountain_lem_v44.py" or os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: Stage D producer or data-root branch differs from audit")
    contract_path = HERE / "s13_stage_d_input_contract_v1.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    if contract.get("status") != "AUDIT_ONLY":
        raise SystemExit("HOLD: Stage D input contract status changed")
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


def _signatures(name, slug, part, cmd, needs):''')
    text = replace_once(text,
        '''    if name == "stageC":
        return _stage_c_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''',
        '''    if name == "stageC":
        return _stage_c_signatures(slug, part, cmd, needs)
    if name == "stageD":
        return _stage_d_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v10 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"v10 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
