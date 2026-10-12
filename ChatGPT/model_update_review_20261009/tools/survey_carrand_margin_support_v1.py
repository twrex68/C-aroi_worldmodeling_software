"""Whole-native margin membership and exact range-boundary support inventory."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members
PROFILE=PKG/'profiles/carrand_margin_support_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    holes=read(cfg['inputs']['holes']);geom=read(cfg['inputs']['provinces']);dy,dx=geom['dy_km'],geom['dx_km']
    hr=holes['payloads']['membership'];assert file_identity(ROOT/hr['path'])['sha256']==hr['sha256']
    src=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls'),lake=(ROOT/cfg['inputs']['partition']['path'],'lake_id'),
        bits=(ROOT/cfg['inputs']['aux']['path'],'protect')))
    packed=Members(dict(hole=(ROOT/hr['path'],'packed_hole_enclosed')))
    h,w=src.shape;buf=None;consumed=origin=0;indices=[];hflags=[];boundary=[];range_cells=0;ordinary=0
    for y in range(0,h,64):
        stop=min(h,y+64);lo=max(0,y-1);hi=min(h,stop+1)
        if buf is not None:buf={k:a[lo-origin:].copy() for k,a in buf.items()}
        more=src.rows(hi-consumed);bits=packed.rows(hi-consumed)['hole']
        more['hole']=np.unpackbits(bits,axis=1,count=w,bitorder='little').astype(bool)
        buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};origin=lo;consumed=hi
        sl=slice(y-lo,stop-lo);cls=buf['cls'][sl]
        held=((buf['bits'][sl]&0xbf)>0)|np.isin(cls,(0,1,2,3))|(buf['lake'][sl]>0)
        own_hole=buf['hole'][sl];marg=((cls==11)&~held)|own_hole
        assert not (marg&held).any()
        yy,xx=np.nonzero(marg);indices.append(((yy+y)*w+xx).astype(np.int32));hflags.append(own_hole[marg])
        rm=buf['cls']==4;edge=(rm&~ndi.binary_erosion(rm,np.ones((3,3),bool)))[sl]
        yy,xx=np.nonzero(edge);boundary.append(((yy+y)*w+xx).astype(np.int32))
        range_cells+=int((cls==4).sum());ordinary+=int((marg&~own_hole).sum())
    src.close();packed.close()
    idx=np.concatenate(indices);hole=np.concatenate(hflags);edge=np.concatenate(boundary);del indices,hflags,boundary,buf,more
    checks=dict(all_range_cells_accounted=range_cells==2075984,exact_hole_total=int(hole.sum())==holes['accepted_cells'],
        sorted_unique_margin_indices=bool((np.diff(idx)>0).all()),sorted_unique_boundary_indices=bool((np.diff(edge)>0).all()))
    by,bx=np.divmod(edge,w);tree=cKDTree(np.column_stack((by*dy,bx*dx)))
    ties=[];distance_max=0.;max_box=0;plans={};bins={};columns=(w+127)//128
    for start in range(0,len(idx),4096):
        ids=idx[start:start+4096];yy,xx=np.divmod(ids,w)
        distance,near=tree.query(np.column_stack((yy*dy,xx*dx)),k=2,workers=1)
        tied=distance[:,1]-distance[:,0]<=1e-8;ties.extend(ids[tied].tolist())
        distance_max=max(distance_max,float(distance[:,0].max()))
        tid=(yy//128)*columns+xx//128
        for key in np.unique(tid):
            chosen=tid==key;rr,cc=divmod(int(key),columns);b=[rr*128,min(h,(rr+1)*128),cc*128,min(w,(cc+1)*128)]
            rec=plans.setdefault(int(key),dict(tile=int(key),bbox=b,cells=0,holes=0,maximum_nearest_distance_km=0.,ambiguous_cells=0))
            rec['cells']+=int(chosen.sum());rec['holes']+=int(hole[start:start+len(ids)][chosen].sum())
            rec['maximum_nearest_distance_km']=max(rec['maximum_nearest_distance_km'],float(distance[chosen,0].max()))
            rec['ambiguous_cells']+=int((chosen&tied).sum())
    for rec in plans.values():
        b=rec['bbox'];r=rec['maximum_nearest_distance_km'];py=int(np.ceil(r/dy))+2;px=int(np.ceil(r/dx))+2
        expanded=[max(0,b[0]-py),min(h,b[1]+py),max(0,b[2]-px),min(w,b[3]+px)]
        rec['complete_edt_bbox']=expanded;rec['complete_edt_rectangle_cells']=(expanded[1]-expanded[0])*(expanded[3]-expanded[2])
        max_box=max(max_box,rec['complete_edt_rectangle_cells'])
    checks['all_margin_cells_planned_once']=sum(r['cells'] for r in plans.values())==len(idx)
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_MARGIN_SUPPORT_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,margin_native_index=idx,hole_enclosed=hole,range_boundary_native_index=edge,
        candidate_tie_native_index=np.asarray(ties,np.int32))
    assert dest.stat().st_size<7*1024*1024,'Support payload exceeds per-job allowance'
    out=report.parent/'CARRAND_MARGIN_SUPPORT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],dy_km=dy,dx_km=dx,
        margin_cells=len(idx),ordinary_margin_cells=ordinary,hole_cells=int(hole.sum()),range_boundary_cells=len(edge),
        maximum_nearest_range_distance_km=distance_max,candidate_tie_cells=len(ties),
        maximum_complete_edt_rectangle_cells=max_box,tiles=[plans[k] for k in sorted(plans)],
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Exact original margin/hole membership and range-boundary set. KD-tree distances plan complete EDT context; tied donors and numerical fields are not yet certified. No crop-local nearest range is substituted.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
