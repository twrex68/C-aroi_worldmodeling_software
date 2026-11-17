"""Add the level-channel plains form to the named forms; every v150 byte and function is left unchanged.

Author 2026-11-16 D-31 ("Yes, integrate it"), after D-29 (diagnosis) and D-30 (test): on a large
frame the floors-follow form presses the summed channel rise under its ceiling, so the plain lifts
as a whole and valleys come out shallow. The new form lets channels above a solved drainage area run
on the coarse surface (network_first level_channel_quantile). One table entry is appended;
carve_reference_district_network_first_form accepts it because it reads the table.
Evidence: ChatGPT/world_model/evidence/ri16 probe_r7 (cause), probe_r9 (size series), probe_r10
(frozen fixture). Record: ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v150.py').read_bytes()
assert raw.endswith(b'\n') and b'\r' not in raw and b'plains_feathered_graded_follow_level_v1' not in raw
added=('''

# v151: the floors-follow form with large channels running on the coarse surface. Channels at or above
# a drainage area solved for each frame do not climb, so the summed rise of the smaller ones fits under
# the level-off height on a frame of any size (evidence/ri16 probe_r9, probe_r10). Tested cost: valleys
# stand closer together than on the qualified examples. plains_feathered_graded_follow_v1 is unchanged.
NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'], level_channel_quantile=0.9)
''').encode('utf-8')
assert b'\r' not in added and b'\xe2\x80\x94' not in added
out=R/'l3_plains_stage_v151.py'
assert not out.exists()
out.write_bytes(raw+added)
