"""Pin the LP registry and source obligations for D-108's read-only assignment jobs."""
import argparse
import hashlib
import json
from pathlib import Path

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, SHAPE

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBL = ROOT / 'ChatGPT/world_model/obligations'
GEO = OBL / 'records/lp_geology_20261127'
REGISTRY = OBL / 'REGISTRY.json'
CARRY = GEO / 'CARRY_OVER_LP.json'
BOX = [0, 0, *SHAPE]
SCOPE = 'D-108, 27 November author instruction to use D-107 for LP terrain bindings; read-only class and role inventory.'
# A new or amended obligation requires reviewing the relevant stage and regenerating the input record.
CARRY_SHA = '0932a858106ffe77dcc7bb8f6f14bedd7d41ac4ba678c4e22eeabacf8320dd2a'
HANDLING = {
    'S3 Bindings: boundaries and classes': 'Associate this named geography with its intersecting blocks. Retain mixed membership and the confirmed geographic limits.',
    'S3 Bindings: rough-country regions': 'Attach the ruled regional subtype or tilt to its own mapped footprint; leave terrain shaping to its operator.',
    'S4 Drainage routing controls': 'Index the source/receiver or closed-basin control at its located blocks. Retain unmapped physical corridors as unresolved. No excavation or routing change is authorized here.',
    'S5 Lake country operator': 'Index the lake, reach, stage or glacial control on the blocks it touches. No water stage, bed, river or bank edit is authorized here.',
    'S5 Mountain operators: type and front side': 'Carry the fixed range, role, floor or structural control forward with its block. No range amplitude, trench or front is built by this job.',
    'S6 Fjord district operator': 'Carry the fjord district and its surface controls as distinct obligations. Map overlap cannot qualify a fjord carving or resolve a detailed-edge discrepancy.',
    'S6 Marine and final shore': 'Carry the shore or passage constraint at its footprint. The inventory does not grade a bank, construct bathymetry or close a sea polygon.',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    (HERE / name).write_bytes((json.dumps(value, ensure_ascii=False, indent=1) + '\n').encode())


def build(data_root):
    carry = json.loads(CARRY.read_bytes())
    if digest(CARRY) != CARRY_SHA or digest(REGISTRY) != carry['registry_sha256']:
        raise ValueError('Review the changed stage assignments and registry before running the binding inventory.')
    assigned = {r['obligation_id']: r for r in carry['rows']}
    reg = Registry(str(data_root))
    check = reg.check({'bbox': BOX})
    rows = {r['obligation_id']:r for r in reg.rows if r['status'] == 'CURRENT' and 'lp' in r['sheets']}
    entries, accept = [], []
    blockers = set(check['blocking'])
    for identity, row in rows.items():
        source = ROOT / row['source_file']
        entry = dict(obligation_id=identity, decision=row['decision'], values=row['values'], source=row['source_file'],
                     line=row['source_line'], source_sha256=digest(source), carrier=row['carrier'],
                     located=row['locator'] is not None)
        if identity in assigned:
            stage = assigned[identity]
            entry.update(stage=stage['step'], production_verification=stage['proposed_output_test'])
            if identity in blockers:
                reason = row['place'] + '. ' + HANDLING[stage['step']] + ' Production check: ' + stage['proposed_output_test']
                accept.append(dict(obligation_id=identity, reason=reason, authority=SCOPE))
        entries.append(entry)
    if {a['obligation_id'] for a in accept} != blockers:
        raise ValueError('Geographic blocker missing from reviewed carry-over.')
    manifest = dict(scope=SCOPE, bbox=BOX, registry_sha256=digest(REGISTRY), carry_sha256=CARRY_SHA,
                    rows=entries, unlocated=check['untested_ids'], unresolved_corridors=check['unresolved_route_corridors'])
    save('BINDING_INPUTS.json', manifest)
    save('OBLIGATIONS.json', dict(regions=[dict(sheet='lp', bbox=BOX)], accept=accept,
                                  binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json'), scope='binding_inventory_only'))
    print(f"{len(rows)} current LP rows, {len(check['hits'])} located intersections, {len(accept)} inventory-only dispositions")


def verify_inputs():
    record = declared.record()
    manifest = HERE / 'BINDING_INPUTS.json'
    m = json.loads(manifest.read_bytes())
    if (record['declaration'].get('binding_inputs_sha256') != digest(manifest)
            or record['registry_sha256'] != m['registry_sha256'] or digest(REGISTRY) != m['registry_sha256']
            or record['regions'] != [dict(sheet='lp', bbox=BOX)] or m['carry_sha256'] != digest(CARRY)):
        raise ValueError('Input packet does not match the current gate evidence')
    for path, identity in {(r['source'], r['source_sha256']) for r in m['rows']}:
        if digest(ROOT/path) != identity:
            raise ValueError('Source ruling changed: ' + path)
    return m


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data_root', type=Path)
    build(p.parse_args().data_root)
