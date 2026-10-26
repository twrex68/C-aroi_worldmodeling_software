"""Independent saved-plan and R04 ownership readback; no terrain writes."""
# REUSE CHECK: Stage D v54 make_tiles/pass_geometry are the exact current line;
# the earlier southwest plan checker and source extent record bind this one crop.
# This scratch diagnostic repeats ownership from the saved source, not production.
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import l3_mountain_lem_v54 as d

root = Path(__file__).resolve().parents[4]
source_dir = root / "v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_full_native_c34_lp"
plan_path = root / "v3_new_world/modeling/intermediates/rf1/_work_mountain_lem_20261025_lp_r04_completeplan_v54/r04_complete_group_tileplan_v54.json"
owner_base = root / "ChatGPT/world_model/evidence/LP_R04_20261025/r04_complete_group_owner_v54"
start = json.loads(owner_base.with_suffix(".start.json").read_text(encoding="utf-8"))
result = json.loads(owner_base.with_suffix(".result.json").read_text(encoding="utf-8"))
plan = json.loads(plan_path.read_text(encoding="utf-8"))
assert result["state"] == "WORKER_EXITED" and result["exit_code"] == 0
assert result["accounting"]["active_processes"] == 0
assert start["limits"]["memory_bytes"] == 17179869184
assert start["limits"]["wall_seconds"] == 900
assert plan["producer"] == "l3_mountain_lem_v54.py" and plan["slug"] == "lp"
assert Path(plan["field"]).resolve() == source_dir.resolve()
assert plan["sig_base"].startswith(str(source_dir.resolve()))
assert len(plan["tiles"]) == 22
assert [row["tile"] for row in plan["tiles"]] == list(range(22))
H, W = 2816, 2048
for row in plan["tiles"]:
    y0, y1, x0, x1 = row["bbox"]
    assert 0 <= y0 < y1 <= H and 0 <= x0 < x1 <= W
    assert 0 < row["own_px"] <= row["dep_px"] <= (y1-y0)*(x1-x0)
    assert len(row["h_dep"]) == len(row["h_bbox"]) == 64
with np.load(source_dir / "lp_uplift_field.npz", allow_pickle=False) as f:
    sw = np.s_[2560:5376, 2816:4864]
    u = f["u_shape"][sw]
    cls = f["source_cls"][sw]
    prot = f["protect"][sw]
    extra = f["lem_extra"][sw]
    pcol = f["pass_col"][sw]
    upl = f["upl_type"][sw]
    zs = f["z_start"][sw].astype(np.float32)
    table = json.loads((source_dir / "lp_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    zref = np.load(d.RF / part / "lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    zref = d.SOURCE.reference_from_field(f, sw, zref)
    nt = d.SGEO.sheet_geom("lp", *f["u_shape"].shape)
    dom = ~prot & (u > 0) & (np.isin(cls, d.DOMAIN_CLS) | extra)
    rows = [r for r in d.pass_geometry(cls, prot, pcol, zref, zs, nt, 2560, 2816) if not r["skip"]]
    rel = np.zeros((H, W), bool); crest = rel.copy(); spur = rel.copy()
    for r in rows:
        bs, cx, cr = r["bs"], r["cx"], r["crest"]
        rl = cx & ~cr
        rel[bs] |= rl; crest[bs] |= cr
        sp = r["spur"] & dom[bs] & ~spur[bs] & ~rel[bs]
        spur[bs] |= sp
        rm = r["rim"] & dom[bs] & ~spur[bs] & ~rel[bs] & ~crest[bs]
        rm &= upl[bs] == 0
        spur[bs] |= rm
    dom = (dom | rel) & ~crest & ~spur
    lab, tog, tiles = d.make_tiles(dom, H, W)
    assert len(tiles) == len(plan["tiles"])
    own = np.zeros((H, W), np.int16)
    for i, tile in enumerate(tiles):
        y0, y1, x0, x1 = tile["bbox"]
        row = plan["tiles"][i]
        assert row["bbox"] == tile["bbox"]
        pixels = (tog[lab[y0:y1, x0:x1]] == i) & (lab[y0:y1, x0:x1] > 0)
        assert int(pixels.sum()) == row["own_px"]
        own[y0:y1, x0:x1][pixels] += 1
    assert int(own.max()) == 1 and int(own.sum()) == int(dom.sum()) == 1804054
    core, n = ndimage.label((cls == 4) & (u > 0), np.ones((3, 3), bool))
    counts = np.bincount(core.ravel())
    match = {}
    for expected in (139984, 131745):
        labels = np.flatnonzero(counts == expected)
        assert len(labels) == 1, (expected, labels.tolist())
        mask = core == labels[0]
        ids = tog[lab[mask]]
        match[str(expected)] = {str(int(i)): int((ids == i).sum()) for i in np.unique(ids)}
    print(json.dumps(dict(plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
                          owner_seconds=result["elapsed_seconds"], peak_bytes=result["accounting"]["reported_peak_job_memory_bytes"],
                          tiles=len(tiles), own_cells=int(dom.sum()), pass_complexes=len(rows),
                          released_pass_cells=int(rel.sum()), held_pass_cells=int(crest.sum()),
                          r04_class4_ownership=match, edge_tiles=[i for i, t in enumerate(tiles)
                              if t["bbox"][0] == 0 or t["bbox"][1] == H or t["bbox"][2] == 0 or t["bbox"][3] == W]),
                     sort_keys=True))
