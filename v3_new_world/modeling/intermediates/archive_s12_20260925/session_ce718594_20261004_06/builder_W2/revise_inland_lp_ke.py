"""R133 revision 3: extend the LP (F1-F6) and Kethara (F1-F2) marking plates landward, per the author's
"too zoomed in" correction. ET/KT/AU are left untouched -- this script never renders them and never imports
or edits anything in the shared renderer (make_marking_plates.make_plate and its helpers are called exactly as
they are, unmodified, so the previous round's layout fixes carry over unchanged).

Method (all [PROPOSED], see the delivery report for the full reasoning and the data the direction call was based
on):
  1. Landward direction determined from the baseline elevation data, not assumed: sampled land fraction in a
     300px-wide strip beyond each side of each region's bounding box. LP region 1 and Kethara region 1 both come
     out unambiguous (sea >99.8% to the north, land ~69-84% to the south within 300px; east/west are sea). LP
     region 2 (the LP-3 extension) has no adjacent sea within 300px on any side -- its nearest open sea is ~440 px
     away to the NE, through/near region 1's own coastline -- so it is treated as the same southward-interior
     system as region 1 rather than an independently-oriented feature.
  2. "The region band's own inland depth" is read as the per-segment MEDIAN column depth of the region mask
     (max-row minus min-row of the region==id pixels, per column, median over all columns in that segment's
     along-coast x-range) -- not the segment's own bounding-box depth, which is dominated by whichever single
     column has the deepest fjord finger and would roughly double or triple the plate on every segment. The
     along-coast x-ranges themselves (and their existing 30 km side padding) are untouched from the prior round.
  3. Extension = max(2.0 * median_depth_km, 500 km floor) measured from the region's own landward (south) edge
     in that segment; added rows are checked against the baseline for land fraction at the new edge (0.58-1.00
     across all eight plates -- the computed depth lands on real interior ground in every case, so the "cap where
     land ends + 60 km sea margin" rule was never actually triggered; no segment runs off the sheet either).
     The seaward (north) edge keeps the same 30 km context pad as before -- only the landward side moves.
  4. Resolution: 2x kept for seven of the eight plates (long side after upsample 2464-6284 px, under the raised
     6,400 px cap). KE-F1 alone cannot hold 2x at its computed depth (would be 7,526 px) -- a true 1.5x would need
     the shared `upsample()` helper to support a non-integer factor (its np.kron repeat count must be an int), which
     is a change to code every plate renders through. Per the coordinator's explicit instruction to stop and ask
     before touching shared code this round, KE-F1 is rendered at 1x instead (zero code change, fully supported
     already) and flagged, not hidden.
"""
import hashlib
import json
import time

import numpy as np

import ws_common as C
import make_marking_plates as MP  # reuse make_plate() and its helpers completely unmodified

OUT = C.WS / "fjord_marking"
REG_PATH = OUT / "REGISTRY.json"

PLAN = {
    "LP-F1": dict(y0=372, x0=72, h=1465, w=1826, upsample=2, ext_km=1289.3),
    "LP-F2": dict(y0=115, x0=1468, h=1830, w=2025, upsample=2, ext_km=1891.3),
    "LP-F3": dict(y0=83, x0=3063, h=3142, w=2025, upsample=2, ext_km=3526.5),
    "LP-F4": dict(y0=223, x0=4658, h=3046, w=2025, upsample=2, ext_km=3463.6),
    "LP-F5": dict(y0=83, x0=6253, h=2269, w=1826, upsample=2, ext_km=1841.9),
    "LP-F6": dict(y0=1925, x0=3669, h=1232, w=651, upsample=2, ext_km=1105.1),
    "KE-F1": dict(y0=72, x0=2549, h=3763, w=1910, upsample=1, ext_km=4197.7),  # cap-limited -- see docstring
    "KE-F2": dict(y0=175, x0=4243, h=3030, w=1911, upsample=2, ext_km=2933.8),
}

SEG_META = {
    "LP-F1": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine north-coast fjordland -- segment F1 of 5"),
    "LP-F2": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine north-coast fjordland -- segment F2 of 5"),
    "LP-F3": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine north-coast fjordland -- segment F3 of 5"),
    "LP-F4": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine north-coast fjordland -- segment F4 of 5"),
    "LP-F5": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine north-coast fjordland -- segment F5 of 5"),
    "LP-F6": dict(slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=2,
                  baseline_gen="drainage_integrity_20261001_c2_lp",
                  title="Lishan-Palantine LP-3 extension -- segment F6 (single)"),
    "KE-F1": dict(slug="kethara", region_gen="fjord_regions_20260927_v1_kethara", region_id=1,
                  baseline_gen="drainage_integrity_20261001_r2_kethara",
                  title="Kethara fjord district -- segment F1 of 2 (west)"),
    "KE-F2": dict(slug="kethara", region_gen="fjord_regions_20260927_v1_kethara", region_id=1,
                  baseline_gen="drainage_integrity_20261001_r2_kethara",
                  title="Kethara fjord district -- segment F2 of 2 (east)"),
}


def main():
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    old_registry = json.loads(REG_PATH.read_text(encoding="utf-8"))
    old_by_id = {e["id"]: e for e in old_registry}

    land_full_cache, sha_cache = {}, {}
    new_entries = {}
    for sid, geom in PLAN.items():
        meta = SEG_META[sid]
        slug = meta["slug"]
        cfg = dict(meta)
        cfg.update(y0=geom["y0"], x0=geom["x0"], h=geom["h"], w=geom["w"], upsample=geom["upsample"])

        if slug not in land_full_cache:
            baseline_full_path = MP.RF / meta["baseline_gen"] / f"{slug}_elev_integrity.npy"
            land_full_cache[slug] = np.load(baseline_full_path, mmap_mode="r")[::8, ::8] > 0.0
            sha_cache[slug] = C.sha256_file(baseline_full_path)
        cfg["land_full"] = land_full_cache[slug]
        cfg["baseline_sha"] = sha_cache[slug]
        cfg["measure"] = measure

        t0 = time.time()
        canvas = MP.make_plate(cfg)
        out_path = OUT / f"PLATE_FJ_{sid}.png"
        canvas.save(out_path)
        dt = time.time() - t0
        sha = C.sha256_file(out_path)
        long_side_native = max(geom["h"], geom["w"])
        over_cap = long_side_native * 2 > 6400  # true if 2x would have exceeded the raised cap
        new_entries[sid] = dict(id=sid, file=out_path.name, sha256=sha, sheet=slug, region=meta["region_id"],
                                 native_bbox=dict(y0=geom["y0"], x0=geom["x0"], h=geom["h"], w=geom["w"]),
                                 upsample=geom["upsample"], px_per_cell=geom["upsample"],
                                 baseline_generation=meta["baseline_gen"], image_size=list(canvas.size),
                                 inland_extension_km=geom["ext_km"], elapsed_s=round(dt, 1))
        flag = "  <-- 2x would exceed 6400px cap; rendered at 1x instead" if over_cap else ""
        print(sid, canvas.size, f"{dt:.1f}s", sha[:12], f"ext={geom['ext_km']}km", f"upsample={geom['upsample']}x", flag)

    # merge: replace the 8 revised entries, keep the other 6 (ET-F1/F2, KT-F1, AU-F1/F2/F3) byte-for-byte as-is
    merged = []
    for e in old_registry:
        if e["id"] in new_entries:
            merged.append(new_entries[e["id"]])
        else:
            merged.append(e)
    REG_PATH.write_text(json.dumps(merged, indent=1), encoding="utf-8")
    print("DONE", len(new_entries), "plates revised,", len(merged) - len(new_entries), "kept unchanged")
    print("REGISTRY.json sha256", hashlib.sha256(REG_PATH.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
