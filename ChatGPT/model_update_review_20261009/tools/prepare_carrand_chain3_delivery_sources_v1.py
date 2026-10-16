"""Update orchestration identity checks for the verified replacement controller."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T

def output(name,text):
    ast.parse(text)
    with (ROOT/T/name).open('x',encoding='utf-8') as f:f.write(text)

s=(ROOT/T/'prepare_carrand_held_delivery_v2.py').read_text(encoding='utf-8')
s=s.replace('from carrand_controller_identity_v1 import held','from carrand_controller_identity_v2 import held')
s=s.replace('carrand_continuation_chain_v2','carrand_continuation_chain_v3')
s=s.replace("'prepare_carrand_held_delivery_v2.py','carrand_controller_identity_v1.py'",
            "'prepare_carrand_held_delivery_v2.py','prepare_carrand_held_delivery_v3.py','carrand_controller_identity_v2.py','carrand_process_identity_v2.py'")
output('prepare_carrand_held_delivery_v3.py',s)
s=(ROOT/T/'prepare_carrand_bounded_preservation_v2.py').read_text(encoding='utf-8')
s=s.replace('from carrand_durable_metadata_v1 import save','from carrand_durable_metadata_v1 import save\nfrom carrand_controller_identity_v2 import held')
s=s.replace('carrand_continuation_chain_v2','carrand_continuation_chain_v3')
s=s.replace("assert ack['controller_pid']==21780 and not ack['worker_active']","identity=held(a.hold)\n    assert ack['controller_pid']==identity['controller_pid'] and not ack['worker_active']")
s=s.replace("'prepare_carrand_bounded_preservation_v2.py'):","'prepare_carrand_bounded_preservation_v2.py','prepare_carrand_bounded_preservation_v3.py','carrand_controller_identity_v2.py','carrand_process_identity_v2.py'):")
output('prepare_carrand_bounded_preservation_v3.py',s)
print('Prepared chainv3 metadata and preservation profile constructors; numerical audit workers unchanged.')
