"""Add the level-plain interior form to the named forms; every v151 byte and function is left unchanged.

Author 2026-11-20 D-51 ("Build variant"), after D-49 (the unchanged level-channel form calibrates to
within 2 percent of the registered level-plain envelope: slope p90 just under its floor, Hurst just
over its ceiling) and D-50 (the ranges registered). The new form adds the network_first opt-in
texture_share: a bounded zero-mean height texture from the REGISTERED noise field, 0.2 of the design
relief, applied after grading, floor-clamped and re-strictified; the noise gains a height role only
inside this opt-in. Window-tested at the stop limit (0.2 and 0.35): 0.2 passes all four registered
ranges on the frozen fixture (four seeds) and the 509 by 509 analytical plane; 0.35 pushes 1 km
relief above its ceiling. One table entry is appended; carve_reference_district_network_first_form
accepts it because it reads the table. Evidence: ChatGPT/world_model/evidence/lf20 probe_r1.
Registered ranges: ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v151.py').read_bytes()
assert raw.endswith(b'\n') and b'\r' not in raw and b'plains_level_interior_v1' not in raw
added=('''

# v152: the level-plain interior form, the level-channel form plus a bounded height texture from the
# registered noise (network_first texture_share, 0.2 of the design relief). Built for the registered
# level-plain class ranges (D-50), whose slope p90 floor and Hurst ceiling the untextured form misses
# by about 2 percent (evidence/lb19 probe_r6); with the texture all four ranges pass on the frozen
# fixture and the 509 by 509 plane (evidence/lf20 probe_r1). plains_feathered_graded_follow_level_v1
# is unchanged.
NETWORK_FIRST_PLAINS_FORMS['plains_level_interior_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'], texture_share=0.2)
''').encode('utf-8')
assert b'\r' not in added and b'\xe2\x80\x94' not in added
out=R/'l3_plains_stage_v152.py'
assert not out.exists()
out.write_bytes(raw+added)
