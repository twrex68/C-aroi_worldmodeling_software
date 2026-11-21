"""D-52, TA-033. Publish constructor repair counts in both network-first reports."""
from pathlib import Path


scripts = Path(__file__).resolve().parents[1]
original = (scripts / 'l3_plains_stage_v152.py').read_bytes()
previous = b'        conditioning_applied=False,final_conditioning_raises=0,projection_applied=False,error_reference=None,\n'
updated = (
    b"        lifted_pits=constructor['lifted_pits'], breached_cells=constructor['breached_cells'],\n"
    b"        conditioning_applied=bool(constructor['lifted_pits'] or constructor['breached_cells']),\n"
    b"        final_conditioning_raises=constructor['lifted_pits'], projection_applied=False, error_reference=None,\n"
)
assert original.count(previous) == 2
with (scripts / 'l3_plains_stage_v153.py').open('xb') as output:
    output.write(original.replace(previous, updated))
