"""R133 revision 5: authored-water (interior lake/channel) overlay, applied to all 14 plates.

The author's correction: "the LP crops dont show interior lakes." Root cause confirmed: the panel coloured water
only where elevation <= 0 (hypsometric_rgb's old `land = z > 0.0` gate), but LP's interior lakes sit ABOVE sea
level (R11/R12: lake surface = surrounding-land mean - 35 m, not 0). hypsometric_rgb and make_plate in
make_marking_plates.py were changed to also paint partition classes 2 (lake) and 3 (channel) as flat sea-blue,
hard mask, no blending -- see that file's own docstring updates for the exact diff. This script is what re-renders
every plate under that one shared change; geometry (native bbox, upsample, inland extensions, 1.5x KE-F1) is
carried forward unchanged from the current REGISTRY.json -- only the renderer changed, not any window.

Each sheet's partition generation came from that sheet's own rf1/fjord_regions_*/fjord_regions.json 'partition'
field (read-only):
  ela_tarem -> partition_20260925_v17e_ela_tarem
  lp        -> partition_20260924_v17d_lp
  kethara   -> partition_20260924_v17d_kethara
  kal_torith-> partition_20260924_v17d_kal_torith
  arisca_ulthwain -> partition_20260924_v17d_arisca_ulthwain
cls==2/3 = lake/channel confirmed against each sheet's own partition.json class_px counts before use (see the
coordinator report for the cross-check numbers).
"""
import json
import time

import numpy as np

import ws_common as C
import make_marking_plates as MP

OUT = C.WS / "fjord_marking"
REG_PATH = OUT / "REGISTRY.json"

REGION_GEN = {
    "ela_tarem": "fjord_regions_20261003_m1_ela_tarem",
    "lp": "fjord_regions_20260926_v2_lp",
    "kethara": "fjord_regions_20260927_v1_kethara",
    "kal_torith": "fjord_regions_20260927_v1_kal_torith",
    "arisca_ulthwain": "fjord_regions_20260927_v1_arisca_ulthwain",
}

TITLES = {
    "ET-F1": "Ela Tarëm fjord district -- segment F1 of 2 (north)",
    "ET-F2": "Ela Tarëm fjord district -- segment F2 of 2 (south)",
    "LP-F1": "Lishan-Palantine north-coast fjordland -- segment F1 of 5",
    "LP-F2": "Lishan-Palantine north-coast fjordland -- segment F2 of 5",
    "LP-F3": "Lishan-Palantine north-coast fjordland -- segment F3 of 5",
    "LP-F4": "Lishan-Palantine north-coast fjordland -- segment F4 of 5",
    "LP-F5": "Lishan-Palantine north-coast fjordland -- segment F5 of 5",
    "LP-F6": "Lishan-Palantine LP-3 extension -- segment F6 (single)",
    "KE-F1": "Kethara fjord district -- segment F1 of 2 (west)",
    "KE-F2": "Kethara fjord district -- segment F2 of 2 (east)",
    "KT-F1": "Kal Torith fjord district -- segment F1 (single)",
    "AU-F1": "Arisca-Ulthwain fjord district -- region 1 (AU-F1)",
    "AU-F2": "Arisca-Ulthwain fjord district -- region 2 (AU-F2)",
    "AU-F3": "Arisca-Ulthwain fjord district -- region 3 (AU-F3)",
}


def main():
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    old_registry = json.loads(REG_PATH.read_text(encoding="utf-8"))

    land_full_cache, sha_cache = {}, {}
    new_entries = []
    for old in old_registry:
        sid = old["id"]
        slug = old["sheet"]
        bbox = old["native_bbox"]
        cfg = dict(slug=slug, y0=bbox["y0"], x0=bbox["x0"], h=bbox["h"], w=bbox["w"], upsample=old["upsample"],
                   region_gen=REGION_GEN[slug], region_id=old["region"], baseline_gen=old["baseline_generation"],
                   title=TITLES[sid])

        if slug not in land_full_cache:
            baseline_full_path = MP.RF / old["baseline_generation"] / f"{slug}_elev_integrity.npy"
            land_full_cache[slug] = np.load(baseline_full_path, mmap_mode="r")[::8, ::8] > 0.0
            sha_cache[slug] = C.sha256_file(baseline_full_path)
        cfg["land_full"] = land_full_cache[slug]
        cfg["baseline_sha"] = sha_cache[slug]
        cfg["measure"] = measure

        t0 = time.time()
        canvas = MP.make_plate(cfg)  # mutates cfg in place: adds partition_gen, lake_channel_px
        out_path = OUT / f"PLATE_FJ_{sid}.png"
        canvas.save(out_path)
        dt = time.time() - t0
        sha = C.sha256_file(out_path)

        entry = dict(id=sid, file=out_path.name, sha256=sha, sheet=slug, region=old["region"],
                     native_bbox=bbox, upsample=old["upsample"], px_per_cell=old["upsample"],
                     baseline_generation=old["baseline_generation"], partition_generation=cfg["partition_gen"],
                     lake_channel_px=cfg["lake_channel_px"], image_size=list(canvas.size))
        if "inland_extension_km" in old:
            entry["inland_extension_km"] = old["inland_extension_km"]
        entry["elapsed_s"] = round(dt, 1)
        new_entries.append(entry)
        print(f"{sid:6s} {str(canvas.size):16s} {dt:5.1f}s lake_px={cfg['lake_channel_px']:>8d} {sha[:16]}")

    REG_PATH.write_text(json.dumps(new_entries, indent=1), encoding="utf-8")
    import hashlib
    print("DONE", len(new_entries), "plates")
    print("REGISTRY.json sha256", hashlib.sha256(REG_PATH.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
