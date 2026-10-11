"""Fresh ordinary-margin context with global range IDs and certified support."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_source_context_v1 as stream
import inspect_carrand_source_support_v1 as crops
import build_carrand_enclosed_holes_v1 as holes
import carrand_family_warp_v1 as warp
import build_carrand_families_v1 as families
import cearoi_native_geom_v1 as geometry
PROFILE=PKG/'profiles/saral_margin_context_v1.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    ctx=load_json(paths['context']);geom=load_json(paths['provinces']);h,w=ctx['native_shape'];dy,dx=geom['dy_km'],geom['dx_km'];b=cfg['native_bbox'];box=[max(0,b[0]-int(np.ceil(500/dy))-2),min(h,b[1]+int(np.ceil(500/dy))+2),max(0,b[2]-int(np.ceil(500/dx))-2),min(w,b[3]+int(np.ceil(500/dx))+2)]
    assert (box[1]-box[0])*(box[3]-box[2])<1500000
    sy=slice(b[0]-box[0],b[1]-box[0]);sx=slice(b[2]-box[2],b[3]-box[2])
    cls=crops.member_crops(paths['partition'],'cls',[box])[0];owner=crops.member_crops(paths['ranges'],'owner',[box])[0]
    dist,(iy,ix)=ndi.distance_transform_edt(cls!=4,sampling=(dy,dx),return_indices=True)
    yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];ny=iy[sy,sx]+box[0];nx=ix[sy,sx]+box[2];near_owner=owner[iy[sy,sx],ix[sy,sx]].copy();dist=dist[sy,sx].copy();cls=cls[sy,sx].copy();del owner,iy,ix
    lake=crops.member_crops(paths['partition'],'lake_id',[b])[0];bits=crops.member_crops(paths['aux'],'protect',[b])[0]
    protected=((bits&np.uint8(0xBF))>0)|np.isin(cls,(0,1,2,3))|(lake>0)
    source=stream.Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect')))
    classification,labels,filled=holes.scan(source,[b],dy*dx,1000.)
    enclosed=filled[0];prior_holes=load_json(paths['holes'])
    checks=dict(global_hole_classification_exact=classification['components']==prior_holes['components'] and classification['accepted_labels']==prior_holes['accepted_labels'])
    ordinary=(cls==11)&~protected&~enclosed
    omitted=np.minimum.reduce([(yy-box[0]+1)*dy,(box[1]-yy)*dy,(xx-box[2]+1)*dx,(box[3]-xx)*dx])
    checks['unrestricted_nearest_range_certified']=bool(np.all(dist[ordinary]<omitted[ordinary]))
    needed=set(map(int,np.unique(near_owner[ordinary])));stats={k:dict(cells=0,sum_y=0,sum_x=0) for k in needed}
    source=stream.Members(dict(cls=(paths['partition'],'cls'),owner=(paths['ranges'],'owner')))
    for y0 in range(0,h,64):
        a=source.rows(min(64,h-y0))
        for rid in needed:
            y,x=np.nonzero((a['cls']==4)&(a['owner']==rid));s=stats[rid];s['cells']+=len(y);s['sum_y']+=int(y.sum())+y0*len(y);s['sum_x']+=int(x.sum())
    source.close()
    ruled={r['range_id']:r for r in load_json(paths['ruled'])['ranges'] if r['sheet']=='lp'}
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    frozen={k.replace('\\','/'):v for row in load_json(paths['freeze'])['files'].values() for k,v in row.items()}
    checks['district_freeze_exact']=frozen.get(cfg['inputs']['district_data']['path'])==cfg['inputs']['district_data']['sha256']
    loaded=families.districts.load_districts('lp',purpose='terrain');checks['district_terrain_gate']=np.array_equal(loaded['district'],district);del loaded
    wy,ystats=warp.warp_axis([h,w],dy,dx,25.,120.,'lp','y',[b]);wx,xstats=warp.warp_axis([h,w],dy,dx,25.,120.,'lp','x',[b])
    dylook=np.clip(np.rint(yy+wy[0]/dy),0,h-1).astype(int);dxlook=np.clip(np.rint(xx+wx[0]/dx),0,w-1).astype(int)
    dmf=families.block_lookup(district,dylook,dxlook).astype(np.uint8);del wy,wx,dylook,dxlook
    fallback=families.block_lookup(district,ny,nx);fallback=np.where(np.isin(fallback,families.source_api(paths['source'])['MOUNTAIN_FAMILY_CODES']),fallback,1)
    nfamily=fallback.astype(np.uint8);back=np.zeros(cls.shape,bool)
    report_v13=load_json(paths['v13_report']);ceil=np.full(cls.shape,np.nan,np.float32)
    native=geometry.NativeTransform.from_json(paths['transform']);lat,_=native.latlon(ny.astype(float),nx.astype(float));taper=1.-.15*np.clip((lat-55.)/(84.9-55.),0,1)-.15*np.clip((-lat-60.)/(75.-60.),0,1)
    used=[]
    for rid in sorted(needed):
        sel=near_owner==rid;r=ruled.get(rid,{});s=stats[rid];assert s['cells']>0
        if 'family_code' in r:nfamily[sel]=r['family_code']
        assert str(rid) in report_v13['envelopes'],'Additional range envelope needs explicit binding'
        ceil[sel]=(np.float32(report_v13['envelopes'][str(rid)])*taper[sel]).astype(np.float32)
        cy,cx=s['sum_y']/s['cells'],s['sum_x']/s['cells'];front=r.get('front_bearing_deg')
        if r.get('family_code')==10 and front is not None:
            angle=np.radians(front);back[sel]=((yy[sel]-cy)*-np.cos(angle)+(xx[sel]-cx)*np.sin(angle))<0
        used.append(dict(range_id=rid,global_cells=s['cells'],global_centroid_yx=[cy,cx],ruled_family=r.get('family_code'),front_bearing_deg=front))
    reference=np.load(paths['reference'],mmap_mode='r',allow_pickle=False);reference=np.array(reference[b[0]:b[1],b[2]:b[3]])
    checks['nonempty_ordinary_margins']=bool(ordinary.any());checks['finite_margin_receiving_ceiling']=bool(np.isfinite(ceil[ordinary]).all())
    dest=report.parent/'SARAL_MARGIN_CONTEXT_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_bbox=np.array(b),cls=cls,lake_id=lake,source_protect=protected,hole_enclosed=enclosed,ordinary_margin=ordinary,nearest_y=ny,nearest_x=nx,range_distance_km=dist,nearest_range_id=near_owner,nearest_family=nfamily,nearest_ceiling_m=ceil,range_back=back,district_family_warped=dmf,reference_m=reference)
    result=report.parent/'SARAL_MARGIN_CONTEXT_v1.json'
    rec=dict(inputs=cfg['inputs'],native_shape=[h,w],native_bbox=b,certified_edt_bbox=box,dy_km=dy,dx_km=dx,checks=checks,passed=all(checks.values()),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),ordinary_margin_cells=int(ordinary.sum()),enclosed_cells=int(enclosed.sum()),range_cells=int((cls==4).sum()),class_counts={str(int(k)):int(v) for k,v in zip(*np.unique(cls,return_counts=True))},ranges=used,warp_stats=dict(y=ystats,x=xstats),scope='Fresh class-11 source context, ordinary margins only. Enclosed gaps/range/stamp/upland passes remain distinct; no terrain adoption.')
    write_new_json(result,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,context=dict(path=result.relative_to(ROOT).as_posix(),**file_identity(result)),ordinary_margin_cells=rec['ordinary_margin_cells'],class_counts=rec['class_counts']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [stream,crops,holes,warp,families,geometry]]))
