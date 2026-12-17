"""Joint relief diagnostic with shared extent92 measurement routines."""
from pathlib import Path
import argparse,os,json,hashlib,traceback,sys
import numpy as np
from scipy import ndimage as nd
from heapq import heappush,heappop
from numba import njit
from world_model.obligations import declared
from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric

p=argparse.ArgumentParser()
for a in ('root','work','out'):p.add_argument('--'+a,type=Path)
out=p.parse_args().out
out.mkdir()
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
E=Path(__file__).resolve().parent.parent
R=Path(os.environ['CEAROI_ROOT'])
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(file):return json.loads(file.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,indent=1),encoding='utf8')
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
rec=E.parent/'obligations/records'
auth=read(rec/'lp_geography_20261216/scope.json')
assert digest(R/auth['source'])==auth['sha256']
reg=read(rec/'lp_authored_rivers_20261215/registration.json')
M=np.array(reg['map_xy1_to_source_xy'])
transform=R/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
assert digest(transform)=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
tr=NativeTransform.from_json(transform)
hood=np.ones((3,3),bool)
offset=np.array([(a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b])


import csv
base=E/'nest110/nested_r1/out'
second=E/'nest110/distance_r1/out'
inputs=read(base/'inputs.json')
other=read(second/'inputs.json')
for key,value in inputs.items():
    for field,record in value.items():
        if field=='sediment':assert np.allclose(record,other[key][field],atol=1e-9,rtol=0)
        else:assert record==other[key][field]
rows=[]
for name,info in inputs.items():
    for f in [1,2,4]:
        key=f'{name}_{f}_'
        with np.load(base/(key+'base.npz')) as b,np.load(second/(key+'base.npz')) as c:
            assert all(np.array_equal(b[k],c[k]) for k in b.files)
            y,x,h,a,pin=(b[k] for k in ['y','x','h','a','pin'])
        ids=np.array(info['sites']);d=np.array(info['dirs'])
        ports=[np.flatnonzero((y==v*f)&(x==w*f)).item() for v,w in info['ports']]
        areas=a.copy();areas[ports]+=info['water']
        cell=y*100000+x;order=np.argsort(cell)
        sy,sx=offset[d].T
        banks=cell[ids,None]+np.array([-1,1])*((sx*100000-sy)*f)[:,None]
        ii=order[np.searchsorted(cell[order],banks)]
        assert np.array_equal(cell[ii],banks)
        def span(z):
            return np.minimum(z[ii[:,0]],z[ii[:,1]])-z[ids]
        stats=dict(name=name,factor=f,n=len(ids),base=float(np.mean(span(h)>=1)),initial_p90=float(np.percentile(span(h),90)),inlet_min=float(min(info['water'])))
        for mode in ['local','shared','bypass','distance']:
            folder=second if mode=='distance' else base
            with np.load(folder/(key+mode+'.npz')) as b:
                z,r,acc=(b[k] for k in ['z','r','acc'])
            donor=r>=0;target=r[donor];sink=np.flatnonzero(~donor).item()
            assert [y[sink]/f,x[sink]/f]==info['outlet'] and z[sink]==info['stage']
            assert np.array_equal(h[pin],z[pin]) and (z[donor]>z[target]).all()
            assert np.maximum(abs(y[donor]-y[target]),abs(x[donor]-x[target])).max()==1
            assert np.allclose(acc,areas+np.bincount(target,acc[donor],minlength=len(h)),rtol=1e-10)
            assert abs(acc[sink]-info['km2'])<1e-6
            with open(folder/'results.csv') as handle:
                row,=[v for v in csv.DictReader(handle) if v['source']==name and int(v['factor'])==f and v['mode']==mode and v['step']=='10' and v['group']=='fixed']
            inflow=0 if mode=='local' else np.sum(info['sediment'])
            assert abs(np.dot(h-z,a)+inflow-float(row['outflow']))<1e-5
            stats[mode]=float(np.mean(span(z)>=1))
            assert abs(stats[mode]-float(row['both1']))<1e-10
            stats[mode+'_stored']=float(row['deposited'])
            if mode=='local':unfed=z
            if mode=='shared':
                shared=z
                stats['transfer_changed']=int(np.sum(abs(shared-unfed)>1e-6))
                stats['transfer_max']=float(np.max(abs(shared-unfed)))
                stats['floor_change_p90']=float(np.percentile(h[ids]-z[ids],90))
            if mode=='distance' and f==1:assert np.allclose(shared,z,rtol=0,atol=1e-7)
        rows.append(stats)
        with open(out/'audit.csv','w',newline='') as handle:
            writer=csv.DictWriter(handle,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
assert len(rows)==15


