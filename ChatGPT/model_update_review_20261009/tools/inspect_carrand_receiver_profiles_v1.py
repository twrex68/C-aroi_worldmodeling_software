"""Inspect inherited R136 geometry/bed metadata for the newly selected receivers."""
from pathlib import Path
import collections
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_receiver_profiles_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    binding=load_json(paths['bindings']);ids={v['id'] for v in binding['features']};records={};kinds=collections.Counter();keys=collections.Counter();examples=[]
    with paths['control'].open(encoding='utf-8') as f:
        for key,v in inv.JsonStream(f).events():
            if key!='features' or v['id'] not in ids:continue
            kinds[v['kind']]+=1;keys.update(v.keys());rc=v.get('r136_2c',{})
            records[v['id']]=dict(id=v['id'],parent=v.get('joins'),keys=list(v),r136_2c=rc,kind=v['kind'],station_count=len(v.get('stations',[])),centreline_count=len(v.get('centreline_native',[])),length_km_measured=v.get('length_km_measured'))
            if len(examples)<6 and (v.get('joins') is None or v.get('joins') in records):examples.append(v)
    write_new_json(report,dict(passed=len(records)==3941,feature_count=len(records),kinds=dict(kinds),keys=dict(keys),examples=examples,summary_samples=[records[k] for k in sorted(records)[:10]],scope='Read-only inspection before preserving inherited profiles and parent joins.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
