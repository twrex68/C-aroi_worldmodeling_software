"""Real-file engineering checks of the existing Earth lifecycle, not a bank.
REUSE CHECK: extends earth_reference_lifecycle_check_20261031's before/after
fixtures. No mocked filesystem and no terrain/reference acceptance. The same
six-reference fixture tests container/member identity and actual mask coverage.
"""
import copy, hashlib, json, os, time
from pathlib import Path
import numpy as np
import s13_complete_v9 as OLD
import s13_complete_v10 as C

def run():
    started=time.perf_counter()
    root=Path(os.environ['CEAROI_PROJECT'])
    out=root/'ChatGPT/world_model/evidence/LP_R04_20261025/earth_lifecycle_members_20261031'
    out.mkdir(); results=[]
    def save(name, value):
        p=out/name
        with p.open('w',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
        return p
    asset=lambda p:dict(path=str(p),sha256=C.sha256_file(p))
    digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    labels=np.ones((6,6),np.int32);affected=np.ones((6,6),bool)
    arrays={f'dem{i}':np.arange(36,dtype=np.float64).reshape(6,6)*(i+1) for i in range(6)}
    arrays.update(labels=labels,affected=affected,duplicate=arrays['dem0'].copy())
    payload=out/'numeric_members.npz'
    with payload.open('xb') as f:np.savez(f,**arrays);f.flush();os.fsync(f.fileno())
    def member(key):
        a=arrays[key];header=json.dumps(dict(shape=list(a.shape),dtype=a.dtype.str),sort_keys=True).encode()
        return dict(**asset(payload),member=key,array_sha256=hashlib.sha256(header+b'\0'+a.tobytes()).hexdigest())
    # Ancillary content is explicitly a structural fixture, never geographic imagery.
    image=save('ancillary.json',dict(engineering_fixture=True))
    family='plains/rolling_dendritic';cmd=['engineering-fixture'];generation='fixture'
    refs=[dict(id=f'ref{i}',example_key=f'place{i}',source_url='https://example.test',bounds_wgs84=[i*2,0,i*2+1,1],
        vertical_datum='synthetic',native_resolution_m=25,effective_resolution_m=75,
        family_match='synthetic fixture',limitations='not geographic qualification',geographic_region=f'region{i%3}',
        high_fidelity_reviewed=True,dem=member(f'dem{i}'),scientific_image=asset(image)) for i in range(6)]
    inventory=dict(schema='earth-family-inventory-v1',generation_id=generation,stage='stageF',
        labels=member('labels'),family_codes={family:1},affected_counts={family:36},terrain=asset(payload))
    entries=[dict(usage_id=f'use{i}',generation_id=generation,stage='stageF',family=family,reference_id=r['id'],
        example_key=r['example_key'],bounds_wgs84=r['bounds_wgs84'],transform_id=f'nonaffine{i}',status='planned') for i,r in enumerate(refs)]
    ledger=dict(schema='earth-reference-usage-v1',entries=entries)
    process={k:'engineering fixture' for k in ('geological_context','structure_and_lithology','climate_and_water',
        'process_sequence','sediment_sources_and_sinks','boundary_conditions','time_and_length_scales','resolution_limits','primary_sources')}
    row=dict(generation_id=generation,families=[family],coverage_reviewed=True,affected_mask=member('affected'),process_model=process,
        seed_adaptation={family:dict(reference_ids=[r['id'] for r in refs],exact_copy=False,transform='fixture',
        geography_binding='fixture',reuse_limits='explicitly assessed',selection_rationale='fixture')})
    contract=dict(schema='earth-reference-lifecycle-v1',families={family:refs},stages={'stageF':row})
    comparisons={r['id']:dict(matched_physical_scale=True,matched_effective_resolution=True,metrics={'test':1},
        topology={'test':1},visual_reviewed=True,morphology_pass=True,comparison_image=asset(image)) for r in refs}
    proof=dict(stage='stageF',phase='before',command_sha256=digest(cmd),terrain=[asset(payload)],
        input_hashes={str(payload):C.sha256_file(payload)},comparisons={family:comparisons},
        seed_transformation_checks={family:dict(passed=True,method='fixture',measurements={'test':1},cross_region_repetition_checked=True)},
        output_artifacts={str(payload):C.sha256_file(payload)})
    original=(contract,inventory,ledger,proof)
    def check(name,mutate=lambda *a:None,expected=False,phase='before'):
        cfg,inv,use,pre=copy.deepcopy(original);mutate(cfg,inv,use,pre);r=cfg['stages']['stageF']
        r['family_inventory']=asset(save('inventory.json',inv));r['reference_usage_ledger']=asset(save('usage.json',use))
        pre['phase']=phase;pre['reference_set_sha256']=digest(cfg['families'])
        pre.setdefault('reuse_assessment',dict(overlapping_uses=[],rationale='no intersecting source footprints'))
        pre['reuse_assessment']['ledger_sha256']=r['reference_usage_ledger']['sha256']
        pp=save('comparison.json',pre);r['before']=asset(pp);r['after']=dict(path=str(pp))
        cp=save('contract.json',cfg)
        try:
            C.earth_reference_evidence(cp,'stageF',phase,cmd,
                outputs=pre['output_artifacts'] if phase=='after' else None,
                input_hashes=original[3]['input_hashes'] if phase=='before' else None,project=root)
            admitted=True;reason='passed'
        except (ValueError,KeyError) as exc:admitted=False;reason=str(exc)
        assert admitted==expected,(name,reason)
        results.append(dict(name=name,expected_admission=expected,reason=reason))
    check('six distinct verified members in one NPZ',expected=True)
    check('complete post lifecycle',expected=True,phase='after')
    check('opaque inventory refused',lambda c,i,u,p:i.clear())
    check('wrong family counts refused',lambda c,i,u,p:i['affected_counts'].update({family:35}))
    check('uncovered affected cells refused',lambda c,i,u,p:i['family_codes'].update({family:2}))
    check('opaque ledger refused',lambda c,i,u,p:u.clear())
    check('omitted current use refused',lambda c,i,u,p:u['entries'].pop())
    check('missing member refused',lambda c,i,u,p:c['families'][family][0]['dem'].update(member='absent'))
    check('member content hash mismatch refused',lambda c,i,u,p:c['families'][family][0]['dem'].update(array_sha256='0'*64))
    check('identical data under another member refused',lambda c,i,u,p:c['families'][family][1].update(dem=member('duplicate')))
    check('outside source geography refused',lambda c,i,u,p:u['entries'][0].update(bounds_wgs84=[-1,0,1,1]))
    check('unreported retained overlap refused',lambda c,i,u,p:u['entries'].append(dict(u['entries'][0],usage_id='prior',generation_id='prior',status='retained')))
    def allowed_overlap(c,i,u,p):
        u['entries'].append(dict(u['entries'][0],usage_id='prior',generation_id='prior',status='retained'))
        p['reuse_assessment']=dict(overlapping_uses=[['prior','use0']],rationale='Adapted reuse explicitly recorded; final novelty still required')
    check('assessed reuse is not categorically banned',allowed_overlap,True)
    check('exact copy still refused',lambda c,i,u,p:c['stages']['stageF']['seed_adaptation'][family].update(exact_copy=True))
    check('red morphology still refused',lambda c,i,u,p:p['comparisons'][family]['ref0'].update(morphology_pass=False),phase='after')
    check('wrong command still refused',lambda c,i,u,p:p.update(command_sha256='0'*64))
    check('unknown broad family still refused',lambda c,i,u,p:c['stages']['stageF'].update(families=['plains']))
    # Leave the positive fixture on disk, not the last deliberate malformed case.
    check('retained positive fixture',expected=True)
    assert C.EARTH_TERRAIN_SUBCLASSES['plains'][1:]==OLD.EARTH_TERRAIN_SUBCLASSES['plains']
    report=dict(status='ENGINEERING_REAL_FILE_GATE_CHECKS_NOT_REFERENCE_QUALIFICATION',checks=results,
        seconds=time.perf_counter()-started,producer_sha256=C.sha256_file(C.__file__),script_sha256=C.sha256_file(__file__),
        terrain_attempts=0,limitations=['No naturalness, imagery interpretation, seed consumption or morphology acceptance inferred.'])
    save('READBACK.json',report);print(json.dumps(report),flush=True)

if __name__=='__main__':run()
