"""Propagate the already validated exact scope to the final witness checker."""
from pathlib import Path
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
p=R/'ChatGPT/world_model/drainage_contracts.py';raw=p.read_bytes()
def replace(old,new):
    global raw
    a=old.encode();b=new.encode()
    if b'\r\n' in raw:a=a.replace(b'\n',b'\r\n');b=b.replace(b'\n',b'\r\n')
    assert raw.count(a)==1;raw=raw.replace(a,b)
replace('''def _validate_witness(base, fixed, ports, receiver, order, drops):
    z, locked, outlets = _inputs(base, fixed, ports)
    _require(z.dtype == np.float32 and z.size <= 262144,
             'Witness construction is limited to float32 component fixtures')''','''def _validate_witness(base, fixed, ports, receiver, order, drops, *, cell_limit=262144):
    z, locked, outlets = _inputs(base, fixed, ports)
    _require(type(cell_limit) is int and 0 < cell_limit <= 11864181
             and z.dtype == np.float32 and z.size <= cell_limit,
             'Witness construction exceeds its explicit float32 cell limit')''')
replace('''    _validate_witness(feasible.reshape(z.shape), locked, outlets, receiver, order, drops)''',
    '''    _validate_witness(feasible.reshape(z.shape), locked, outlets, receiver, order, drops, cell_limit=cell_limit)''')
replace('''    # limit supplies no author authority; the adapter retains the full-size hold.''',
    '''    # limit supplies no author authority; the adapter enforces the scope release.''')
p.write_bytes(raw)
s=(D/'capture_test_inputs.py').read_text(encoding='utf-8-sig').replace("'ChatGPT/world_model/district_carver.py'","'ChatGPT/world_model/drainage_contracts.py'").replace('TEST_INPUTS_BEFORE.json','TEST_INPUTS_REPAIR.json')
(D/'capture_repair_inputs.py').write_text(s,encoding='utf-8')
s=(D/'check_test_scope.py').read_text(encoding='utf-8-sig').replace('TEST_INPUTS_BEFORE.json','TEST_INPUTS_REPAIR.json')
(D/'check_repair_scope.py').write_text(s,encoding='utf-8')
print('Final witness receives the existing cell_limit; all default callers retain 262144.')
