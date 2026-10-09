#!/usr/bin/env python3
"""make_plates_sheet_build_v5.py -- plates_sheet_build_v5 = v4 + `--h13 DIR` (Agent K, 2026-10-01; Stage H): the record's
cliff arcs (heights-v13 aux `cliff_arcs`, for the cliff site) are read from the given folder when set; unset, from v4's own
table by slug. Every v4 sheet is served by the same path and code.
    python make_plates_sheet_build_v5.py --src scripts/plates_sheet_build_v4.py --out scripts/plates_sheet_build_v5.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""\nplates_sheet_build_v4.py (2026-09-29, agent_J)'
HEAD_NEW = ('"""\nplates_sheet_build_v5.py (2026-10-01, agent_K; Stage H) -- v4 with --h13 DIR (the record cliff arcs; unset = v4\'s\n'
            'table by slug); every other sheet == v4.\n'
            'plates_sheet_build_v4.py (2026-09-29, agent_J)')
REPL = [
    ('    ap.add_argument("--out", required=True)\n',
     '    ap.add_argument("--out", required=True)\n'
     '    ap.add_argument("--h13", default=None, help="v5: the heights-v13 folder holding <slug>_elev_v13_aux.npz; unset = v4\'s table by slug")\n'),
    ('    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")\n',
     '    h13 = Path(a.h13) if a.h13 else RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")   # v5\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nplates_sheet_build_v4.py')
