#!/usr/bin/env python3
"""
make_glacial_v3.py -- l3_glacial_v2 -> v3: THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 (agent_J, 2026-09-29), so Stage E
runs on Polnaria (the azeq sheet). No flag: every other sheet == v2 bit-exact.

v2 built the window's per-cell E4 frame (the D8 network, the local cell lengths of the trough widths and cirques, the
areas) and the mean steps from cearoi_native_geom_v1.NativeTransform (absent for Polnaria). v3: nt =
cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf); geom = nt.geom_grid(rows, cols) (the ten sheets: v2's
E5.geom_from_affine(nt.jacobian(), dlat, dlon, c0 + np.add.outer(cy * rows, cx * cols)), the same operations; Polnaria: the
azeq per-cell frame); nt.mean_step_km() as before.

    python make_glacial_v3.py [--src l3_glacial_v2.py] [--out l3_glacial_v3.py] [--check]
"""
from agentj_patchlib_v1 import SCRIPTS, run

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "l3_glacial_v3.py (2026-09-29, agent_J) -- v2 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's frame and\n"
            "the mean steps from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v2 bit-exact.\n\n")

REPL = [
    ("import cearoi_native_geom_v1 as G\n",
     "import cearoi_native_geom_v1 as G\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v3: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    ("    nt = G.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{slug}/candidate_transform.json\")\n"
     "    c0, cy, cx = nt.lat_affine()\n"
     "    WH, WW = nt.world_shape\n"
     "    lat = c0 + np.add.outer(cy * np.arange(y0w, y0w + H, dtype=np.float64), cx * np.arange(x0w, x0w + W, dtype=np.float64))\n"
     "    geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)\n"
     "    del lat\n",
     "    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v3: the adapter (the ten sheets: v2's NativeTransform arithmetic; Polnaria: azeq)\n"
     "    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))\n"),
]

if __name__ == "__main__":
    run(REPL, HEAD_OLD, HEAD_NEW, SCRIPTS / "l3_glacial_v2.py", SCRIPTS / "l3_glacial_v3.py",
        forbid=("NativeTransform.from_json", "lat_affine()", "geom_from_affine("))
