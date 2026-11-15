"""Opt into ceiling-guided forests; preserve the v146 null path exactly."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v146.py').read_bytes()
old=b'path_guidance="request_floor")'
assert raw.count(old)==2
raw=raw.replace(old,b'path_guidance="ceiling_guided")')
out=R/'l3_plains_stage_v147.py'
assert not out.exists()
out.write_bytes(raw)
