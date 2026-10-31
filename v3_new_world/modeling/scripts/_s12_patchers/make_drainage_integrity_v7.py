"""Selected post-fit closure repair in the installed integrity line.
REUSE CHECK: v6 hybrid_flood already owns bounded breach/fill; extend its trigger
and use existing E4 fill plus durable Stage D publication, not a rival solver.
Derivation/scope: LP_LONE225_CARVE_REVIEW_RESULT_2026-10-30.md, repair follow-up.
"""
import ast,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
HELPER=r'''
def repair_selected(a):
    """Local post-fit repair only; complete source feature and two-context proof.
    Trigger the inherited flood only at the selected connected closed basin.
    A repaired breach may join a downstream basin; repeat on that connected
    residual, always against the ORIGINAL height/cut/fill bounds. Do not infer
    whole-catchment acceptance from a local escape to the context boundary.
    """
    import hashlib,os
    import l3_mountain_lem_v63 as D
    import l3_drainage_integrity_v6 as PARENT
    def sha(path):
        h=hashlib.sha256()
        with Path(path).open('rb') as f:
            for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
        return h.hexdigest()
    out=Path(a.out)
    if out.exists() or not a.field or not a.raw_heights or not a.domain:
        raise SystemExit('REFUSED v7: fresh output, field, raw heights and domain required')
    before=np.load(a.heights,mmap_mode='r');raw=np.load(a.raw_heights,mmap_mode='r');dom=np.load(a.domain,mmap_mode='r')
    assert before.shape==raw.shape==dom.shape and before.dtype==np.float32
    sy,sx=a.repair_point;assert 0<=sy<before.shape[0] and 0<=sx<before.shape[1]
    field=Path(a.field)/f'{a.slug}_uplift_field.npz'
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];prot=f['protect'];minimum=f['source_minimum_land_height_m'];ceiling=f['ceiling']
        fixed=f['source_fixed_bank']|f['source_selected_water']|f['source_valley_active']|f['outlets']
    labels,n=ndimage.label(cls==cls[sy,sx],np.ones((3,3),bool));ident=int(labels[sy,sx]);obj=ndimage.find_objects(labels)[ident-1]
    assert cls[sy,sx] in MOUNTAIN_CLS and a.repair_pad>1
    geometry=SGEO.sheet_geom(a.slug,*before.shape);runs=[];start=time.perf_counter()
    for pad in (a.repair_pad,2*a.repair_pad):
        y0=max(0,obj[0].start-pad);y1=min(before.shape[0],obj[0].stop+pad);x0=max(0,obj[1].start-pad);x1=min(before.shape[1],obj[1].stop+pad)
        sl=np.s_[y0:y1,x0:x1];base=np.asarray(before[sl],float);rr=np.asarray(raw[sl],float);H,W=base.shape;ly,lx=sy-y0,sx-x0
        edge=np.zeros(base.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;water=np.isin(cls[sl],(0,1,2))|(lake[sl]>0)
        seeds=edge|water;locked=prot[sl]|fixed[sl]|~dom[sl]|water|(cls[sl]==3)|edge
        region=np.ones(base.shape,bool);raw_depth=D._fill_from_edge(rr,region)-rr
        assert raw_depth[ly,lx]<.01,'Selected closure already exists in raw growth'
        cap=np.where(np.isin(cls[sl],MOUNTAIN_CLS),a.mountain_max_cut,a.max_cut)
        floor=np.maximum(np.minimum(base,LAND_MIN_M),base-cap);floor=np.where(np.isfinite(minimum[sl]),np.maximum(floor,minimum[sl]),floor)
        args=(base.ravel(),seeds.ravel().astype(np.uint8),locked.ravel().astype(np.uint8),floor.ravel(),H,W,geometry.kernel_params(y0,x0),EPS_PER_KM/1000,1e9,float(a.max_fill),a.max_breach_km*1000)
        if not runs:
            ptest=base.ravel().copy();ntest=base.ravel().copy();sz=min(H*W,PATH_MAX)
            rp=PARENT.hybrid_flood(ptest,*args,np.empty(sz,np.int32),np.empty(sz,float))
            rn=hybrid_flood(ntest,*args,np.empty(sz,np.int32),np.empty(sz,float))
            assert rp==rn and np.array_equal(ptest,ntest),'Disabled-trigger parent regression'
        current=base.copy();history=[]
        for iteration in range(H*W):
            if time.perf_counter()-start>120:raise RuntimeError('Selected repair time stop')
            dep=D._fill_from_edge(current,region)-current
            if dep[ly,lx]<.01:break
            lab,count=ndimage.label(dep>.01,np.ones((3,3),bool));trigger=lab==lab[ly,lx]
            assert not (trigger&edge).any(),'Selected basin reaches context boundary'
            previous=current.copy();sz=min(H*W,PATH_MAX)
            result=hybrid_flood(current.ravel(),*args,np.empty(sz,np.int32),np.empty(sz,float),trigger.ravel())
            current=current.astype(np.float32).astype(float);delta=current-base;changed=delta!=0
            assert not (changed&locked).any() and not (changed&edge).any()
            assert (delta<=a.max_fill+1e-3).all() and (current>=floor-1e-3).all()
            upper=np.where(np.isfinite(ceiling[sl]),np.maximum(base,ceiling[sl]),np.inf)
            assert (current[changed]<=upper[changed]+1e-3).all()
            history.append(dict(iteration=iteration,trigger_cells=int(trigger.sum()),kernel=[int(v) for v in result],changed=int(changed.sum())))
            if np.array_equal(previous,current):raise RuntimeError('Unresolved closure: no further bounded progress')
        dep=D._fill_from_edge(current,region)-current;assert dep[ly,lx]<.01
        yy,xx=np.where(current!=base);values=current[yy,xx].astype(np.float32);points=np.column_stack((yy+y0,xx+x0)).tolist()
        runs.append(dict(pad_cells=pad,bbox=[y0,x0,y1,x1],history=history,points=points,values=values.tolist(),before=base[yy,xx].tolist(),
            target_before_m=float(base[ly,lx]),target_after_m=float(current[ly,lx]),closure_after_m=float(dep[ly,lx]),
            initial_closure_m=float((D._fill_from_edge(base,region)-base)[ly,lx]),raw_closure_m=float(raw_depth[ly,lx])))
    assert runs[0]['points']==runs[1]['points'] and runs[0]['values']==runs[1]['values'],'Context-sensitive repair refused'
    q=runs[0];dy=np.array(q['points'],int);result=np.array(before,copy=True);result[dy[:,0],dy[:,1]]=np.array(q['values'],np.float32)
    out.mkdir();height=out/f'{a.slug}_elev_integrity.npy'
    D._publish_durable_v50(height,lambda f:np.save(f,result,allow_pickle=False))
    report=dict(producer=Path(__file__).name,mode='SELECTED_POSTFIT_CLOSURE_REVIEW',terrain_accepted=False,slug=a.slug,point=[sy,sx],
        input_sha256={str(Path(p).resolve()):sha(p) for p in (a.heights,a.raw_heights,a.domain,field)},output_sha256=sha(height),
        parameters=dict(max_fill_m=a.max_fill,max_cut_m=a.max_cut,mountain_max_cut_m=a.mountain_max_cut,max_breach_km=a.max_breach_km),
        runs=runs,changed_cells=len(q['points']),disabled_trigger_parent_bit_exact=True,two_contexts_bit_exact=True,seconds=time.perf_counter()-start,
        limitations='Repairs only the selected connected closure; not whole-sheet integrity, final catchment acceptance or erosion recalibration.')
    with (out/'integrity.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('mode','changed_cells','disabled_trigger_parent_bit_exact','two_contexts_bit_exact','seconds')}))

'''
def main():
    raw=(HERE/'l3_drainage_integrity_v6.py').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='c2d3ef49e4cb3f46f69cafdb55fb242852b54c9f8c6ea71279263c5d67547a31'
    parent=raw.decode('utf-8').replace('\r\n','\n');body=parent;edits=[]
    def once(old,new):
        nonlocal body
        assert body.count(old)==1,old[:70]
        body=body.replace(old,new,1);edits.append((old,new))
    once('#!/usr/bin/env python3\n','#!/usr/bin/env python3\n# v7: optional selected post-fit closure; default v6 scientific path preserved.\n')
    once('max_breach_m, path, spath):','max_breach_m, path, spath, repair_trigger=None):')
    once('            if locked[nb] == 0 and z[nb] < z[c]:','            if (repair_trigger is None or repair_trigger[nb]) and locked[nb] == 0 and z[nb] < z[c]:')
    once('def main():\n',HELPER+'def main():\n')
    once('    a = ap.parse_args()\n','    ap.add_argument("--repair-point", nargs=2, type=int, help="v7: selected post-fit closure in full-sheet coordinates")\n    ap.add_argument("--repair-pad", type=int, default=48)\n    ap.add_argument("--raw-heights")\n    ap.add_argument("--domain")\n    a = ap.parse_args()\n    if a.repair_point is not None:\n        return repair_selected(a)\n')
    # Avoid durable numba-cache publication for this small review extension; arithmetic is unchanged.
    old='@njit(cache=True)';assert body.count(old)==2
    body=body.replace(old,'@njit(cache=False)');ast.parse(body)
    reverse=body.replace('@njit(cache=False)',old)
    for old,new in reversed(edits):reverse=reverse.replace(new,old,1)
    assert reverse==parent
    target=HERE/'l3_drainage_integrity_v7.py';assert not target.exists()
    target.write_text(body,encoding='utf-8',newline='\n')
    print(hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
