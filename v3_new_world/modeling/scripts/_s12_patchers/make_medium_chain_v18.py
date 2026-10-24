"""Close held interiors, integrity and routing-QA source identities.

REUSE CHECK (19 October 2026): searched the code inventory, generation
registry, S13 plan/handoff and scripts for each producer's selected files and
the existing runner's predecessor checks. Closest assets are
c1_s12_medium_chain_v17.py (extended here), its three stage producers, and
s13_complete_v5.py (retained). This is the next version of the same runner;
it changes no terrain mathematics or scientific threshold.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v17.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v18.py"
EXPECTED = "efbe935b279df5bb72f57c8c2fc67cf062c65ae0f92dc628a038691fcb66d9a4"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v17 anchor count {body.count(old)} for {old[:70]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v17 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "c1_s12_medium_chain_v17.py — held fail-closed gate evidence from v16.",
        "c1_s12_medium_chain_v18.py — held post-plains source and predecessor closure from v17.")
    body = replace_once(body,
        "import argparse, ast, hashlib, importlib.metadata, json, os, subprocess, sys, time",
        "import argparse, ast, hashlib, importlib.metadata, json, os, subprocess, sys, time, zipfile")
    anchor = "def _signatures(name, slug, part, cmd, needs):"
    helpers = '''def _postplains_signatures(name, slug, part, cmd, needs):
    """Exact source-selected files for the audited whole-sheet stage branches."""
    versions = {"interiors": "l3_mountain_interiors_v11.py",
                "integrity": "l3_drainage_integrity_v6.py",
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
        unique_glob(partition, "*_partition.npz", f"{slug}_partition.npz")
        fjord = arg_path("--fjord-mask")
        if fjord is not None:
            add(fjord)
            with zipfile.ZipFile(fjord) as archive:
                if f"{slug}.npy" not in archive.namelist():
                    raise SystemExit(f"HOLD: fjord mask has no {slug} key")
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


''' + anchor
    body = replace_once(body, anchor, helpers)
    body = replace_once(body,
        '''    if name == "stageF":
        return _plains_signatures(slug, part, cmd, needs)
    if name != "fjord_regions":''',
        '''    if name == "stageF":
        return _plains_signatures(slug, part, cmd, needs)
    if name in ("interiors_a", "interiors_b", "interiors_b2"):
        return _postplains_signatures("interiors", slug, part, cmd, needs)
    if name in ("integrity_a", "integrity_b", "drainage_integrity"):
        return _postplains_signatures("integrity", slug, part, cmd, needs)
    if name == "routingQA":
        return _postplains_signatures("routingQA", slug, part, cmd, needs)
    if name != "fjord_regions":''')
    body = replace_once(body,
        '''"--field", FLD, "--out", out], needs=[Path(h).parent.as_posix()])''',
        '''"--field", FLD, "--out", out], needs=[Path(h).parent.as_posix(), FLD])''')
    body = replace_once(body,
        '''INTERIORS_COMMON + ["--interior-floor", "--pass-plains", "--out", IA], needs=[V17])''',
        '''INTERIORS_COMMON + ["--interior-floor", "--pass-plains", "--out", IA], needs=[V17, FLD])''')
    body = replace_once(body,
        '''["--basin-outlets", "--basin-report", BR, "--l8", L8, "--keep-endorheic", keep, "--out", P_], needs=[BR])''',
        '''["--basin-outlets", "--basin-report", BR, "--l8", L8, "--keep-endorheic", keep, "--out", P_],
             needs=[BR, Path(src).parent.as_posix(), FLD])''')
    body = replace_once(body,
        '''"--sinks", f"{INT}/{s}_integrity_sinks.npy", "--basins", f"{INT}/{s}_integrity_basins.npy", "--out", QA], needs=[INT])''',
        '''"--sinks", f"{INT}/{s}_integrity_sinks.npy", "--basins", f"{INT}/{s}_integrity_basins.npy", "--out", QA],
         needs=[INT, SG, FLD])''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v18 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v18 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
