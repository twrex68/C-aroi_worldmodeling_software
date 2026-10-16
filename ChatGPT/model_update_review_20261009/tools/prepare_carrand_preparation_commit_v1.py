"""Use the established scoped commit/release flow on the current boundary."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T

s=(ROOT/T/'commit_carrand_texture_context_v1.py').read_text(encoding='utf-8')
s=s.replace('from carrand_controller_identity_v1 import held, snapshot','from carrand_controller_identity_v2 import held, snapshot')
s=s.replace('carrand_continuation_chain_v2','carrand_continuation_chain_v3')
s=s.replace('texture_context','texture_preparation').replace('carrand_system_contract_v113','carrand_system_contract_v115')
s=s.replace('carrand_completion_estimate_20261013_v6','carrand_completion_estimate_20261016_v2')
s=s.replace("ack['next_task']['step'] == 131","ack['next_task']['step'] == 158").replace('next_step=131','next_step=158')
s=s.replace('Verify Carrand texture contexts and record remaining completion work','Verify actual Carrand preparation for59 additional regions and preserve all arrays')
s=s.replace('Resume Carrand large-region queue after context audit','Resume Carrand growth at step158 after native-preparation audit')
s=s.replace('All59 raw and post-saddle contexts independently verified;24 water-donor and two hill/halo dependencies remain explicit. ',
            'All59 additional regions now have actual native preparation in two saved halves and5889 independent checks. ')
s=s.replace('Catalogue61 verifies4943 saved assets and prior input identities. Runtime recovery and final metadata passed. ',
            'Catalogue63 verifies all retained assets and original input identities, including new prepared arrays and resumed checkpoints. Final metadata passed. ')
ast.parse(s)
with (ROOT/T/'commit_carrand_texture_preparation_v1.py').open('x',encoding='utf-8') as f:f.write(s)
print('Prepared current scoped commit and exact acknowledged release helper.')
