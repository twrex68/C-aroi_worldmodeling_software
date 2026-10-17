"""Correct display labels to match the already updated catalogue82 target."""
from prepare_carrand_region143_context_v3 import ROOT
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name
    data=p.read_bytes()
    p.write_bytes(data.replace(b'[integrity catalogue v81]',b'[integrity catalogue v82]'))
print('Catalogue82 display labels synchronized.')
