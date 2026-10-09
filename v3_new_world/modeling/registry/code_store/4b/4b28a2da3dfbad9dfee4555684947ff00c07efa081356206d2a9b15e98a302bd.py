#!/usr/bin/env python3
"""make_hill_cap_check_v5.py -- hill_cap_check_v5 = v4 + (1) the adapter v2 import (cearoi_s12_sheet_geom_v2: v1's dispatch
and classes for the eleven sheets; LatLonSheet for a world-island frame without a refit record), (2) phys(): a latlon frame
takes v4's local-step resample (render_phys reads the refit record directly; with the Stage H data generation
rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json present the slug is an AffineSheet and v4's path serves it),
(3) a sheet with NO hill cells in the Stage D domain (the world islands: every island cell is a type-4 upland or a held
plain) writes its report with the measure marked vacuous instead of raising on the mean of an empty crop (Agent K,
2026-10-01). Every v4 sheet == v4.
    python make_hill_cap_check_v5.py --src _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py --out _s12_patchers/scratch_2026-09-26/hill_cap_check_v5.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""hill_cap_check_v4.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""hill_cap_check_v5.py (2026-10-01, agent_K; Stage H): v4 with the adapter v2 (a world-island frame runs: a latlon\n'
            'frame takes the local-step resample) and a sheet without hill cells reported as vacuous; every v4 sheet == v4.\n\n'
            'hill_cap_check_v4.py (2026-09-29, agent_J)')
REPL = [
    ("import cearoi_s12_sheet_geom_v1 as SGEO  # noqa: E402  (v4: the sheet geometry adapter)\n",
     "import cearoi_s12_sheet_geom_v2 as SGEO  # noqa: E402  (v5: the adapter v2 -- v1's dispatch and classes for the eleven sheets)\n"),
    ('    g = SGEO.sheet_geom(slug)\n    if g.kind == "affine":\n        return phys_v3(zn, water, slug, y0, x0, kmpx)\n',
     '    g = SGEO.sheet_geom(slug)\n'
     '    if g.kind == "affine" and getattr(g, "frame_kind", None) != "latlon":     # v5: a latlon frame (no refit record) resamples below\n'
     '        return phys_v3(zn, water, slug, y0, x0, kmpx)\n'),
    ("    cy, cx = int(ys.mean()), int(xs.mean())\n",
     "    if ys.size == 0:     # v5: no hill cells (cls 6) in the domain: the D27 / D28 measure is vacuous; no render\n"
     "        r[\"render\"] = \"none: no hill cells (class 6) in the Stage D domain -- the measure is vacuous (v5)\"\n"
     "        (out / \"hill_cap_check.json\").write_text(json.dumps(r, indent=1), encoding=\"utf-8\")\n"
     "        print(slug, \"no hill cells: vacuous\"); print(\"wrote\", out)\n"
     "        return\n"
     "    cy, cx = int(ys.mean()), int(xs.mean())\n"),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start=HEAD_OLD, forbid=("import cearoi_s12_sheet_geom_v1",))
