#!/usr/bin/env python3
"""make_plains_stage_v8.py -- l3_plains_stage_v8 = v7 + the districts loader v2 + `--h13 DIR` / `--h14 FILE` (Agent K,
2026-10-01; Stage H). The heights-v13 record (the plains base and its aux: chan_mask, cliff_arcs) and the heights-v14 surface
(the Stage G feather band test) are read from the given folder / file when set; unset, from v7's own expressions (the h13
table by slug -> heights_v13_20260920_v3/v4 or v5; cearoi_sheet_geom_v2.elev_path(slug)), so every v7 sheet is served by the
same paths and the same code. The world islands pass the stand-in generation of l3_world_island_standins_v1.
    python make_plains_stage_v8.py --src scripts/l3_plains_stage_v7.py --out scripts/l3_plains_stage_v8.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""\nl3_plains_stage_v7.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""\nl3_plains_stage_v8.py (2026-10-01, agent_K; Stage H) -- v7 with the districts loader v2 and --h13 DIR / --h14 FILE\n'
            '(the heights-v13 record + aux and the heights-v14 surface; unset = v7\'s paths); every other sheet == v7.\n'
            'l3_plains_stage_v7.py (2026-09-29, agent_J)')
REPL = [
    ("import cearoi_districts_loader_v1 as DL\n",
     "import cearoi_districts_loader_v2 as DL     # v8: + the Stage H generation v11 (sparse; every other sheet == v7)\n"),
    ('    ap.add_argument("--cliff-mainland", type=float, default=0.0)\n',
     '    ap.add_argument("--cliff-mainland", type=float, default=0.0)\n'
     '    ap.add_argument("--h13", default=None, help="v8: the heights-v13 folder (<slug>_elev_v13.npy + _aux.npz); unset = v7\'s table by slug")\n'
     '    ap.add_argument("--h14", default=None, help="v8: the heights-v14 surface (npy) for the feather-band test; unset = cearoi_sheet_geom_v2.elev_path(slug)")\n'),
    ('    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")\n',
     '    h13 = Path(a.h13) if a.h13 else RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")   # v8\n'),
    ('    z_pre = np.load(SG.elev_path(slug), mmap_mode="r")\n',
     '    z_pre = np.load(Path(a.h14) if a.h14 else SG.elev_path(slug), mmap_mode="r")     # v8: --h14\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nl3_plains_stage_v7.py', forbid=("cearoi_districts_loader_v1",))
