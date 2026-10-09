#!/usr/bin/env python3
"""
make_plates_review_v2.py -- plates_review_v1 -> v2: THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 (agent_J, 2026-09-29), so the
review plates run on Polnaria (the azeq sheet). No flag: every other sheet == v1 bit-exact.

v1 took each crop's native cell lengths (the native render, the row zoom to physical proportions, the ETOPO reference at
the crop's E-W cell) from a 1 x 1 E4 frame at the crop centre built on cearoi_native_geom_v1.NativeTransform (absent for
Polnaria). v2: g = cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf).geom_point(y, x) (the ten sheets: v1's
E5.geom_from_affine(nt.jacobian(), dlat, dlon, np.array([[c0 + cy * y + cx * x]])), the same operations; Polnaria: the azeq
frame at the crop centre -- its native y / x step lengths, <= 1.4% apart on land; the row zoom is v1's).

    python make_plates_review_v2.py [--src plates_review_v1.py] [--out plates_review_v2.py] [--check]
"""
from agentj_patchlib_v1 import SCRIPTS, run

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "plates_review_v2.py (2026-09-29, agent_J) -- v1 with the sheet geometry through cearoi_s12_sheet_geom_v1 (each crop's cell\n"
            "lengths from the adapter's point frame), so Polnaria (the azeq sheet) runs; the ten sheets == v1 bit-exact.\n\n")

REPL = [
    ("import cearoi_native_geom_v1 as G\n",
     "import cearoi_native_geom_v1 as G\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v2: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    ("    nt = G.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{a.slug}/candidate_transform.json\")\n"
     "    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape\n",
     "    nt = SGEO.sheet_geom(a.slug, *P[\"cls\"].shape)     # v2: the adapter (the ten sheets: v1's NativeTransform arithmetic; Polnaria: azeq)\n"),
    ("        lat = c0 + cy * (yy0 + y0w + zc.shape[0] / 2) + cx * (xx0 + x0w + zc.shape[1] / 2)\n"
     "        g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, np.array([[lat]]))\n",
     "        g = nt.geom_point(yy0 + y0w + zc.shape[0] / 2, xx0 + x0w + zc.shape[1] / 2)     # v2: the adapter's 1 x 1 frame at the crop centre\n"),
]

if __name__ == "__main__":
    run(REPL, HEAD_OLD, HEAD_NEW, SCRIPTS / "plates_review_v1.py", SCRIPTS / "plates_review_v2.py",
        forbid=("NativeTransform.from_json", "lat_affine()", "geom_from_affine("))
