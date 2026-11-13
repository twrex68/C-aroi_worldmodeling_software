"""D3 decision facts, read-only (Claude advisory, 12 November 2026).

Reads the accepted LP sheet candidate (F80, drainage_integrity_20261001_c2_lp), the LP district
raster v9 and the LP sheet geometry. Writes per-class facts and image crops to --out.
Nothing in the project is modified.

Usage: python d3_facts_v1.py --root <project root> --work <fresh dir> --out <fresh dir>
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np

CLASS_NAMES = {
    "D01": "alpine/branching massif", "D02": "collision front and hinterland",
    "D05": "rounded dissected uplands", "D06": "fault-block basin and range",
    "D07": "rift corridor", "D08": "plateau/escarpment country", "D09": "quiet veined plain",
    "D11": "mountain-front piedmont", "D13": "lake-rich lowland", "D15": "fjord coast",
    "D16": "rocky coastal mosaic", "D17": "river-mouth/lake-margin lowland",
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for d in (a.work, a.out):
        os.makedirs(d, exist_ok=False)
    root = a.root
    sys.path.insert(0, os.path.join(root, "v3_new_world", "modeling", "scripts"))
    import cearoi_s12_sheet_geom_v3 as G

    rf1 = os.path.join(root, "v3_new_world", "modeling", "intermediates", "rf1")
    elev_p = os.path.join(rf1, "drainage_integrity_20261001_c2_lp", "lp_elev_integrity.npy")
    dist_p = os.path.join(rf1, "districts_20260920_v9", "lp_districts.npz")
    djson_p = os.path.join(rf1, "districts_20260920_v9", "lp_districts.json")
    man_p = os.path.join(root, "ChatGPT", "world_model", "profiles", "lp_production_manifest_v6.json")

    elev = np.load(elev_p, mmap_mode="r")
    H, W = elev.shape
    z = np.load(dist_p)
    inst = z["instance"]
    lat_blk = z["lat_blk"]
    area_blk = z["area_blk_km2"]
    dj = json.load(open(djson_p, encoding="utf-8-sig"))
    bp = int(dj["block_px"])
    man = json.load(open(man_p, encoding="utf-8-sig"))
    man_area = {d["id"]: d["legacy_area_km2"] for d in man["districts"]}
    man_bank = {d["id"]: d.get("bank_ids", []) for d in man["districts"]}
    man_bind = {d["id"]: d.get("subclass_status") for d in man["districts"]}

    g = G.sheet_geom("lp")
    assert g.frame_shape == (H, W), (g.frame_shape, (H, W))

    # Independent check of the block mapping: geometry latitude at block centres vs saved lat_blk.
    by, bx = np.mgrid[0:inst.shape[0], 0:inst.shape[1]]
    cy = np.clip(by * bp + bp // 2, 0, H - 1).ravel()
    cx = np.clip(bx * bp + bp // 2, 0, W - 1).ravel()
    glat, _ = g.latlon(cy, cx)
    lat_err = float(np.nanmax(np.abs(np.asarray(glat).reshape(inst.shape) - lat_blk)))

    # Instance id -> JSON record, verified by block count.
    recs = {}
    # Raster instance k is JSON instance k (1-based order); verified by block count below.
    for k, r in enumerate(dj["instances"], 1):
        recs[k] = r
    mismatches = []
    for iid in np.unique(inst):
        if iid == 0:
            continue
        r = recs.get(int(iid))
        nb = int((inst == iid).sum())
        if r is None or int(r["geometry"]["n_blocks"]) != nb:
            mismatches.append({"raster_id": int(iid), "blocks": nb,
                               "json_blocks": None if r is None else r["geometry"]["n_blocks"]})

    # Native spacing per block row (km), from the geometry.
    step_rows = {}
    def step(yb, xb):
        key = (yb, xb)
        if key not in step_rows:
            sy, sx = g.step_at(min(yb * bp + bp // 2, H - 1), min(xb * bp + bp // 2, W - 1))
            step_rows[key] = (float(sy), float(sx))
        return step_rows[key]

    classes = {}
    for iid in np.unique(inst):
        if iid == 0 or int(iid) not in recs:
            continue
        r = recs[int(iid)]
        c = r["class_id"]
        did = r["district_instance_id"]
        blocks = np.argwhere(inst == iid)
        classes.setdefault(c, []).append({
            "id": did, "raster_id": int(iid), "blocks": blocks,
            "area_blk_km2": float(area_blk[inst == iid].sum()),
            "legacy_area_km2": man_area.get(did), "bank_ids": man_bank.get(did),
            "subclass_status": man_bind.get(did)})

    facts = {"inputs": {
        "parent_heights": {"path": os.path.relpath(elev_p, root), "sha256": sha(elev_p), "shape": [H, W]},
        "district_raster": {"path": os.path.relpath(dist_p, root), "sha256": sha(dist_p)},
        "district_json": {"path": os.path.relpath(djson_p, root), "sha256": sha(djson_p)},
        "manifest": {"path": os.path.relpath(man_p, root), "sha256": sha(man_p)}},
        "checks": {"block_lat_max_abs_err_deg": lat_err, "instance_json_mismatches": mismatches},
        "classes": {}}

    crops = {}
    for c in sorted(classes):
        ilist = classes[c]
        vals, slopes = [], []
        for it in ilist:
            for (yb, xb) in it["blocks"]:
                y0, x0 = yb * bp, xb * bp
                tile = np.asarray(elev[y0:y0 + bp, x0:x0 + bp], dtype=np.float64)
                if tile.size == 0:
                    continue
                sy, sx = step(int(yb), int(xb))
                gy, gx = np.gradient(tile, sy * 1000.0, sx * 1000.0)
                s = np.degrees(np.arctan(np.hypot(gy, gx)))
                land = tile > 0.0
                vals.append(tile[land])
                slopes.append(s[land])
        v = np.concatenate(vals) if vals else np.array([np.nan])
        s = np.concatenate(slopes) if slopes else np.array([np.nan])
        rep = max(ilist, key=lambda t: len(t["blocks"]))
        b = rep["blocks"]
        yb0, xb0 = b.min(0)
        yb1, xb1 = b.max(0) + 1
        # Interior block: the instance block farthest from any non-instance block.
        from scipy.ndimage import distance_transform_edt
        m = np.zeros(inst.shape, bool)
        m[inst == rep["raster_id"]] = True
        dt = distance_transform_edt(m)
        iy, ix = np.unravel_index(int(np.argmax(dt)), dt.shape)
        ccy, ccx = iy * bp + bp // 2, ix * bp + bp // 2
        sy, sx = step(int(iy), int(ix))
        # 52 km window at native cells around the interior point (same extent as the Earth windows).
        hy, hx = int(round(26.0 / sy)), int(round(26.0 / sx))
        win = np.asarray(elev[max(ccy - hy, 0):ccy + hy, max(ccx - hx, 0):ccx + hx], dtype=np.float32)
        # Context window: instance bbox with a 25 percent margin, in pixels.
        my, mx = max(1, (yb1 - yb0) // 4), max(1, (xb1 - xb0) // 4)
        py0, py1 = max(0, (yb0 - my) * bp), min(H, (yb1 + my) * bp)
        px0, px1 = max(0, (xb0 - mx) * bp), min(W, (xb1 + mx) * bp)
        stride = max(1, int(np.ceil(max(py1 - py0, px1 - px0) / 700.0)))
        ctx = np.asarray(elev[py0:py1:stride, px0:px1:stride], dtype=np.float32)
        ctx_mask = np.kron(m[(py0 // bp):((py1 + bp - 1) // bp), (px0 // bp):((px1 + bp - 1) // bp)],
                           np.ones((bp, bp), bool))
        oy, ox = py0 - (py0 // bp) * bp, px0 - (px0 // bp) * bp
        ctx_mask = ctx_mask[oy:oy + (py1 - py0):stride, ox:ox + (px1 - px0):stride][:ctx.shape[0], :ctx.shape[1]]
        lat, lon = g.latlon(np.array([ccy]), np.array([ccx]))
        crops[c + "_ctx"] = ctx
        crops[c + "_ctxmask"] = ctx_mask
        crops[c + "_win52"] = win
        facts["classes"][c] = {
            "name": CLASS_NAMES.get(c, c),
            "instances": len(ilist),
            "instance_ids": sorted(t["id"] for t in ilist),
            "legacy_area_km2_sum": float(sum(t["legacy_area_km2"] or 0.0 for t in ilist)),
            "block_area_km2_sum": float(sum(t["area_blk_km2"] for t in ilist)),
            "bank_bound_instances": sorted(t["id"] for t in ilist if t["bank_ids"]),
            "needs_binding_instances": int(sum(1 for t in ilist if t["subclass_status"] == "needs_binding")),
            "parent_land_elev_m": {"p5": float(np.nanpercentile(v, 5)), "p50": float(np.nanpercentile(v, 50)),
                                   "p95": float(np.nanpercentile(v, 95))},
            "parent_slope_deg_native": {"p50": float(np.nanpercentile(s, 50)), "p90": float(np.nanpercentile(s, 90))},
            "representative": {"id": rep["id"], "blocks": int(len(b)), "interior_px": [int(ccy), int(ccx)],
                               "interior_lat_lon": [float(lat[0]), float(lon[0])],
                               "native_step_km": [sy, sx], "win52_shape": list(win.shape),
                               "ctx_px": [int(py0), int(py1), int(px0), int(px1)], "ctx_stride": stride},
        }
    # Overview: downsampled parent and class raster.
    ov_stride = 12
    crops["overview_elev"] = np.asarray(elev[::ov_stride, ::ov_stride], dtype=np.float32)
    cls_codes = {c: i + 1 for i, c in enumerate(sorted(classes))}
    cls_blk = np.zeros(inst.shape, np.uint8)
    for c, ilist in classes.items():
        for it in ilist:
            cls_blk[inst == it["raster_id"]] = cls_codes[c]
    crops["overview_class_blk"] = cls_blk
    facts["overview"] = {"stride": ov_stride, "class_codes": cls_codes}
    np.savez_compressed(os.path.join(a.out, "crops.npz"), **crops)
    with open(os.path.join(a.out, "FACTS.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=2)
        f.write("\n")
    print("ok", lat_err, len(mismatches))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        out = sys.argv[sys.argv.index("--out") + 1]
        if os.path.isdir(out):
            with open(os.path.join(out, "ERROR.txt"), "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        raise
