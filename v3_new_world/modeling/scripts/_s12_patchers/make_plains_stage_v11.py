"""Add approved physical lake-bed overlay to the installed plains stage.

REUSE CHECK: l3_plains_stage_v10 already writes the depth render field and
preserves selected water; l3_source_support_v2 reads approved sparse beds.
The existing Stage F is extended with an optional input, without a new
lake-bed generator. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "l3_plains_stage_v10.py"
TARGET = ROOT / "l3_plains_stage_v11.py"
EXPECTED = "83cc6e57eade3e6b1af2a551a4f676b641dd3d4a53b79c2a183d249b0c5c7053"


def one(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: plains v10 anchor count {body.count(old)}: {old[:60]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: plains v10 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = one(body, "l3_plains_stage_v10.py -- v9 with optional registered source carry from Stage C.",
        "l3_plains_stage_v11.py -- v10 plus opt-in approved physical lake beds.\n"
        "REUSE CHECK: v10 depth field and l3_source_support_v2 exact bed reader;\n"
        "same Stage F line, see CODE_INTEGRATION_RECORD_2026-10-19.md.\n"
        "With the approval flag absent, the terrain and depth numerical path is v10.\n\n"
        "l3_plains_stage_v10.py -- v9 with optional registered source carry from Stage C.")
    body = one(body, "import l3_source_support_v1 as SOURCE", "import l3_source_support_v2 as SOURCE")
    body = one(body, '    ap.add_argument("--plain-destripe", nargs="?", const="", default=None,',
        '    ap.add_argument("--physical-lake-approval", default=None,\n'
        '                    help="opt-in approved sparse physical beds; requires final water levels to match")\n'
        '    ap.add_argument("--plain-destripe", nargs="?", const="", default=None,')
    body = one(body,
        '    rep["lake_beds"] = dict(bodies=n_lakes, kinds=kinds, max_depth_m=round(float(lb.max()), 1))',
        '''    rep["lake_beds"] = dict(bodies=n_lakes, kinds=kinds, max_depth_m=round(float(lb.max()), 1))
    physical_lakes = None
    if a.physical_lake_approval is not None:
        approval = Path(a.physical_lake_approval).resolve()
        rows = SOURCE.approved_lake_cells(approval, PROJECT, (Hf, Wf))
        physical_lakes = SOURCE.align_approved_lakes(rows, z, cls, lake_id, (y0w, x0w))
        lb.flat[physical_lakes["flat_index"]] = physical_lakes["depth_m"].astype(lb.dtype)
        rep["lake_beds"]["max_depth_m"] = round(float(lb.max()), 1)
        rep["physical_lake_beds"] = dict(approval_sha256=SOURCE._identity(approval),
            feature_ids=[int(row["code"]) for row in rows],
            cells=int(physical_lakes["flat_index"].size),
            payload_sha256=[row["payload_sha256"] for row in rows],
            exact_water_levels=True, independent_feature_ids=True)''')
    body = one(body,
        '    np.save(out / f"{slug}_lake_bed.npy", lb)',
        '''    np.save(out / f"{slug}_lake_bed.npy", lb)
    if physical_lakes is not None:
        np.savez_compressed(out / f"{slug}_physical_lake_beds.npz", **physical_lakes)''')
    if TARGET.exists() and sha256(TARGET.read_bytes()).hexdigest() not in {
            "a3da8d9c3e195046fec18b0e77a0f6ffda362ddff77f1132367c3d876eccfddc",
            "37dc2db137b71188d6a57d3324cf0a4f70bede4f7850ca651ff825c6d8980d29"}:
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: plains v11 already exists with unrecognized content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("plains v11 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
