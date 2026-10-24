"""Bind optional approved physical lake inputs in the held existing runner.

REUSE CHECK: c1_s12_medium_chain_v19 already binds the Stage F predecessor,
code and selected source files. Its Stage F signature is extended; no new
runner or launcher is introduced. The producer launch remains held.
"""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "c1_s12_medium_chain_v19.py"
TARGET = ROOT / "c1_s12_medium_chain_v20.py"
EXPECTED = "635d29e404c67b79cb9fa74b0598431d1e1d2cfc3f51ba947d9ad00b7f86bfa3"


def one(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: runner v19 anchor count {body.count(old)}: {old[:60]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v19 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = one(body, "c1_s12_medium_chain_v19.py — held fjord-mask shape guard from v18.",
        "c1_s12_medium_chain_v20.py — held approved physical-lake input binding from v19.\n"
        "REUSE CHECK: v19 runner and Stage F signature; same runner line, launch held.\n\n"
        "c1_s12_medium_chain_v19.py — held fjord-mask shape guard from v18.")
    body = one(body, '    """Exact external files of plains v10\'s current no-bands branch."""',
        '    """Exact external files of plains v11, including opt-in approved beds."""')
    body = one(body, 'if cmd[0] != "l3_plains_stage_v10.py" or os.environ.get("CEAROI_PROJECT"):',
        'if cmd[0] != "l3_plains_stage_v11.py" or os.environ.get("CEAROI_PROJECT"):')
    body = one(body, '    add(root / part / f"{slug}_elev_feathered.npy")\n    h13_arg =',
        '''    add(root / part / f"{slug}_elev_feathered.npy")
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
    h13_arg =''')
    body = one(body, '    ap.add_argument("--dry", action="store_true", help="print the commands, run nothing")',
        '    ap.add_argument("--dry", action="store_true", help="print the commands, run nothing")\n'
        '    ap.add_argument("--physical-lake-approval", default=None, help="approved sparse physical beds for Stage F")')
    body = one(body,
        '''    step("stageF", V17, "Stage F plains v10: source-aware floor when a registered carried field is supplied",
         ["l3_plains_stage_v10.py", "--slug", s, "--field", FLD, "--lem", SG, "--glacial", GLA] + A["plains"]["args"] +
         ["--out", V17], needs=[GLA, SG, FLD])''',
        '''    physical_args = (["--physical-lake-approval", str((PV.PROJECT / a.physical_lake_approval).resolve())]
                     if a.physical_lake_approval else [])
    step("stageF", V17, "Stage F plains v11: optional approved physical beds; upstream water must match",
         ["l3_plains_stage_v11.py", "--slug", s, "--field", FLD, "--lem", SG, "--glacial", GLA] + A["plains"]["args"] +
         physical_args + ["--out", V17], needs=[GLA, SG, FLD])''')
    if TARGET.exists() and sha256(TARGET.read_bytes()).hexdigest() not in {
            "becb41164a46592058fa4d181aed2fe0e8fa91d76222eb7404d2099527bd6c8a",
            "3811c6a5e80d6207061f1cd41a978c411d8d45cd2bf51faef0a9b60341985f78",
            "fb58d61b23af2c459bc6dd9f8d32bd5cd7d3c1d07446135d840e69c3708a969f"}:
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v20 already exists with unrecognized content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("runner v20 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
