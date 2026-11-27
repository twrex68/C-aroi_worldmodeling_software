"""Bind the D-111 geography checks to the current registry and the previously verified controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, UNCARRIED

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
ROOT=MODEL.parents[1]
BD=HERE.parent/'bd27'
sys.path.insert(0,str(BD))
from binding_inputs import BOX
from record_ruling import TERRAIN, NAV_IDS

REGISTRY=MODEL/'obligations/REGISTRY.json'
PRIOR=HERE.parent/'pc27/CARRY_OVER_LP.json'
TABLE=HERE.parent/'pc27/current_r1/out/BLOCK_BINDINGS.json'
PRIOR_SHA='435753706ae7ffb99d6b11edf28904a6aa131b3bf8f74eaa8014168c256f362c'
TABLE_SHA='e92cd0ad8cdbb4be1a82516ba164be1c9ca4b02ef24e4b404ee834b09e018001'
AUTHORITY='D-111, 27 November 2026. Apply the eight individual terrain rulings and the authored propulsion, cargo and connector requirements.'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(name,value):
    (HERE/name).write_bytes((json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode())


def prepare(data):
    assert digest(PRIOR)==PRIOR_SHA and digest(TABLE)==TABLE_SHA
    previous=read(PRIOR)
    prior_rows={v['obligation_id']:v for v in previous['rows']}
    prior_accept={v['obligation_id']:v for v in read(HERE.parent/'pc27/OBLIGATIONS.json')['accept']}
    registry=Registry(str(data),str(REGISTRY))
    active={v['obligation_id']:v for v in registry.rows if v['status']=='CURRENT' and 'lp' in v['sheets']}
    uncarried={k for k,v in active.items() if v['carrier'] in UNCARRIED}
    added=uncarried-prior_rows.keys()
    assert prior_rows.keys()<=uncarried and added=={f'OBL-D111-PATCH-{y}-{x}' for y,x in TERRAIN}|set(NAV_IDS)
    result=registry.check({'bbox':BOX})
    blockers=set(result['blocking'])
    assert blockers==prior_accept.keys()|added
    tests={NAV_IDS[0]:'Verify continuous upstream progress using the reference power-to-weight ratio, including local operating currents. Preserve the sea falls.',
           NAV_IDS[1]:'Verify concurrent opposing loaded cargo vessels up to 24.384 m long and 9.144 m wide each, with navigable depth and manoeuvring clearance.',
           NAV_IDS[2]:'Verify Saral–Carrand exceeds 1 km minimum water width and retains the specific width/depth controls. Compare northern and southern widths and depths on like definitions and report unresolved reaches.'}
    for (y,x),name in TERRAIN.items():
        tests[f'OBL-D111-PATCH-{y}-{x}']=f'Read back {name} on precisely the reviewed dry ground in {y}/{x}; preserve neighbouring forms, waters and the detailed Riftlands floor.'
    rows,accept,inputs=[],[],[]
    for key,row in active.items():
        src=row['source_file']
        inputs.append(dict(id=key,source=src,source_sha256=digest(ROOT/src),line=row['source_line']))
        if key not in uncarried:
            continue
        if key in added:
            step=prior_rows['OBL-D109-POWERED-NAVIGATION' if key in NAV_IDS else 'OBL-D110-PLAIN-BLENDS']['step']
            rows.append(dict(obligation_id=key,place=row['place'],date=row['date'],carrier=row['carrier'],has_locator=True,
                source_file=src,source_line=row['source_line'],step=step,proposed_output_test=tests[key],registry_test=row.get('ruling_test')))
            reason=tests[key]+' Read and stage these controls within the current binding and channel checks.'
        else:
            rows.append(dict(prior_rows[key]))
            if key not in blockers:
                continue
            reason=prior_accept[key]['reason']
            if key=='OBL-D109-POWERED-NAVIGATION':
                reason='Carry the four-lake route and falls exception. Apply the D-111 upstream propulsion, two-way loaded cargo and comparative channel controls.'
                rows[-1]['proposed_output_test']=reason
        if key in blockers:
            accept.append(dict(obligation_id=key,reason=reason,authority=AUTHORITY))
    assert {v['obligation_id'] for v in accept}==blockers
    write('CARRY_OVER_LP.json',dict(previous,prior_inventory_sha256=PRIOR_SHA,registry_sha256=digest(REGISTRY),
        prior_rows_retained=len(prior_rows),uncarried_lp_rows=len(rows),rows=sorted(rows,key=lambda r:r['obligation_id'])))
    write('BINDING_INPUTS.json',dict(registry_sha256=digest(REGISTRY),carry_sha256=digest(HERE/'CARRY_OVER_LP.json'),
        previous_table_sha256=TABLE_SHA,inputs=inputs,unlocated=result['untested_ids'],unresolved_corridors=result['unresolved_route_corridors'],bbox=BOX))
    write('OBLIGATIONS.json',dict(regions=[dict(sheet='lp',bbox=BOX)],scope='D111_NATIVE_FORMS_AND_CARGO_NAVIGATION',
        binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json'),accept=accept))


def verify_inputs():
    record=declared.record()
    manifest=read(HERE/'BINDING_INPUTS.json')
    assert record['regions']==[dict(sheet='lp',bbox=BOX)]
    assert record['declaration']['binding_inputs_sha256']==digest(HERE/'BINDING_INPUTS.json')
    assert record['registry_sha256']==manifest['registry_sha256']==digest(REGISTRY)
    assert manifest['carry_sha256']==digest(HERE/'CARRY_OVER_LP.json')
    assert manifest['previous_table_sha256']==digest(TABLE)==TABLE_SHA
    for rel,expected in {(row['source'],row['source_sha256']) for row in manifest['inputs']}:
        assert digest(ROOT/rel)==expected,rel
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data_root',type=Path)
    prepare(p.parse_args().data_root)
