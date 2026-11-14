"""Opt into request-guided forests; keep the v145 null path exact.

Only the two construction calls change. The existing helper refuses this path
above the component cell guard. Controls, grades, caps, targets and seeds stay.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v145.py').read_bytes()
old=b'selection="bounded_tree_l2")'
assert raw.count(old)==2
raw=raw.replace(old,old[:-1]+b', path_guidance="request_floor")')
out=R/'l3_plains_stage_v146.py'
assert not out.exists()
out.write_bytes(raw)
