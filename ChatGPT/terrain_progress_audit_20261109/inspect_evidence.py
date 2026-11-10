"""Read-only audit inventory; writes only its JSON companion in this audit folder.

REUSE CHECK: inspected terrain_progress_audit_20261101/verify_saved.py,
receiving_join_fit_readback_20261108/READBACK.json, and the current owner ledger.
The old verifier targets rejected 75 m arrays; current readback is evidence under
review. This small inspector inventories existing files without invoking shaping.
"""
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent
BASE = ROOT / 'ChatGPT/world_model/evidence/LP_R04_20261025'
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()
def compact(value):
    if isinstance(value, dict):
        return {k: compact(v) for k, v in value.items()}
    if isinstance(value, list) and len(value) > 12:
        return {'count': len(value), 'first': compact(value[:2]), 'last': compact(value[-2:])}
    if isinstance(value, list):
        return [compact(v) for v in value]
    return value

names = ['receiving_join_fit_20261108_r5', 'receiving_join_fit_readback_20261108',
         'receiving_join_constraints_20261108_r2', 'receiving_join_sampling_20261108_r2',
         'production_connected_fit_20261107', 'production_connected_sampling_20261107',
         'receiving_fit_surface_checks_20261109', 'receiving_fit_water_interpretation_20261109']
result = {'files': {}, 'reports': {}}
for name in names:
    for path in (BASE / name).glob('*'):
        if path.suffix == '.npz':
            with np.load(path, allow_pickle=False) as arrays:
                result['files'][str(path.relative_to(ROOT))] = {
                    'sha256': digest(path), 'bytes': path.stat().st_size,
                    'arrays': {k: {'shape': list(arrays[k].shape), 'dtype': str(arrays[k].dtype)} for k in arrays.files}}
        elif path.name in ['READBACK.json', 'FIT.json', 'BANK_CONTAINMENT.json', 'REPETITION.json']:
            result['reports'][str(path.relative_to(ROOT))] = compact(read(path))
ledger = read(BASE / 'repair25_approved_cycle_20261101.json')
result['ledger_keys'] = list(ledger)
result['ledger_scalars'] = {k:v for k,v in ledger.items() if not isinstance(v,(dict,list))}
result['owner_summary'] = {'count': len(ledger['owners']), 'seconds_sum': sum(o['seconds'] for o in ledger['owners'])}
result['owner_tail'] = ledger['owners'][-12:]
def find_allowance(obj, location=''):
    if isinstance(obj, dict):
        for k,v in obj.items():
            if k == 'allowance_replacement_20261108':
                result['active_allowance_path'] = location + '/' + k
                result['active_allowance'] = v
            else:
                find_allowance(v, location + '/' + k)
find_allowance(ledger)
target = OUT / 'evidence_inventory.json'
target.write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps({'npz':result['files'], 'ledger_scalars':result['ledger_scalars'], 'owner_summary':result['owner_summary'], 'active_allowance':result.get('active_allowance')}, indent=2))
