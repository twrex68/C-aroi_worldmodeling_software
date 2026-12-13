"""Review and pin the LP sources for D-110's native binding and navigation readbacks."""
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
BD = HERE.parent/'bd27'
sys.path.insert(0,str(BD))
from binding_inputs import BOX, HANDLING


REGISTRY = MODEL/'obligations/REGISTRY.json'
PRIOR = HERE.parent/'hv27/CURRENT_CARRY_OVER_LP.json'
TABLE = HERE.parent/'hv27/current_r1/out/BLOCK_BINDINGS.json'
PRIOR_SHA = '706b3fc6b6842f71208af681219f16a10cad31e8a0de2cbd7e59c796494b2fce'
TABLE_SHA = '74ea36c4f55c55eb81da171116bac08b7b80f4e916606be482df12c286888476'
AUTHORITY = 'D-110, 27 November 2026. Use the confirmed native boundaries and five plain transitions. Read existing waterway geometry to screen a proposed boat.'
STAGES = {
    'OBL-D110-PLAIN-BLENDS': ('S3 Bindings: boundaries and classes','Read back exactly 4,004 blend cells in the five reviewed blocks. Preserve other owners; verify adjacent plain sources and normalized blend weights.'),
    'OBL-D110-FJORD-OUTLINE': ('S6 Fjord district operator','Compare the fjord surface membership to the exact R122 LP district on dry ground. Preserve independent uplift, fjord profile and inland taper.'),
    'OBL-D110-RIFT-OUTLINE': ('S3 Bindings: boundaries and classes','Compare the dry floor extent to the dedicated R78-2 traced mask. Preserve the ordinary floor, craters, horst and rim controls.'),
}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(name, value):
    (HERE/name).write_bytes((json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode())


def prepare(data):
    if digest(PRIOR)!=PRIOR_SHA or digest(TABLE)!=TABLE_SHA:
        raise ValueError('D-109 source inventory changed')
    prior=read(PRIOR)
    reg=Registry(str(data),str(REGISTRY))
    active={r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    previous={r['obligation_id']:r for r in prior['rows']}
    eligible={key for key,row in active.items() if row['carrier'] in UNCARRIED}
    if eligible!=previous.keys()|STAGES.keys():
        raise ValueError('Additional changes to the LP stage inventory require review')
    checked=reg.check({'bbox':BOX})
    blockers=set(checked['blocking'])
    inputs,carry,accept=[],[],[]
    for key,row in active.items():
        src=row['source_file']
        inputs.append(dict(id=key,source=src,source_sha256=digest(ROOT/src),line=row['source_line']))
        if key not in eligible:
            continue
        if key in STAGES:
            stage,test=STAGES[key]
        else:
            stage=previous[key]['step']
            test=previous[key]['proposed_output_test']
        if key=='OBL-D107-FJORD-COUNTRY':
            test='Compare the regional depiction with D-107. Use D-110 and R122 for the physical dry fjord district, and R94/R125 for its profile.'
        elif key=='OBL-D107-RIFT-SEABED':
            test='Compare the D-107 depiction with the physical rift floor set by D-110 and R78-2.'
        carry.append(dict(obligation_id=key,place=row['place'],date=row['date'],carrier=row['carrier'],has_locator=bool(row['locator']),
                          source_file=src,source_line=row['source_line'],step=stage,proposed_output_test=test,
                          registry_test=row.get('ruling_test')))
        if key in blockers:
            if key in STAGES or key.startswith('OBL-D107-'):
                reason=f"{row['place']}. Bind and measure the D-110 terrain relationship. {test} Construction of height fields stays separately gated."
            elif key=='OBL-D109-POWERED-NAVIGATION':
                reason='Use the ruled itinerary and the existing wet geometry to screen a proposed vessel. Record width/depth coverage and missing currents. The screen grants no authority to change a route or obstruct the falls.'
            else:
                reason=f"{row['place']}. {HANDLING[stage]} Construction check: {test}"
            accept.append(dict(obligation_id=key,reason=reason,authority=AUTHORITY))
    assert {r['obligation_id'] for r in accept}==blockers
    carry_doc=dict(prior,prior_inventory_sha256=PRIOR_SHA,registry_sha256=digest(REGISTRY),prior_rows_retained=len(previous),
        uncarried_lp_rows=len(carry),rows=sorted(carry,key=lambda r:r['obligation_id']))
    # The previous inventory's numeric readback only certifies D-109.
    carry_doc.pop('binding_verification',None)
    carry_doc.pop('block_table_sha256',None)
    write('CARRY_OVER_LP.json',carry_doc)
    manifest=dict(registry_sha256=digest(REGISTRY),carry_sha256=digest(HERE/'CARRY_OVER_LP.json'),previous_table_sha256=TABLE_SHA,
        inputs=inputs,unlocated=checked['untested_ids'],unresolved_corridors=checked['unresolved_route_corridors'],bbox=BOX)
    write('BINDING_INPUTS.json',manifest)
    write('OBLIGATIONS.json',dict(regions=[dict(sheet='lp',bbox=BOX)],scope='D110_BINDINGS_AND_VESSEL_SCREEN',
                                  binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json'),accept=accept))


def verify_inputs():
    record=declared.record()
    manifest=read(HERE/'BINDING_INPUTS.json')
    assert record['regions']==[dict(sheet='lp',bbox=BOX)]
    assert record['declaration']['binding_inputs_sha256']==digest(HERE/'BINDING_INPUTS.json')
    assert record['registry_sha256']==manifest['registry_sha256']==digest(REGISTRY)
    assert manifest['carry_sha256']==digest(HERE/'CARRY_OVER_LP.json')
    assert manifest['previous_table_sha256']==digest(TABLE)==TABLE_SHA
    for rel,expected in {(r['source'],r['source_sha256']) for r in manifest['inputs']}:
        assert digest(ROOT/rel)==expected,rel
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_root',type=Path)
    prepare(parser.parse_args().data_root)
