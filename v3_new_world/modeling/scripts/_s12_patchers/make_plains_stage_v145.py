"""Select bounded heights by tree L2 pooling; keep the v144 null path exact.

Only selection changes. Request, forest search, controls, grades, caps, seed,
scope and source targets are unchanged. The adapter requires explicit opt-in.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v144.py').read_bytes()
old=b'cell_limit=district_execution_limits(base.shape,metric_frame,execution_scope)[0])'
assert raw.count(old)==2
raw=raw.replace(old,old[:-1]+b', selection="bounded_tree_l2")')
out=R/'l3_plains_stage_v145.py'
assert not out.exists()
out.write_bytes(raw)
