"""Reconcile the D-109 rulings to the signed geographic inventory before the current readback."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, UNCARRIED


HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
OLD = HERE.parent / 'bd27'
sys.path.insert(0, str(OLD))
from binding_inputs import BOX, CARRY, CARRY_SHA, HANDLING


REGISTRY = MODEL / 'obligations/REGISTRY.json'
PROFILE = MODEL / 'profiles/lp_d109_water_and_high_plains_v1.json'
OLD_STAGE = 'OBL-carrand-middle-elevation-approval-v1'
LAKE_IDS = ['osul','wuran','carrand','saral']
REPLACED = {OLD_STAGE: 'OBL-D109-SHORELINES', **{
    OLD_STAGE+'-'+name:'OBL-D109-SHORE-'+name.upper() for name in LAKE_IDS}}
NEW_TESTS = {
    'OBL-D109-SHORELINES': ('S5 Lake country operator', 'Read the four shoreline controls and fit the four distinct surrounding plain means.'),
    'OBL-D109-POWERED-NAVIGATION': ('S4 Drainage routing controls', 'Trace all three inland legs in both directions. Test continuous water, usable depth and upstream passage through every reach. Retain the sea falls as the sole barrier.'),
    'OBL-D109-SARAL-HIGH-PLAINS': ('S3 Bindings: boundaries and classes', 'Sample the orange high plain near Saral and outward through each contact. Check its local 4,800 m reference and convergence to each adjoining class, preserving shores and channels.'),
    **{'OBL-D109-SHORE-'+k.upper():('S5 Lake country operator', 'Read '+k.title()+' design stage on its signed bed and its surrounding land mean under R12-2. Preserve approved relative depth.') for k in LAKE_IDS}}
AUTHORITY = 'D-109, 27 November. Read current LP map bindings, named water design controls and their coverage from existing signed geography.'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(name, value):
    (HERE/name).write_bytes((json.dumps(value, ensure_ascii=False, indent=1)+'\n').encode())


def build(data):
    prior = read(CARRY)
    assert digest(CARRY) == CARRY_SHA
    current = Registry(str(data), str(REGISTRY))
    active = {r['obligation_id']:r for r in current.rows if 'lp' in r['sheets'] and r['status']=='CURRENT'}
    eligibility = {key for key,r in active.items() if r['carrier'] in UNCARRIED}
    previous = {r['obligation_id']:r for r in prior['rows']}
    if eligibility != (previous.keys()-REPLACED.keys())|NEW_TESTS.keys():
        raise ValueError('Unreviewed change to LP production-stage coverage')
    inputs, stages, accept = [], [], []
    checked = current.check({'bbox': BOX})
    blockers = set(checked['blocking'])
    for oid, row in active.items():
        src = row['source_file']
        inputs.append(dict(id=oid, source=src, source_sha256=digest(ROOT/src), line=row['source_line']))
        if oid not in eligibility:
            continue
        if oid in NEW_TESTS:
            stage, test = NEW_TESTS[oid]
        else:
            stage, test = (previous[oid][k] for k in ('step','proposed_output_test'))
        item = dict(obligation_id=oid,place=row['place'],carrier=row['carrier'],has_locator=bool(row['locator']),
                    source_file=src,source_line=row['source_line'],date=row['date'],step=stage,proposed_output_test=test)
        stages.append(item)
        if oid in blockers:
            reason = row['place'] + '. ' + HANDLING[stage] + ' Binding requirement: ' + test
            accept.append(dict(obligation_id=oid,reason=reason,authority=AUTHORITY))
    assert {r['obligation_id'] for r in accept} == blockers
    profile = read(PROFILE)
    identity = digest(REGISTRY)
    carry = dict(prior, prior_inventory_sha256=CARRY_SHA,registry_sha256=identity,prior_rows_retained=len(previous)-len(REPLACED),
                 rows=sorted(stages,key=lambda r:r['obligation_id']),uncarried_lp_rows=len(stages),
                 superseded_elevation_rows=REPLACED, design_levels_m={k:v['design_surface_m'] for k,v in profile['lakes'].items()})
    write('CARRY_OVER_LP.json',carry)
    manifest = dict(registry_sha256=identity, profile_sha256=digest(PROFILE), carry_sha256=digest(HERE/'CARRY_OVER_LP.json'),
                    bbox=BOX, inputs=inputs, unlocated=checked['untested_ids'], unresolved_corridors=checked['unresolved_route_corridors'])
    write('BINDING_INPUTS.json',manifest)
    write('OBLIGATIONS.json',dict(regions=[dict(sheet='lp',bbox=BOX)],accept=accept,scope='D109_BINDING_READBACK_ONLY',
                                  binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json')))


def verify_inputs():
    record = declared.record()
    manifest = read(HERE/'BINDING_INPUTS.json')
    assert record['registry_sha256'] == manifest['registry_sha256'] == digest(REGISTRY)
    assert record['declaration']['binding_inputs_sha256'] == digest(HERE/'BINDING_INPUTS.json')
    assert record['regions'] == [dict(sheet='lp',bbox=BOX)]
    assert digest(PROFILE) == manifest['profile_sha256']
    assert digest(HERE/'CARRY_OVER_LP.json') == manifest['carry_sha256']
    for rel, wanted in {(r['source'],r['source_sha256']) for r in manifest['inputs']}:
        assert digest(ROOT/rel) == wanted, rel
    return manifest


def export_current_carry():
    """Publish the stage inventory with each active terrain-test definition attached."""
    carry=read(HERE/'CARRY_OVER_LP.json')
    assert carry['registry_sha256']==digest(REGISTRY)
    rows={r['obligation_id']:r for r in read(REGISTRY)['obligations']}
    for item in carry['rows']:
        item['registry_test']=rows[item['obligation_id']].get('ruling_test')
    carry['binding_verification']='current_r1/out/CURRENT_READBACK.json'
    carry['block_table_sha256']=read(HERE/carry['binding_verification'])['current_table_sha256']
    write('CURRENT_CARRY_OVER_LP.json',carry)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native_data_checkout',type=Path)
    parser.add_argument('--export-tested-carry',action='store_true')
    args=parser.parse_args()
    if args.export_tested_carry:
        export_current_carry()
    else:
        build(args.native_data_checkout)
