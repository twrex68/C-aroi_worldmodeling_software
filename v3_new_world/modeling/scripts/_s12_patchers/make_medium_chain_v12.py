"""Bind the glacial default branch in the held installed medium chain.

REUSE CHECK (18 October 2026): searched the code inventory, registry, current
S13 handoff and LP reuse record. Extend c1_s12_medium_chain_v11.py; reuse
s13_complete_v2.py and cearoi_provenance_v1.py. The existing chain lacks
glacial v10's internal district, overlay and L8 selections. This is a
next-version patch, not another runner or a producer launch.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v11.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v12.py"
EXPECTED = "5c0a3f96d136f9f189d9c85576a627e53985998fb89d8d9f8f31436bce2a2300"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v11 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v11 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        "c1_s12_medium_chain_v11.py — held seam input closure from v10.",
        "c1_s12_medium_chain_v12.py — held glacial input closure from v11.")
    text = replace_once(text,
        "import cearoi_districts_loader_v1 as DL\n",
        "import cearoi_districts_loader_v1 as DL\nimport cearoi_districts_loader_v2 as DL2\n")
    text = replace_once(text,
        '''def _signatures(name, slug, part, cmd, needs):''',
        '''def _glacial_signatures(slug, part, cmd, needs):
    """Exact files of glacial v10's no-control, full-sheet branch."""
    if cmd[0] != "l3_glacial_v10.py" or os.environ.get("CEAROI_PROJECT"):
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


def _signatures(name, slug, part, cmd, needs):''')
    text = replace_once(text,
        '''    if name == "seam":
        return _seam_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''',
        '''    if name == "seam":
        return _seam_signatures(slug, part, cmd, needs)
    if name == "stageE":
        return _glacial_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''')
    text = replace_once(text,
        '''["l3_glacial_v10.py", "--slug", s, "--field", FLD, "--lem", SG] + A["glacial"]["args"] + ["--out", GLA], needs=[SG])''',
        '''["l3_glacial_v10.py", "--slug", s, "--field", FLD, "--lem", SG] + A["glacial"]["args"] + ["--out", GLA], needs=[SG, FLD])''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v12 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"v12 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
