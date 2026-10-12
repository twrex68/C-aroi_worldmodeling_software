"""Independent morphology, nearest-boundary and range-shape replay."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from inspect_carrand_source_support_v1 import member_crops
from verify_carrand_global_pass_support_v1 import packed_crops

PROFILE=PKG/'profiles/carrand_range_geometry_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    registry=read(cfg['inputs']['registry']);holes=read(cfg['inputs']['holes'])
    parts=[read(cfg['inputs'][f'part_{i}']) for i in range(1,7)]
    assert all(p['passed'] for p in parts)
    actual={r['range_id']:r for p in parts for r in p['ranges']}
    assert len(actual)==sum(len(p['ranges']) for p in parts)==len(registry['ranges'])
    ruled={r['range_id']:r for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    h,w=registry['native_shape'];z13=np.load(ROOT/cfg['inputs']['z13']['path'],mmap_mode='r',allow_pickle=False)
    checks={};measurements=[]
    for rec in registry['ranges']:
        rid=rec['range_id'];saved=arrays(actual[rid]['payload']);b=rec['bbox']
        box=[max(0,b[0]-64),min(h,b[1]+64),max(0,b[2]-64),min(w,b[3]+64)]
        cls=member_crops(ROOT/cfg['inputs']['partition']['path'],'cls',[box])[0]
        owner=member_crops(ROOT/cfg['inputs']['ranges']['path'],'owner',[box])[0]
        mask=(cls==4)&(owner==rid);del cls,owner
        y,x=np.nonzero(mask);gy,gx=y+box[0],x+box[2]
        checks[f'range_{rid}_all_members_and_global_statistics']=bool(np.array_equal(saved['native_index'],gy*w+gx) and
            len(y)==rec['cells'] and int(gy.sum())==rec['sum_y'] and int(gx.sum())==rec['sum_x'] and
            rec['family_counts']=={str(ruled[rid]['family_code']):len(y)})
        zbox=[max(0,box[0]-12),min(h,box[1]+12),max(0,box[2]-12),min(w,box[3]+12)]
        # Independent composition of the two morphology operations, wider halo.
        closed=ndi.minimum_filter(ndi.maximum_filter(np.asarray(z13[zbox[0]:zbox[1],zbox[2]:zbox[3]]),size=9),size=9)
        vals=closed[gy-zbox[0],gx-zbox[2]];del closed
        p=np.clip((vals-float(vals.min()))/max(float(vals.max())-float(vals.min()),1.),0,1)
        checks[f'range_{rid}_whole_closed_height_and_p']=bool(float(vals.min())==rec['closed_z13_min'] and
            float(vals.max())==rec['closed_z13_max'] and np.array_equal(p,saved['p']))
        fill=packed_crops(holes['payloads']['membership'],'packed_hole_enclosed',[box])[0]
        joined=mask|fill
        # The nearest zero must be on the adjacent exterior. A KD-tree is
        # independent of the producer's Euclidean distance transform.
        boundary=(~joined)&ndi.binary_dilation(joined,structure=np.ones((3,3),bool))
        tree=cKDTree(np.column_stack(np.nonzero(boundary)))
        distance,_=tree.query(np.column_stack((y,x)),workers=1)
        q=distance/max(float(distance.max()),1.)
        checks[f'range_{rid}_all_edge_distances_and_q']=bool(np.array_equal(q,saved['q']) and
            float(distance.max())==actual[rid]['maximum_edge_distance_pixels'])
        bnd=np.minimum.reduce([y+1,box[1]-box[0]-y,x+1,box[3]-box[2]-x])
        checks[f'range_{rid}_independent_larger_context_certificate']=bool((bnd>distance).all())
        family=ruled[rid]['family_code'];front=ruled[rid].get('front_bearing_deg')
        if front is not None:
            theta=np.deg2rad(front);proj=gy*-np.cos(theta)+gx*np.sin(theta)
            t=(proj-proj.min())/max(float(proj.max()-proj.min()),1.)
        else:t=None
        v=np.clip(q/.08,0,1);taper=v*v*(3-2*v)
        if family==1:
            expected=.15+.85*p**1.5
            if t is not None:expected=.5*expected+.5*np.exp(-((t-.6)/np.where(t<.6,.35,.2))**2)*taper
        elif family==10:
            wave=(t-.8)/.12 if t is not None else (q-.2)/.12
            expected=(.6+.4*np.exp(-wave**2))*taper
        elif family==11:
            expected=np.exp(-((t-.65)/np.where(t<.65,.35,.18))**2)*taper if t is not None else q**1.2
        elif family==18:expected=.1+.9*p
        else:raise ValueError('Unimplemented independent family oracle '+str(family))
        expected=expected.astype(np.float32)
        err=float(np.max(np.abs(expected-saved['raw_u_shape'])))
        checks[f'range_{rid}_independent_source_shape']=bool(err==0 and np.isfinite(expected).all() and (expected>0).all())
        measurements.append(dict(range_id=rid,cells=len(y),maximum_raw_u_error=err,
            raw_u_min_max=[float(expected.min()),float(expected.max())]))
        del mask,fill,joined,boundary,tree,distance,q,p,saved,vals,y,x,gy,gx,bnd,expected
    assert all(checks.values()),checks
    checks['every_source_range_once']=len(actual)==11 and sum(r['cells'] for r in measurements)==registry['range_cells']
    dest=report.parent/'CARRAND_RANGE_GEOMETRY_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,measurements=measurements,
        scope='All saved range cells checked by wider-context separate min/max morphology, independent KD-tree distances and separately expressed family formulas. Raw geometry only; source fabric, protection, margins, holes and later integration remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
