#!/usr/bin/env python3
"""
make_plates_sheet_build_v4.py -- plates_sheet_build_v3 -> v4: THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 (agent_J,
2026-09-29), so the sheet plates run on Polnaria (the azeq sheet). No flag: every other sheet == v3 bit-exact.

v3 took the mean cell step (the render light, the ETOPO references resampled to it, the crop sizes) and the river-profile
network's per-cell frame from cearoi_native_geom_v1.NativeTransform (absent for Polnaria). v4: nt =
cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf); step = mean(nt.mean_step_km()) (Polnaria: its radial km) and
geom = nt.geom_grid(rows, cols) (the ten sheets: v3's E5.geom_from_affine(nt.jacobian(), dlat, dlon, c0 + np.add.outer(...)),
the same operations; Polnaria: the azeq per-cell frame).

    python make_plates_sheet_build_v4.py [--src plates_sheet_build_v3.py] [--out plates_sheet_build_v4.py] [--check]
"""
from agentj_patchlib_v1 import SCRIPTS, run

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "plates_sheet_build_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the mean step\n"
            "and the profiles' frame from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v3 bit-exact.\n\n")

REPL = [
    ("import cearoi_native_geom_v1 as G\n",
     "import cearoi_native_geom_v1 as G\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    ("    nt = G.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{slug}/candidate_transform.json\")\n",
     "    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic; Polnaria: azeq)\n"),
    ("    c0, cyl, cxl = nt.lat_affine(); WH, WW = nt.world_shape\n"
     "    lat = c0 + np.add.outer(cyl * np.arange(y0w, y0w + H, dtype=np.float64), cxl * np.arange(x0w, x0w + W, dtype=np.float64))\n"
     "    geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)\n"
     "    del lat\n",
     "    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))     # v4: the adapter\n"),
]

if __name__ == "__main__":
    run(REPL, HEAD_OLD, HEAD_NEW, SCRIPTS / "plates_sheet_build_v3.py", SCRIPTS / "plates_sheet_build_v4.py",
        forbid=("NativeTransform.from_json", "lat_affine()", "geom_from_affine("))
