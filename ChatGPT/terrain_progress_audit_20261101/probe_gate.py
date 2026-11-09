"""Tiny real-file gate probes using retained synthetic fixture; no terrain run."""
from pathlib import Path
import copy, hashlib, json, sys, time
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'v3_new_world/modeling/scripts'))
import s13_complete_v10 as C
out=Path(__file__).parent
fixture=root/'ChatGPT/world_model/evidence/LP_R04_20261025/earth_lifecycle_members_20261031'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
cfg0=read(fixture/'contract.json'); proof0=read(fixture/'comparison.json')
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
family='plains/rolling_dendritic';results=[];started=time.perf_counter()
def check(name, mutate):
    cfg,proof=copy.deepcopy(cfg0),copy.deepcopy(proof0)
    mutate(cfg,proof)
    proof['reference_set_sha256']=digest(cfg['families'])
    pp=out/'probe_comparison.json';pp.write_text(json.dumps(proof),encoding='utf-8')
    cfg['stages']['stageF']['before']=dict(path=str(pp),sha256=C.sha256_file(pp))
    cp=out/'probe_contract.json';cp.write_text(json.dumps(cfg),encoding='utf-8')
    try:
        C.earth_reference_evidence(cp,'stageF','before',['engineering-fixture'],input_hashes=proof0['input_hashes'],project=root)
        results.append(dict(case=name,admitted=True))
    except (ValueError,KeyError) as e:
        results.append(dict(case=name,admitted=False,reason=str(e)))
check('positive synthetic fixture with JSON as imagery and boolean reviews',lambda c,p:None)
check('five references',lambda c,p:c['families'][family].pop())
check('thirteen references',lambda c,p:c['families'].__setitem__(family,c['families'][family]+copy.deepcopy(c['families'][family])+[copy.deepcopy(c['families'][family][0])]))
check('inadequate declared 500 km effective resolution',lambda c,p:c['families'][family][0].update(effective_resolution_m=500000))
check('unresolved incompatible datum string',lambda c,p:c['families'][family][0].update(vertical_datum='UNRESOLVED INCOMPATIBLE DATUM'))
check('boolean-only empty metrics refused',lambda c,p:p['comparisons'][family]['ref0'].update(metrics={}))
check('truthy nonmeasurement metrics admitted',lambda c,p:p['comparisons'][family]['ref0'].update(metrics={'not_a_measurement':True},topology={'not_a_measurement':True}))
check('wrong command binding',lambda c,p:p.update(command_sha256='0'*64))
report=dict(scope='Synthetic gate behavior only; no real bank/terrain admission',seconds=time.perf_counter()-started,producer_sha256=C.sha256_file(C.__file__),results=results)
(out/'gate_probe_results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
