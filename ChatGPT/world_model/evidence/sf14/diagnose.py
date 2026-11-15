"""Trace complete unreachable boundaries and separate boxes from edge grades."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from scipy.ndimage import label
    from world_model import drainage_contracts as dc
    H=D.parent/'hg14';C=D.parent/'cg14/probe_r3/out';cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');hist=read(C/'REPORT.json')
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    old=load(C/'FIELDS.npz');saved=load(H/'focused_r1/out/REFUSAL_INPUTS.npz');cert=load(H/'checks_r2/out/FEASIBILITY.npz')
    assert sha(H/'focused_r1/out/REFUSAL_INPUTS.npz')==read(H/'verify_r2/out/VERIFY.json')['refusal_inputs_sha256']
    assert sha(H/'checks_r2/out/FEASIBILITY.npz')==read(H/'checks_r2/out/IDENTITY.json')['feasibility_sha256']
    for rel,digest in hist['code'].items():assert sha(a.root/rel)==digest,rel
    origins={'old':old['initial_m'],'new':saved['origin']};ports=saved['ports'];fixed=saved['fixed'];ref=old['requested_carved_m'];cap=hist['generation']['witness']['maximum_request_error_m'];h,w=shape=ports.shape
    g=tuple(np.asarray(saved['geometry_'+k],float) for k in ('gyy','gxy','gyx','gxx'));vectors=tuple(v.ravel() for v in g)
    boxes={};payload={};reports={}
    for name,z in origins.items():
        pl,ph=dc._rounded_interval(z.astype(float)-saved['down_m'],z.astype(float));pl[fixed]=ph[fixed]=z[fixed]
        lo,hi=dc._rounded_interval(np.maximum(pl.astype(float),ref.astype(float)-cap),np.minimum(ph.astype(float),ref.astype(float)+cap))
        boxes[name]=(lo,hi);payload.update({name+'_physical_lower':pl,name+'_physical_upper':ph,name+'_lower':lo,name+'_upper':hi})
    for boxname,(lo,hi) in boxes.items():
        for originname,z in origins.items():
            name=boxname+'_box_'+originname+'_drops';level,r,order,drop=dc._interval_flood(z.ravel(),lo.ravel(),hi.ravel(),ports.ravel(),vectors,h,w,.005)
            payload.update({name+'_'+k:v.reshape(shape) for k,v in dict(level=level,receiver=r,drop=drop).items()})
            reports[name]=dict(reachable_cells=len(order),blocked_cells=z.size-len(order),selected_terrain=False,original_case=boxname==originname)
    assert reports['old_box_old_drops']['blocked_cells']==0 and reports['new_box_new_drops']['blocked_cells']==3034
    name='new_box_new_drops';level=payload[name+'_level'];r=payload[name+'_receiver'];blocked=~np.isfinite(level);reachable=~blocked;lo,hi=boxes['new'];z=origins['new']
    prefix='required_physical_and_historical_error'
    assert np.array_equal(level,cert[prefix+'_floor']) and np.array_equal(r,cert[prefix+'_receiver'])
    labels,count=label(blocked,np.ones((3,3),np.uint8));payload['blocked_components']=labels
    source=np.full(z.size,-1,np.int32)
    for node in np.argsort(level.ravel()):
        if not reachable.ravel()[node]:continue
        parent=r.ravel()[node]
        source[node]=node if parent<0 or level.ravel()[node]==lo.ravel()[node] else source[parent]
    assert np.all(source[reachable.ravel()]>=0);payload['reachable_lower_source']=source.reshape(shape)
    yy,xx=np.indices(shape);edges=[]
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not(dy or dx):continue
            s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)));t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            crossing=blocked[s]&reachable[t];cy,cx=yy[s][crossing],xx[s][crossing];py,px=cy+dy,cx+dx
            length=np.hypot(dy*g[0][cy,cx]+dx*g[2][cy,cx],dy*g[1][cy,cx]+dx*g[3][cy,cx])*1000
            fall=z[cy,cx].astype(float)-z[py,px];drop=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
            need=np.array([dc._inward_up(p,d) for p,d in zip(level[py,px],drop)],np.float32);need=np.maximum(need,lo[cy,cx])
            assert np.all(need>hi[cy,cx])
            for k in range(len(cy)):
                y,x=int(cy[k]),int(cx[k]);parent=int(py[k]*w+px[k]);src=int(source[parent]);sy,sx=divmod(src,w)
                edges.append(dict(child=y*w+x,parent=parent,component=int(labels[y,x]),required=float(need[k]),upper=float(hi[y,x]),
                    deficit=float(need[k])-float(hi[y,x]),drop=float(drop[k]),origin_fall=float(fall[k]),lower_source=src,
                    upper_is_physical=bool(hi[y,x]==payload['new_physical_upper'][y,x]),upper_is_reference=bool(hi[y,x]==dc._rounded_interval(np.array([ref[y,x]-cap],float),np.array([ref[y,x]+cap],float))[1][0]),
                    source_fixed=bool(fixed[sy,sx]),source_lower_is_physical=bool(lo[sy,sx]==payload['new_physical_lower'][sy,sx])))
    components=[]
    for k in range(1,count+1):
        ids=np.flatnonzero(labels.ravel()==k);es=[e for e in edges if e['component']==k];ys,xs=np.divmod(ids,w)
        components.append(dict(id=k,cells=len(ids),fixed_cells=int(fixed.ravel()[ids].sum()),core_cells=int(old['measurement_mask'].ravel()[ids].sum()),
            bbox_yx=[int(ys.min()),int(xs.min()),int(ys.max()),int(xs.max())],boundary_edges=len(es),minimum_boundary_deficit_m=min(e['deficit'] for e in es),
            maximum_boundary_deficit_m=max(e['deficit'] for e in es),physical_ceiling_edges=sum(e['upper_is_physical'] for e in es),reference_ceiling_edges=sum(e['upper_is_reference'] for e in es),
            fixed_floor_source_edges=sum(e['source_fixed'] for e in es),lower_sources=len(set(e['lower_source'] for e in es))))
    np.savez_compressed(a.out/'DIAGNOSIS.npz',**payload)
    save(a.out/'REPORT.json',dict(passed=True,cells=z.size,blocked_cells=int(blocked.sum()),components=components,boundary_edges=edges,cases=reports,
        arrays_sha256=sha(a.out/'DIAGNOSIS.npz'),failed_inputs_sha256=sha(H/'focused_r1/out/REFUSAL_INPUTS.npz'),historical_fields_sha256=sha(C/'FIELDS.npz'),
        original_reference_cap_m=cap,code=hist['code'],counterfactuals_only=True,scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
