"""S13 W2 -- control-contract completeness pass (plan r2 Sec4.2: 'geometry in physical coordinates with a
declared transform; sheet pixel coordinates are carried as a derived cache, not as the identity'). The builder's
working representation keeps native sheet cells primary (every geometric operation -- densify, rasterize, v7's
own --control contract -- is cell-based), but the TRANSFORM is exact and declared
(cearoi_s12_sheet_geom_v3.sheet_geom('ela_tarem'), affine, invertible to <1e-9 px per its own null proof), so every
feature gets its full lat/lon centreline/polygon added here as the physical-coordinate record a later local patch
would key off, alongside (not replacing) the native cells every current producer actually consumes.
"""
import json

import numpy as np

import ws_common as C

HERE = C.WS


def add_latlon_to_design(design, geom: C.ETGeom):
    design["geometry_transform"] = dict(
        module="cearoi_s12_sheet_geom_v3.sheet_geom('ela_tarem')", kind="affine", units="degrees (lat, lon)",
        note="exact, invertible affine map native(y,x)->latlon and back (<=1e-9 px round-trip per the module's own "
             "null proof); native cells are kept as the PRIMARY working coordinate here because every consuming "
             "producer (l3_glacial_v7.py's --control contract, the Stage C/D fields) is native-cell indexed, but "
             "every feature below also carries its lat/lon so a later local-resolution patch can re-key off the "
             "physical position per plan Sec4.2.")
    for feat in design["features"]:
        if "centreline_local" in feat:
            pts = feat["centreline_local"]
            ys = np.array([p["y"] for p in pts]); xs = np.array([p["x"] for p in pts])
            lat, lon = geom.latlon_local(ys, xs)
            feat["centreline_latlon"] = [dict(lat=round(float(a), 5), lon=round(float(b), 5)) for a, b in zip(lat, lon)]
        if "polygon_local" in feat and feat["polygon_local"]:
            pts = feat["polygon_local"]
            ys = np.array([p["y"] for p in pts]); xs = np.array([p["x"] for p in pts])
            lat, lon = geom.latlon_local(ys, xs)
            feat["polygon_latlon"] = [dict(lat=round(float(a), 5), lon=round(float(b), 5)) for a, b in zip(lat, lon)]
    return design


def main():
    geom = C.ETGeom()
    for lid in ("L1", "L2", "L3"):
        p = HERE / f"control_{lid}_full.json"
        design = json.loads(p.read_text(encoding="utf-8"))
        add_latlon_to_design(design, geom)
        p.write_text(json.dumps(design, indent=1), encoding="utf-8")
        print("enriched", lid)


if __name__ == "__main__":
    main()
