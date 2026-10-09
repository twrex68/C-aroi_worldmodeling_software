#!/usr/bin/env python3
"""make_districts_loader_v2.py -- cearoi_districts_loader_v2 = v1 + the Stage H districts generation (Agent K, 2026-10-01).
GENERATIONS gains "v11" (rf1/districts_20261001_v11: SPARSE, the world-island sheets only -- farhold_group), the chain
v11 -> v10 -> v9 -> v8 -> v7, DEFAULT_GENERATION "v11". Every other sheet has no file in v11 and falls to v10 exactly as
before (the same files, the same checks, the same arrays: test_cearoi_districts_loader_v2.py). Every check of v1 (invariants,
DT-02, coverage, the freeze, the contract gate) is unchanged.
    python make_districts_loader_v2.py --src scripts/cearoi_districts_loader_v1.py --out scripts/cearoi_districts_loader_v2.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""No-default district loader (R32 / DT-01, DT-02: refuse at ingest).\n'
HEAD_NEW = ('"""No-default district loader (R32 / DT-01, DT-02: refuse at ingest).\n\n'
            'v2 (2026-10-01, agent_K; Stage H): + the generation v11 (rf1/districts_20261001_v11, sparse: the world-island\n'
            'sheets), chain v11 -> v10 -> v9 -> v8 -> v7, default v11; every other sheet loads exactly what v1 loads.\n')
REPL = [
    ('               "v10": RF / "districts_20260920_v10"}\n',
     '               "v10": RF / "districts_20260920_v10",\n'
     '               "v11": RF / "districts_20261001_v11"}     # v2: Stage H (sparse: the world-island sheets)\n'),
    ('GENERATION_CHAIN = {"v10": ["v10", "v9", "v8", "v7"],\n',
     'GENERATION_CHAIN = {"v11": ["v11", "v10", "v9", "v8", "v7"],     # v2\n'
     '                    "v10": ["v10", "v9", "v8", "v7"],\n'),
    ('DEFAULT_GENERATION = "v10"\n', 'DEFAULT_GENERATION = "v11"     # v2 (v1: "v10"; v11 is sparse, so every v1 sheet falls to v10)\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start=HEAD_OLD)
