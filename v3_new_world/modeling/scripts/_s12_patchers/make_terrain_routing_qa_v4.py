#!/usr/bin/env python3
"""make_terrain_routing_qa_v4.py -- c1_terrain_routing_qa_v4 = v3 with L8's OWN YEAR BASIS (D37; Reviewer R1, 2026-10-01;
Worker B1 v2). PROPOSED for installation in `v3_new_world/modeling/scripts/` (the integrator installs; v3 untouched):

    python make_terrain_routing_qa_v4.py --src <scripts>/c1_terrain_routing_qa_v3.py --out <scripts>/c1_terrain_routing_qa_v4.py [--check]

THE DEFECT (D37). v3 l.136 converts L8's `runoff_mm_yr` to a discharge with 3.15576e7 s (a 365.25-day Earth year), but L8
defines runoff per CEAROI year of 620 Earth days (c1_l8_route_sheet_v16 sums 16 phases of 38.75 Ed; its own Q uses
YEAR_ED x 86,400 s; cearoi_hydro_v2.YEAR_ED = 620). Every v3 discharge is therefore x 620 / 365.25 = x1.69747 too high.

THE CHANGES (three, nothing else):
  1. the docstring head (this version paragraph);
  2. `import cearoi_hydro_v2 as HY` and YEAR_S = HY.YEAR_ED * 86400.0; l.136 divides by YEAR_S instead of 3.15576e7;
     the report gains `year_basis` (the seconds used, the source constant and v3's factor);
  3. PROJECT honours the CEAROI_PROJECT environment variable (default = v3's expression, parents[3]), so the script can be
     proven from a scratch copy; installed in scripts/ it resolves exactly as v3.
Everything that does not depend on Q (outlets, conditioning, receivers, accumulation of area, Strahler orders, grid
alignment, seams, the conditioned / conditioning arrays) is computed by the same code on the same inputs -> bit-exact. Q is
v3's Q x (3.15576e7 / (620 x 86,400)) = v3 / 1.69747 (the runoff weights are scaled before the linear accumulation, so the
equality holds to the float32 storage rounding). Q-DEPENDENT report fields change through Q only: the river (Q >= 5) and
large-river (Q >= 500) classes in `agreement`, the long profiles' q_mouth and their ordering by Q, and the plates.
"""
import sys
from pathlib import Path

PATCHERS = Path(__file__).resolve().parent
PROJECT_PATCHERS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\_s12_patchers")
for p in (PATCHERS, PROJECT_PATCHERS):
    if (p / "stageH_patchcore_v1.py").exists():
        sys.path.insert(0, str(p))
        break
import stageH_patchcore_v1 as PC  # noqa: E402  (Agent K's shared patch core: exact-once anchors, compile, --check)

HEAD_OLD = '"""\nc1_terrain_routing_qa_v3.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""\nc1_terrain_routing_qa_v4.py (2026-10-01, Worker B1; D37) -- v3 with L8\'s own year basis: runoff (mm per 620-Ed '
            'Cearoi year,\nL8) is converted with cearoi_hydro_v2.YEAR_ED x 86,400 s, not 3.15576e7 s (v3 was x1.69747 high); '
            'report key `year_basis`;\nPROJECT honours CEAROI_PROJECT. Everything independent of Q is v3 bit-exact.\n'
            'c1_terrain_routing_qa_v3.py (2026-09-29, agent_J)')
REPL = [
    ('import cearoi_metric_v1 as M\n',
     'import cearoi_metric_v1 as M\nimport cearoi_hydro_v2 as HY                 # v4 (D37): L8\'s year basis\n'),
    ('PROJECT = Path(__file__).resolve().parents[3]\n',
     'import os\nPROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))   # v4: overridable\n'
     'YEAR_S = HY.YEAR_ED * 86400.0                # v4 (D37): seconds per Cearoi year (620 Ed), the basis of L8 runoff_mm_yr\n'),
    ('(ro * area * 1e3 / 3.15576e7).ravel()), qw)   # m3/s\n',
     '(ro * area * 1e3 / YEAR_S).ravel()), qw)   # m3/s (v4: L8\'s year basis; v3 divided by 3.15576e7 s)\n'),
    ('               partition=a.partition, forcing=f"l8_routing_20260924_v16_p2d_{a.slug} (pass 2, provisional)",\n',
     '               partition=a.partition, forcing=f"l8_routing_20260924_v16_p2d_{a.slug} (pass 2, provisional)",\n'
     '               year_basis=dict(seconds_per_year=YEAR_S, source="cearoi_hydro_v2.YEAR_ED x 86400 (L8 runoff_mm_yr is per '
     '620-Ed year)",\n'
     '                               v3_seconds=3.15576e7, v3_over_v4_factor=round(YEAR_S / 3.15576e7, 6)),   # v4 (D37)\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nc1_terrain_routing_qa_v3.py',
           forbid=("/ 3.15576e7).ravel()",))
