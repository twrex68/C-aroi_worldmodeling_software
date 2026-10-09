#!/usr/bin/env python3
"""make_glacial_v4.py -- l3_glacial_v4 = v3 + the districts loader v2 (Agent K, 2026-10-01; Stage H). The one change: the
import `cearoi_districts_loader_v1` -> `cearoi_districts_loader_v2` (v2 = v1 + the sparse generation v11 that carries the
world-island sheets; every v1 sheet loads the same files). The L8 forcing is read where v3 reads it
(rf1/l8_routing_20260924_v16_p2d_<slug>/<slug>_l8.npz: for the world islands the slug-keyed folder written by
c1_world_island_l8_v1). The ten sheets and Polnaria == v3.
    python make_glacial_v4.py --src scripts/l3_glacial_v3.py --out scripts/l3_glacial_v4.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""\nl3_glacial_v3.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""\nl3_glacial_v4.py (2026-10-01, agent_K; Stage H) -- v3 with the districts loader v2 (+ the sparse generation v11 that\n'
            'carries the world-island sheets); every other sheet == v3.\n'
            'l3_glacial_v3.py (2026-09-29, agent_J)')
REPL = [
    ("    import cearoi_districts_loader_v1 as DL\n",
     "    import cearoi_districts_loader_v2 as DL     # v4: + the Stage H generation v11 (sparse; every other sheet == v3)\n"),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nl3_glacial_v3.py', forbid=("cearoi_districts_loader_v1",))
