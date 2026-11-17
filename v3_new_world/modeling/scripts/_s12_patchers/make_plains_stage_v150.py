"""Add the floors-follow plains form to the named forms; every v149 byte and function is left unchanged.

Author 2026-11-16 D-25 ("continue work towards viable terrain"), open decision 16: the chosen plains
form joined to floors-follow mode (network_first floor_mode='surface'), which the real frame needs.
One table entry is appended; carve_reference_district_network_first_form accepts it because it reads
the table. Evidence: ChatGPT/world_model/evidence/nf15 probe_r56. Record:
ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v149.py').read_bytes()
assert raw.endswith(b'\n') and b'\r' not in raw and b'plains_feathered_graded_follow_v1' not in raw
added=('''

# v150: the chosen plains form with valley floors following the coarse surface (network_first
# floor_mode='surface'). For a base with real fall across the component, which the two forms above
# refuse; on a near-level base it stays within a few decimetres of plains_feathered_graded_v1
# (evidence/nf15 probe_r56). The KNOWN LIMIT in the function's docstring does not apply to this form.
NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_v1'], floor_mode='surface')
''').encode('utf-8')
assert b'\r' not in added and b'\xe2\x80\x94' not in added
out=R/'l3_plains_stage_v150.py'
assert not out.exists()
out.write_bytes(raw+added)
