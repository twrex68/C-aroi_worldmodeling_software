#!/usr/bin/env python3
"""
make_drainage_integrity_v4.py -- l3_drainage_integrity_v3 -> v4: THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 (agent_J,
2026-09-29), so the integrity pass runs on Polnaria (the azeq sheet). No flag: every other sheet == v3 bit-exact.

v3 took (1) the window's per-cell E4 frame (areas, step lengths) and (2) the flood kernel's step-length vector (J, the world
pixel km, the latitude affine, the origin: the numba _step_m evaluates the latitude per cell) from
cearoi_native_geom_v1.NativeTransform (absent for Polnaria). v4: nt = cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf);
the frame = nt.geom_grid(rows, cols) (the ten sheets: v3's E5.geom_from_affine(J, geo[4], geo[5], c0 + np.add.outer(...)),
the same operations); the kernel vector = nt.kernel_params(y0w, x0w) (the ten sheets: v3's 11 values + a 12th, the mode 0,
which the kernel reads only to branch -- v3's arithmetic unchanged; Polnaria: (cx, cy, px/deg, radial km, .., y0w, x0w, 1)
and _step_m's azeq branch: the step's radial and tangential components at the cell, |.| = radial km x hypot(radial,
sinc(colat) x tangential), the frame of l3_detail_sheets_v1.geom_from_azeq).

    python make_drainage_integrity_v4.py [--src l3_drainage_integrity_v3.py] [--out l3_drainage_integrity_v4.py] [--check]
"""
from agentj_patchlib_v1 import SCRIPTS, run

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "l3_drainage_integrity_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's\n"
            "frame and the flood kernel's step vector from the adapter; the kernel gains an azeq branch), so Polnaria (the azeq sheet)\n"
            "runs; the ten sheets == v3 bit-exact.\n\n")

REPL = [
    ("import cearoi_native_geom_v1 as G\n",
     "import cearoi_native_geom_v1 as G\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    ("    col_y = (ns J00, ew J10), col_x = (ns J01, ew J11), ew = ew_eq cos(lat), lat affine in the SHEET indices.\"\"\"\n"
     "    J00, J01, J10, J11, ns, ew_eq, c0, cyl, cxl, y0w, x0w = geo[0], geo[1], geo[2], geo[3], geo[4], geo[5], geo[6], geo[7], geo[8], geo[9], geo[10]\n",
     "    col_y = (ns J00, ew J10), col_x = (ns J01, ew J11), ew = ew_eq cos(lat), lat affine in the SHEET indices.\n"
     "    v4: geo[11] = the frame mode -- 0 the affine frame above (v3's arithmetic, unchanged); 1 the azeq sheet (Polnaria):\n"
     "    geo = (cx, cy, px per deg colat, radial km, 0 x 5, y0w, x0w, 1); the step's radial / tangential components at the cell\n"
     "    (the frame of l3_detail_sheets_v1.geom_from_azeq), tangential x sin(c)/c.\"\"\"\n"
     "    if geo.shape[0] > 11 and geo[11] == 1.0:\n"
     "        py = (y + geo[9]) - geo[1]\n"
     "        px = (x + geo[10]) - geo[0]\n"
     "        r = max(np.sqrt(py * py + px * px), 1e-9)\n"
     "        uy = py / r\n"
     "        ux = px / r\n"
     "        c = np.radians(r / geo[2])\n"
     "        s = np.sin(c) / c if c > 1e-12 else 1.0\n"
     "        rc = dyi * uy + dxi * ux\n"
     "        tc = s * (dxi * uy - dyi * ux)\n"
     "        return geo[3] * np.sqrt(rc * rc + tc * tc) * 1000.0\n"
     "    J00, J01, J10, J11, ns, ew_eq, c0, cyl, cxl, y0w, x0w = geo[0], geo[1], geo[2], geo[3], geo[4], geo[5], geo[6], geo[7], geo[8], geo[9], geo[10]\n"),
    ("    nt = G.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{a.slug}/candidate_transform.json\")\n"
     "    c0, cyl, cxl = nt.lat_affine()\n"
     "    WH, WW = nt.world_shape\n"
     "    J = nt.jacobian()\n"
     "    geo = np.array([J[0, 0], J[0, 1], J[1, 0], J[1, 1], (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG,\n"
     "                    c0, cyl, cxl, float(y0w), float(x0w)], np.float64)\n"
     "    lat = c0 + np.add.outer(cyl * np.arange(y0w, y0w + H, dtype=np.float64), cxl * np.arange(x0w, x0w + W, dtype=np.float64))\n"
     "    geom = E5.geom_from_affine(J, geo[4], geo[5], lat)\n"
     "    del lat\n",
     "    nt = SGEO.sheet_geom(a.slug, Hf, Wf)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic; Polnaria: azeq)\n"
     "    geo = nt.kernel_params(y0w, x0w)         # v4: the ten sheets: v3's 11 values + the mode 0; azeq: its parameters + the mode 1\n"
     "    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))\n"),
]

if __name__ == "__main__":
    run(REPL, HEAD_OLD, HEAD_NEW, SCRIPTS / "l3_drainage_integrity_v3.py", SCRIPTS / "l3_drainage_integrity_v4.py",
        forbid=("NativeTransform.from_json", "lat_affine()", "geom_from_affine("))
