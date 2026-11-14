"""Reuse rss12 ndarray backing-store census on the scoped requested-path route.

Temporary analytical input only. Call/return samples do not measure expression
temporaries or native workspace. The interval heap is separately counted from
its installed allocation formula; no full-size peak certification is claimed.
"""
import argparse,hashlib,json,sys,time
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
import l3_plains_stage_v144 as P
import l3_plains_stage_v141 as Geometry
import cearoi_noise_v1 as NZ
from world_model import drainage_contracts as C,district_descriptors_v5 as D,district_descriptors_v4 as D4
from world_model.tests.test_district_carver import fixture
from world_model.tests.test_inland_execution import scope_for
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_witness_construction import TARGETS,CONSTRUCTION,raw_oracle
TARGETS=dict(TARGETS,relief_1km_mw_m=50.)
files={str(Path(m.__file__).resolve()) for m in (P,NZ,C,D,D4,Geometry)}
retained={};peaks={};flood_entries=0

def trace(cursor,event,arg):
    global flood_entries
    if cursor.f_code.co_filename not in files:return None
    if event not in ('call','return'):return trace
    roots={};labels={};visited=set()
    def collect(value,label,depth=0):
        if isinstance(value,np.ndarray):
            root=value
            while isinstance(root.base,np.ndarray):root=root.base
            roots[id(root)]=root;labels.setdefault(id(root),[]).append(label)
        elif depth<4 and isinstance(value,(dict,list,tuple)) and id(value) not in visited:
            visited.add(id(value))
            for k,v in (value.items() if isinstance(value,dict) else enumerate(value)):
                collect(v,label+'.'+str(k),depth+1)
    collect(retained,'adapter_retained')
    chain=cursor
    while chain:
        if chain.f_code.co_filename in files:
            for name,value in chain.f_locals.items():collect(value,chain.f_code.co_name+'.'+name)
        chain=chain.f_back
    if event=='return':collect(arg,'return')
    kind='flood_entry' if cursor.f_code.co_name=='flood' and event=='call' else 'python_call_return'
    if kind=='flood_entry':flood_entries+=1
    total=sum(v.nbytes for v in roots.values())
    if total>peaks.get(kind,{}).get('visible_bytes',-1):
        peaks[kind]=dict(visible_bytes=total,function=cursor.f_code.co_name,event=event,
            arrays=[dict(names=labels[k],shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes) for k,v in roots.items()])
    return trace

z,authored,context,ports=fixture(121);f=frame(z.shape);scope=scope_for(f);fixed=authored|context
retained.update(baseline=z,authored=authored,context=context,ports=ports,fixed=fixed)
started=time.perf_counter();before=sys.gettrace();sys.settrace(trace)
try:
    result,stages,generation=P.carve_reference_district_feasible(z,authored,context,ports,TARGETS,
        seed=9,taper_m=250.,enabled=True,metric_frame=f,execution_scope=scope,construction=CONSTRUCTION)
    retained.update(result=result,stages=stages)
    mask=P.district_control_distance(authored,context,f)>=250.;retained['measurement_mask']=mask
    summaries={name:D.generated_metric_summary(field,mask,f,execution_scope=scope) for name,field in
        (('initial',stages['initial_m']),('carved',stages['carved_m']),('final',result))}
finally:sys.settrace(before)
assert raw_oracle(result,ports)==z.size and np.array_equal(result[fixed],z[fixed])
assert np.all(result<=stages['initial_m']) and np.all(stages['initial_m'].astype(float)-result<=CONSTRUCTION['max_cut_m'])
assert all(s['complete_contributor_support'] for s in summaries.values()) and flood_entries>0
assert generation['initial_witness']['error_search_iterations']>0 and flood_entries>4
full=11864181
report=dict(passed=True,shape=list(z.shape),cells=z.size,flood_entries=flood_entries,peaks=peaks,
    seconds_with_tracing=time.perf_counter()-started,
    search_iterations={k:generation[k]['error_search_iterations'] for k in ('initial_witness','witness')},
    requested_relief_m=50.,
    full_size_projection=dict(cells=full,visible_call_return_bytes=int(np.ceil(peaks['python_call_return']['visible_bytes']/z.size*full)),
        flood_entry_visible_plus_named_kernel_bytes=int(np.ceil(peaks['flood_entry']['visible_bytes']/z.size*full))+141*full,
        named_kernel_bytes_per_cell=141),
    complete_memory_upper_bound=False,full_size_measured=False,terrain_candidate_saved=False,layouts=0,
    exclusions=['Arrays between call/return observations','Objects other than ndarray/dict/list/tuple',
        'Native tree/FFT/filter/descriptor workspace and expression temporaries',
        'Different full-size channel/frontier populations','Runtime/compiler and publication workspaces'],
    code={str(Path(m.__file__).relative_to(a.root).as_posix()):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (P,NZ,C,D,D4,Geometry)})
(a.out/'MEMORY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
