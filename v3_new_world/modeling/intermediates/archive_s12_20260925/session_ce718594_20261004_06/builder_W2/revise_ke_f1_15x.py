"""R133 revision 4: re-render ONLY KE-F1 at the new fractional 1.5x factor, now that upsample() and the panel
resize in make_plate() support non-integer factors via a PIL fallback (guarded so every existing integer factor
takes the exact prior code path). Nothing else is touched -- not even KE-F2, which stays at its already-rendered
2x. Geometry (native bbox, inland extension) is unchanged from the previous round; only the upsample factor moves
from 1 to 1.5.
"""
import json
import time

import numpy as np

import ws_common as C
import make_marking_plates as MP

OUT = C.WS / "fjord_marking"
REG_PATH = OUT / "REGISTRY.json"

SID = "KE-F1"
GEOM = dict(y0=72, x0=2549, h=3763, w=1910, upsample=1.5, ext_km=4197.7)
META = dict(slug="kethara", region_gen="fjord_regions_20260927_v1_kethara", region_id=1,
            baseline_gen="drainage_integrity_20261001_r2_kethara",
            title="Kethara fjord district -- segment F1 of 2 (west)")


def main():
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    old_registry = json.loads(REG_PATH.read_text(encoding="utf-8"))

    cfg = dict(META)
    cfg.update(y0=GEOM["y0"], x0=GEOM["x0"], h=GEOM["h"], w=GEOM["w"], upsample=GEOM["upsample"])
    baseline_full_path = MP.RF / META["baseline_gen"] / f"{META['slug']}_elev_integrity.npy"
    cfg["land_full"] = np.load(baseline_full_path, mmap_mode="r")[::8, ::8] > 0.0
    cfg["baseline_sha"] = C.sha256_file(baseline_full_path)
    cfg["measure"] = measure

    t0 = time.time()
    canvas = MP.make_plate(cfg)
    out_path = OUT / f"PLATE_FJ_{SID}.png"
    canvas.save(out_path)
    dt = time.time() - t0
    sha = C.sha256_file(out_path)
    new_entry = dict(id=SID, file=out_path.name, sha256=sha, sheet=META["slug"], region=META["region_id"],
                      native_bbox=dict(y0=GEOM["y0"], x0=GEOM["x0"], h=GEOM["h"], w=GEOM["w"]),
                      upsample=GEOM["upsample"], px_per_cell=GEOM["upsample"],
                      baseline_generation=META["baseline_gen"], image_size=list(canvas.size),
                      inland_extension_km=GEOM["ext_km"], elapsed_s=round(dt, 1))
    print(SID, canvas.size, f"{dt:.1f}s", sha[:16], f"upsample={GEOM['upsample']}x")

    merged = [new_entry if e["id"] == SID else e for e in old_registry]
    REG_PATH.write_text(json.dumps(merged, indent=1), encoding="utf-8")
    import hashlib
    print("REGISTRY.json sha256", hashlib.sha256(REG_PATH.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
