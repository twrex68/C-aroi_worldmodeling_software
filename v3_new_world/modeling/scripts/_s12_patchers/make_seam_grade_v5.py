#!/usr/bin/env python3
"""make_seam_grade_v5.py -- l3_seam_grade_v5 = v4 + two Stage H fixes (Agent K, 2026-10-01; the coordinator's item 2):
    python make_seam_grade_v5.py --src scripts/l3_seam_grade_v4.py --out scripts/l3_seam_grade_v5.py [--check]
  1. R106-4 ONCE on authored cliffs: when the partition carries the layout's cliff raster (`cliff`: 1 a cliff arc, 2 a graded
     patch on an arc -- the world-island layouts place R106-4's 5% / 10% patches on their own arcs), the coast and
     water-facing-seam cells within 2 cells of an authored arc are not water-facing cliffs for the seam grade's R106-4 pass
     (v4 graded Titha's authored south tip a second time: 3 more patches, 11 km, 116 cells lowered up to 564 m). A partition
     without `cliff` (the eleven sheets' v17 partitions) is served exactly as v4.
  2. `dry_or_null_bit_exact` (with no unit graded, or --dry) compares every cell OUTSIDE the R106-4 water patches (v4 compared
     every cell, so a sheet with no graded unit but a water patch read false although the interior was bit-exact).
The seeds keep v4's VERSION string (the patches' streams unchanged); the report gains `authored_cliff_cells_skipped`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""\nl3_seam_grade_v4.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""\nl3_seam_grade_v5.py (2026-10-01, agent_K; Stage H) -- v4 + (1) R106-4 once on authored cliffs: coast / water-facing-seam\n'
            'cells within 2 cells of the layout\'s own cliff arcs (partition key `cliff`, world islands only) are not re-graded by the\n'
            'R106-4 pass; (2) `dry_or_null_bit_exact` compares the cells outside the R106-4 water patches. A partition without `cliff`\n'
            '(the eleven sheets) is served exactly as v4.\n'
            'l3_seam_grade_v4.py (2026-09-29, agent_J)')
REPL = [
    ('def water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, seed, say):\n',
     'def water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, seed, say, skip=None):\n'),
    ('    i1 = np.nonzero(owner & S["wet"] & ~S["trunkface"] & (S["ratio"] > 1.0) & ~np.isin(S["cls"], FRONT_CLASSES + (C_FJORD,)))[0]\n',
     '    i1 = np.nonzero(owner & S["wet"] & ~S["trunkface"] & (S["ratio"] > 1.0) & ~np.isin(S["cls"], FRONT_CLASSES + (C_FJORD,)))[0]\n'
     '    if skip is not None:                         # v5: authored cliff arcs (graded by the layout) are not R106-4\'s\n'
     '        i1 = i1[~skip[S["ys"][i1], S["xs"][i1]]]\n'),
    ('    coast &= land & ~frozen & ~np.isin(cc, FRONT_CLASSES + (C_FJORD,))\n',
     '    coast &= land & ~frozen & ~np.isin(cc, FRONT_CLASSES + (C_FJORD,))\n'
     '    if skip is not None:\n'
     '        coast &= ~skip\n'),
    ('    wf = water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, a.seed, say)\n',
     '    # v5: the layout\'s own cliff arcs (world-island partitions carry `cliff`: 1 arc, 2 graded patch) are R106-4-graded already\n'
     '    arcs_skip = ndimage.binary_dilation(np.isin(P["cliff"][sw], (1, 2)), np.ones((3, 3), bool), 2) if "cliff" in P.files else None\n'
     '    wf = water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, a.seed, say, skip=arcs_skip)\n'),
    ('        dry_or_null_bit_exact=bool(np.array_equal(z, z_in)) if (a.dry or not grade_units) else None)\n',
     '        dry_or_null_bit_exact=bool(np.array_equal(z[~np.isfinite(Floor)], z_in[~np.isfinite(Floor)])) if (a.dry or not grade_units) else None)   # v5: outside the R106-4 patches\n'),
    ('               water_facing_R106_4=dict(rule=',
     '               authored_cliff_cells_skipped=int(arcs_skip.sum()) if arcs_skip is not None else None,   # v5\n'
     '               water_facing_R106_4=dict(rule='),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nl3_seam_grade_v4.py')
