"""Add the named plains forms to the network-first component route; every v148 function is left byte-identical.

Author 2026-11-15: D-19 (upland ratios measured on five qualified plains examples), D-21 (the feathered
form is the main plains form; the continuous-surface form is a kept variant), D-22 (remove the steps),
D-23 ("Yes, integrate it"). The new function is the v148 route with the construction settings taken from
a named form; it is appended and nothing existing calls it. Record:
ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v148.py').read_bytes()
assert raw.endswith(b'\n') and b'\r' not in raw and b'carve_reference_district_network_first_form' not in raw
start=raw.index(b'\ndef carve_reference_district_network_first(')
body=raw[start:].decode('utf-8')
def sub(a,b):
    global body
    assert body.count(a)==1,a
    body=body.replace(a,b)
sub('def carve_reference_district_network_first(','def carve_reference_district_network_first_form(')
sub('"""Network-first bounded component (v148), not scientific terrain acceptance.\n',
    '"""Network-first bounded component in a named plains form (v149), not scientific terrain acceptance.\n\n'
    '    construction[\'form\'] names one entry of NETWORK_FIRST_PLAINS_FORMS; no free settings are accepted.\n'
    '    plains_feathered_graded_v1 is the form the author chose on the fixture plates (D-21, D-22, D-23):\n'
    '    saturating channels levelling off at 0.65 of the design relief, design relief 1.5 times the 1 km\n'
    '    relief target (both measured on five qualified plains examples, D-19), routing contrast 2, and\n'
    '    hillsides joined to their valley with the jumps cut back to ramps at the local gradient.\n'
    '    plains_continuous_v1 is the kept variant (one continuous surface, no roll-over).\n')
sub("set(construction) != {'raise_relief_factor', 'max_lower_m'}","set(construction) != {'raise_relief_factor', 'max_lower_m', 'form'}\n            or construction['form'] not in NETWORK_FIRST_PLAINS_FORMS")
sub("for v in construction.values())","for k, v in construction.items() if k != 'form')")
sub("    design = float(targets['relief_1km_mw_m'])\n","    form = dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']])\n    relief = float(targets['relief_1km_mw_m'])\n    design = float(form.pop('design_over_relief_target'))*relief\n")
# D-9: the raise limit is a multiple of the 1 km relief target, not of the design relief.
sub("limit = float(construction['raise_relief_factor'])*design","limit = float(construction['raise_relief_factor'])*relief")
sub("        design_relief_m=design)\n","        design_relief_m=design, **form)\n")
sub("method='network_first_trunks_forest_channels_hillslopes',","method='network_first_trunks_forest_channels_hillslopes',\n        form=construction['form'],form_settings=dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']]),")
sub("'2026-11-15 D-9 raise limit twice the relief target'],","'2026-11-15 D-9 raise limit twice the relief target',\n            '2026-11-15 D-19 measured upland ratios','2026-11-15 D-22 steps removed','2026-11-15 D-23 integrate the form'],")
added=('''

# Named plains forms of the network-first route (v149). Values are those run on the frozen fixture
# (evidence/nf15 probe_r49); 0.6667 is kept as written there so the producer reproduces those heights.
NETWORK_FIRST_PLAINS_FORMS = {
    'plains_feathered_graded_v1': dict(channel_relief_share=0.6667, channel_profile='saturating', upland_ratio=0.65,
        design_over_relief_target=1.5, cost_contrast=2., hillslope_form='graded'),
    'plains_continuous_v1': dict(channel_relief_share=0.6667, channel_profile='saturating', upland_ratio=0.65,
        design_over_relief_target=1.5, cost_contrast=2., hillslope_form='envelope'),
}
'''+body).encode('utf-8')
assert b'\r' not in added and b'\xe2\x80\x94' not in added
out=R/'l3_plains_stage_v149.py'
assert not out.exists()
out.write_bytes(raw+added)
