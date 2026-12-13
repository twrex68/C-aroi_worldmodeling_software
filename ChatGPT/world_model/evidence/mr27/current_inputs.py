"""Carry the previous LP inputs, the marked network, and current AU rules into terrain checks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, UNCARRIED

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
ROOT=MODEL.parents[1]
PRIOR=HERE.parent/'xp27'
REGISTRY=MODEL/'obligations/REGISTRY.json'
BOX=[0,0,7572,8192]
MS=HERE.parent/'ms27'
NET=MS/'network_r2/out'
RECORD=MODEL/'obligations/records/lp_mega_rivers_20261127'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(name,value):
    (HERE/name).write_bytes((json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode())


def prepare(data):
    old=read(PRIOR/'BINDING_INPUTS.json')
    assert digest(PRIOR/'BINDING_INPUTS.json')=='c36dc60ad86ec632cbb70f4dc56afbd21792dbfb79d1d034bfb3b4dd999d2755'
    assert digest(PRIOR/'CARRY_OVER_LP.json')==old['carry_sha256']
    registry=Registry(str(data),str(REGISTRY))
    lp={r['obligation_id']:r for r in registry.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    au=[r for r in registry.rows if r['status']=='CURRENT' and 'arisca_ulthwain' in r['sheets']]
    old_carry=read(PRIOR/'CARRY_OVER_LP.json')
    carried={r['obligation_id']:r for r in old_carry['rows']}
    uncarried={k for k,r in lp.items() if r['carrier'] in UNCARRIED}
    assert uncarried-carried.keys()=={'OBL-D112-LP-MEGA-RIVERS','OBL-D112-LP-OUTLET-GRADES'}
    for k in sorted(uncarried-carried.keys()):
        row=lp[k]
        carried[k]=dict(obligation_id=k,source_file=row['source_file'],source_line=row['source_line'],
                        place=row['place'],date=row['date'],carrier=row['carrier'],has_locator=True,
                        step='S4 river routing and S5 terrain construction',proposed_output_test=row['decision'],registry_test=None)
    assert set(carried)==uncarried
    write('CARRY_OVER_LP.json',dict(old_carry,registry_sha256=digest(REGISTRY),prior_inventory_sha256=old['carry_sha256'],
          prior_rows_retained=len(old_carry['rows']),uncarried_lp_rows=len(carried),rows=[carried[k] for k in sorted(carried)]))
    write('ARISCA_ULTHWAIN_RULES.json',dict(registry_sha256=digest(REGISTRY),spatial_check_available=False,
          rows=[{k:r[k] for k in ('obligation_id','place','decision','carrier','source_file','source_line')} for r in au]))
    inputs={row['source']:row['source_sha256'] for row in old['inputs']}
    for r in au:
        src=r.get('source_file')
        if src and (ROOT/src).is_file():
            inputs.setdefault(src,digest(ROOT/src))
    for asset in [NET/'MEGA_RIVERS.json',NET/'ARISCA_ULTHWAIN.json',MS/'register_r3/out/REGISTRATION.json',
                  HERE.parent/'mg27/trace_r3/out/TRACE.json',RECORD/'RULING.md',RECORD/'author_map.png',
                  HERE/'CARRY_OVER_LP.json',HERE/'ARISCA_ULTHWAIN_RULES.json']:
        inputs[asset.relative_to(ROOT).as_posix()]=digest(asset)
    assert all(digest(ROOT/p)==h for p,h in inputs.items())
    check=registry.check(dict(bbox=BOX))
    manifest=dict(registry_sha256=digest(REGISTRY),prior_manifest_sha256=digest(PRIOR/'BINDING_INPUTS.json'),
                  files=inputs,unlocated_lp=check['untested_ids'],unresolved_lp_corridors=check['unresolved_route_corridors'])
    write('BINDING_INPUTS.json',manifest)
    dec=read(MS/'OBLIGATIONS.json')
    dec['scope']='D112_SOURCE_AND_RECEIVER_PROOF_AND_BOUNDED_DIVERGENT_TERRAIN'
    dec['binding_inputs_sha256']=digest(HERE/'BINDING_INPUTS.json')
    auth='D-112, author, 27 November 2026. Implement all marked systems, downhill outlets and terrain between divergent channels.'
    for row in dec['accept']:
        # Retain each specific obligation and the construction check from the previous active geography.
        existing=row['reason'].split(' Check: ')[-1]
        row['reason']='Carry the existing signed geography into the marked course fits. Keep protected lake/coast, upland and basin roles while bounding candidate terrain to the named reaches. Existing control: '+existing
        row['authority']=auth
    for k in sorted(uncarried-set(r['obligation_id'] for r in old_carry['rows'])):
        dec['accept'].append(dict(obligation_id=k,reason=lp[k]['decision']+' Use the signed native graph and report physical coverage independently.',authority=auth))
    assert set(check['blocking'])|{'SHEET-NOT-COVERED:arisca_ulthwain'}=={r['obligation_id'] for r in dec['accept']}
    write('OBLIGATIONS.json',dec)


def verify_inputs():
    proof=declared.record()
    manifest=read(HERE/'BINDING_INPUTS.json')
    assert proof['declaration']['binding_inputs_sha256']==digest(HERE/'BINDING_INPUTS.json')
    assert proof['registry_sha256']==manifest['registry_sha256']==digest(REGISTRY)
    for rel,sha in manifest['files'].items():
        assert digest(ROOT/rel)==sha,rel
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    prepare(p.parse_args().data)
