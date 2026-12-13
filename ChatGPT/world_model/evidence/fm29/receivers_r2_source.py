"""Compare both original ends with active salt/fresh shore and geometrically adjacent drawn fjords."""
import argparse
import gzip
import json
from pathlib import Path
import re
import traceback
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from plan import HERE,MODEL,FJ,inputs,nearest,save,load_json,file_identity
from world_model.obligations import declared

def options(pt,record,segments,tf):
    start,vec,den,bounds,ids,frac0,frac1,stages,widths,meta,roots,tree,mid,halfmax=segments
    sy,sx=tf.step_km(tf.latlon(*pt)[0]);step=np.array([sy,sx])
    near=tree.query_ball_point(pt,90/min(step)+halfmax)
    idx=np.array(near,int)
    idx=idx[(roots[ids[idx]]!=record['feature_index'])&np.isfinite(stages[ids[idx]])]
    v=vec[idx]*step;a=(pt-start[idx])*step
    t=np.clip((v*a).sum(1)/np.maximum((v*v).sum(1),1e-16),0,1)
    pos=start[idx]+vec[idx]*t[:,None]
    distance=np.linalg.norm((pos-pt)*step,axis=1)
    fraction=frac0[idx]+t*(frac1[idx]-frac0[idx])
    w=widths[ids[idx]]
    width=np.where(fraction<=.5,w[:,0]+fraction*2*(w[:,1]-w[:,0]),w[:,1]+(fraction-.5)*2*(w[:,2]-w[:,1]))
    margin=distance-width/2
    ordered=np.argsort(margin)
    all_ids=set();result=[]
    for j in ordered:
        fid=int(ids[idx[j]])
        rr=meta[fid]
        if fid in all_ids:continue
        all_ids.add(fid)
        result.append(dict(id=rr[0],fid=fid,root_index=int(roots[fid]),colour=rr[1],plate=rr[2],component=rr[3],
                    distance_to_center_km=float(distance[j]),water_edge_gap_km=float(margin[j]),width_km=float(width[j]),
                    stage_m=float(stages[fid]),nearest_yx=pos[j].tolist(),fraction=float(fraction[j]),order=rr[4]))
        if len(result)>=6:break
    return result

def run(out):
    import os
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    data,store,active,index,cls,lakes,marine,dry,wet,tf=inputs()
    rows=load_json(HERE/'plan_r2/out/ROOTS.json')['roots']
    unsupported={r['feature_index'] for r in rows}
    with np.load(store/active['receiving_datum']) as z:stages=z['receiving_stage_m'];roots=z['root_index']
    widths=np.zeros((len(stages),3));meta={}
    starts=[];vec=[];fra=[];end=[];ids=[]
    for chunk in index['chunks']:
        first=chunk['first'];folder=store/f'drainage/fjords/s13/chunks/{first:06d}'
        with gzip.open(folder/'attributes.json.gz','rt') as f:attributes=json.load(f)
        with np.load(folder/'geometry.npz') as z:coords=z['native_yx'];offset=z['feature_offsets']
        for j,r in enumerate(attributes):
            if r['tier']!='authored_stroke':continue
            ident=first+j
            p=coords[offset[j]:offset[j+1]]
            if len(p)<=1:continue
            match=re.search(r'(red|orange) component (\d+)',r['provenance']);plate=re.search(r'plate (LP-F\d+)',r['provenance'])
            meta[ident]=(r['id'],match.group(1),plate.group(1),int(match.group(2)),r['order'])
            stations=r['stations'];widths[ident]=np.interp([0,.5,1],[s['frac'] for s in stations],[s['width_km'] for s in stations])
            v=np.diff(p,axis=0);ds=np.linalg.norm(v,axis=1)
            c=np.r_[0,np.cumsum(ds)];s=c/max(c[-1],1e-12)
            starts.extend(p[:-1]);vec.extend(v);ids.extend([ident]*len(v));fra.extend(s[:-1]);end.extend(s[1:])
    a=np.array(starts);v=np.array(vec);m=a+v*.5
    segs=(a,v,None,None,np.array(ids),np.array(fra),np.array(end),stages,widths,meta,roots,cKDTree(m),m,float(np.max(np.linalg.norm(v,axis=1))*.5))
    shared=load_json(MODEL/'evidence/fb28/plan_r5/out/SOURCE.json')['per_plate']
    registry={r['id']:r for r in load_json(store/'restart/fjords/s13/plate-registration.json')}
    from importlib.util import spec_from_file_location,module_from_spec
    sp=spec_from_file_location('inspect_original_fjord_ink',MODEL/'evidence/fb28/plan.py');fb=module_from_spec(sp);sp.loader.exec_module(fb)
    result=[]
    for plate in sorted({meta[r['feature_index']][2] for r in rows}):
        paths=store/'restart/fjords/s13/plates';clean=paths/(plate+'-pristine.png');marked=paths/(plate+'-marked.png')
        desc=registry[plate];nb=desc['native_bbox'];u=desc['upsample']
        assert file_identity(clean)==shared[plate]['pristine'] and file_identity(marked)==shared[plate]['marked']
        rr,oo=fb.pixel_masks(clean,marked,nb,u)
        extpath=data/fb.ARCH/'extractions'/f'{plate}_extracted.json'
        ext=load_json(extpath,max_bytes=90*1024**2)
        assert file_identity(extpath)==shared[plate]['extraction']
        for r in rows:
            ident=r['feature_index'];_,colour,pp,comp,order=meta[ident]
            if pp!=plate:continue
            original=next(x for x in ext[colour]['components'] if x['component_id']==comp)
            poly=np.array(original['main_poly_native']);panel=np.rint(original['main_poly_panel']).astype(int)
            ink=oo if colour=='orange' else rr
            sy0,sx0=np.maximum(0,panel.min(axis=0)-4);ey,ex=np.minimum(ink.shape,panel.max(axis=0)+5)
            stamped=ndimage.maximum_filter(ink[sy0:ey,sx0:ex],size=5)
            ink_proximity=int(stamped[tuple((panel-[sy0,sx0]).T)].sum())
            first=np.array(r['first_native_yx']);last=np.array(r['last_native_yx'])
            # Source component classification does not imply a receiver where the red ink stops short.
            details=[]
            for idx,pt in enumerate((first,last)):
                sy,sx=tf.step_km(tf.latlon(*pt)[0])
                k=np.argmin(np.linalg.norm((poly-pt)*[sy,sx],axis=1));py,px=panel[k]
                ys=max(0,py-320);xs=max(0,px-320)
                iy,ix=np.where(rr[ys:py+321,xs:px+321]);iy+=ys;ix+=xs
                red_min=np.linalg.norm((np.column_stack((iy,ix))-panel[k])*[sy/u,sx/u],axis=1).min() if len(iy) else None
                y,x=np.rint(pt).astype(int);y0=max(0,y-140);x0=max(0,x-240)
                sl=np.s_[y0:y+141,x0:x+241]
                fy,fx=np.where((cls[sl]==2)|(cls[sl]==3)|(lakes[sl]>0))
                if len(fy):
                    fresh_points=np.column_stack((fy+y0,fx+x0));dist=np.linalg.norm((fresh_points-pt)*[sy,sx],axis=1)
                    j=int(dist.argmin());fcell=fresh_points[j];fresh=dict(distance_km=float(dist[j]),native_yx=fcell.tolist(),body=int(lakes[tuple(fcell)]),cls=int(cls[tuple(fcell)]))
                else:fresh=None
                details.append(dict(end='last' if idx else 'first',current_point_yx=pt.tolist(),
                    component_source_yx=poly[k].tolist(),red_ink_distance_from_source_km=float(red_min) if red_min is not None else None,
                    salt_shore=r['last_to_coast' if idx else 'coast'],freshwater=fresh,
                    signed_drawn_neighbors=options(pt,r,segs,tf)))
            result.append(dict(id=r['id'],feature_index=ident,plate=plate,source_colour=colour,component=comp,
                        raw_ink_hits=int((oo if colour=='orange' else rr)[tuple(panel.T)].sum()),
                        ink_points=len(panel),ink_hits_within_two_pixels=ink_proximity,source_marked_sha256=shared[plate]['marked']['sha256'],ends=details))
    save(out/'RECEIVERS.json',dict(status='MEASURED',roots=result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
