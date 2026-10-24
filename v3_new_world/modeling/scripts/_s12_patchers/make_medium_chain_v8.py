"""Add the source-checked Stage C input inventory to the held medium chain.

REUSE CHECK (18 October 2026): searched the production scripts, code catalogue,
generation registry, S13 handoff and LP reuse audit by file-open and stage input
selection. Extend held chain v7 and its provenance/completion helpers. Stage C
v26, district loader v1, sheet geometry v2, rough-region/province helpers and
the existing stage-args file are the closest assets. This patch builds no new
runner and changes no producer mathematics. The generated v8 remains held.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v7.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v8.py"
EXPECTED = "b61c3adaa35ee28d356f7a8dd9efc6b683af940f3550540e0432b2c3865a6940"
PREVIOUS_TARGET = "2de4982e4c2e65b3b8ec3eb87aceb2c543b766fe03b8fd278ba1b622f799ebcf"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v7 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v7 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        'c1_s12_medium_chain_v7.py — held S13/Carrand command selection from v6.',
        'c1_s12_medium_chain_v8.py — held Stage C source-input closure from v7.')
    text = replace_once(text,
        'RUN_ENABLED = False  # S13/Carrand command selection is unqualified; no producer launch or reuse',
        'RUN_ENABLED = False  # Stage C input inventory is audit-only; no producer launch or reuse')
    text = replace_once(text,
        'import s13_complete_v2 as COMPLETE',
        'import s13_complete_v2 as COMPLETE\nimport cearoi_districts_loader_v1 as DL')
    anchor = 'def _signatures(name, slug, part, cmd, needs):'
    helper = '''def _flag_values(cmd, flag):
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


def _code_signatures(producer):
    files = [producer, *PV.local_imports(producer), Path(__file__),
             Path(COMPLETE.__file__), HERE / "c1_tracked_run_v2.py",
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


def _stage_c_signatures(slug, part, cmd, needs):
    """Exact external files for the audited default Stage C v26 command branch."""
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


''' + anchor
    text = replace_once(text, anchor, helper)
    text = replace_once(text,
        '''    if name != "fjord_regions":
        raise SystemExit(f"HOLD: {name} has no source-checked implicit-input contract")''',
        '''    if name == "stageC":
        return _stage_c_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":
        raise SystemExit(f"HOLD: {name} has no source-checked implicit-input contract")''')
    text = replace_once(text,
        '''    code_files = [producer, *PV.local_imports(producer), Path(__file__),
                  Path(COMPLETE.__file__), HERE / "c1_tracked_run_v2.py",
                  HERE / "cearoi_provenance_v1.py"]
    code = {PV.rel(p): PV.sha256(p) for p in code_files}
    versions = {pkg: importlib.metadata.version(pkg)
                for pkg in ("numpy", "scipy", "numba", "Pillow")}
    runtime = {"executable": str(Path(sys.executable).resolve()),
               "executable_sha256": PV.sha256(Path(sys.executable)),
               "python": sys.version, "packages": versions}
    inputs = {"command": _digest(cmd),
              "stage_args": PV.sha256(HERE / "s12_medium_stage_args_v1.json"),
              "runtime": _digest(runtime)}''',
        '''    code = _code_signatures(producer)
    inputs = _base_input_signatures(cmd)''')
    text = replace_once(text,
        '''        outputs = _outputs_from_provenance(out_dir, cmd)
        COMPLETE.write_complete''',
        '''        outputs = _outputs_from_provenance(out_dir, cmd)
        inputs_after, code_after = _signatures(name, s, part, cmd, needs)
        if inputs_after != inputs or code_after != code:
            raise SystemExit(f"STOPPED at {name}: inputs or code changed during producer execution")
        COMPLETE.write_complete''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") == text:
            pass
        elif sha256(TARGET.read_bytes()).hexdigest() == PREVIOUS_TARGET:
            TARGET.write_text(text, encoding="utf-8")
        else:
            raise SystemExit("REFUSED: v8 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v8 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
