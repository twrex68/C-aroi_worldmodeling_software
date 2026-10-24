"""Bind plains v10's selected inputs on the held installed chain.

REUSE CHECK (18 October 2026): searched the code inventory, registry, S13
handoff and LP reuse record. Extend c1_s12_medium_chain_v12.py; reuse the
current completion/provenance and district-loader contracts. The plains
producer still selects v13, pre-fit, rift and L8 files internally, so the
existing declared command paths are not a closed dependency inventory.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v12.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v13.py"
EXPECTED = "3429f36f3bae750382b6c75eb9ce95f3b4b0faba8e2e2873bc01f9e4b3881afd"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v12 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v12 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        "c1_s12_medium_chain_v12.py — held glacial input closure from v11.",
        "c1_s12_medium_chain_v13.py — held plains input closure from v12.")
    text = replace_once(text,
        "import cearoi_districts_loader_v2 as DL2\n",
        "import cearoi_districts_loader_v2 as DL2\nimport cearoi_sheet_geom_v2 as SG2\n")
    text = replace_once(text,
        '''def _signatures(name, slug, part, cmd, needs):''',
        '''def _plains_signatures(slug, part, cmd, needs):
    """Exact external files of plains v10's current no-bands branch."""
    if cmd[0] != "l3_plains_stage_v10.py" or os.environ.get("CEAROI_PROJECT"):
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


def _signatures(name, slug, part, cmd, needs):''')
    text = replace_once(text,
        '''    if name == "stageE":
        return _glacial_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''',
        '''    if name == "stageE":
        return _glacial_signatures(slug, part, cmd, needs)
    if name == "stageF":
        return _plains_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''')
    text = replace_once(text,
        '''["--out", V17], needs=[GLA])''',
        '''["--out", V17], needs=[GLA, SG, FLD])''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v13 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"v13 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
