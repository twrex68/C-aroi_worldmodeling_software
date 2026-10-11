"""Independent saved-channel verification; no graph or design producer import."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/carrand_channel_verify_v2.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};checks={}
    checks['input_hashes']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    r=load_json(paths['levels']);part=load_json(paths['partition']);study=load_json(paths['study']);selection=load_json(paths['selection'])
    for name,record in [('levels',r),('partition',part)]:
        p=ROOT/record['payload']['path'];checks[name+'_payload_hash']=file_identity(p)['sha256']==record['payload']['sha256']
    with np.load(ROOT/r['payload']['path'],allow_pickle=False) as a:z=a['water_surface_m'];control=a['control_surface_m'];kind=a['control_kind'];floor=a['dry_bank_minimum_m'];origin=a['native_origin_yx']
    with np.load(ROOT/part['payload']['path'],allow_pickle=False) as a:features=a['feature_code']
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id']
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after'];removed=a['remove_artificial_barrier']
    with np.load(ROOT/study['payload']['path'],allow_pickle=False) as a:expected=a['domain']
    domain=features>0;oy,ox=origin
    checks['exact_61108_cell_domain']=np.array_equal(domain,expected) and int(domain.sum())==61108
    checks['single_cardinal_open_water_domain']=ndi.label(domain,ndi.generate_binary_structure(2,1))[1]==1 and np.all(wet[domain]) and np.all(domain[removed])
    checks['four_named_lakes_not_merged']=not np.any(domain&np.isin(water,[1,2,3,4]))
    checks['complete_float64_water_only_surface']=z.dtype==np.float64 and np.array_equal(np.isfinite(z),domain)
    checks['no_dry_or_removed_barrier_constraint_on_water']=not np.any(np.isfinite(floor)&wet) and np.all(np.isnan(z[~domain]))
    yy,xx=np.nonzero(domain);h,w=domain.shape;values=z[domain];t=inv.geometry(load_json(paths['geometry']))[1].transform;radius=inv.geometry(load_json(paths['geometry']))[0].planet.radius_m
    lat=np.radians(t[3]+t[4]*(xx+ox)+t[5]*(yy+oy));lon=np.radians(t[0]+t[1]*(xx+ox)+t[2]*(yy+oy))
    weighted=np.zeros(len(yy));total=np.zeros(len(yy));low=np.full(len(yy),np.inf);high=np.full(len(yy),-np.inf);max_grade=0.
    for sy,sx in [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]:
        qy=yy+sy;qx=xx+sx;valid=(qy>=0)&(qy<h)&(qx>=0)&(qx<w);a=np.flatnonzero(valid);qy=qy[a];qx=qx[a];inside=domain[qy,qx]
        if sy and sx:inside &= domain[yy[a],qx]&domain[qy,xx[a]]
        a=a[inside];qy=qy[inside];qx=qx[inside]
        qlat=np.radians(t[3]+t[4]*(qx+ox)+t[5]*(qy+oy));qlon=np.radians(t[0]+t[1]*(qx+ox)+t[2]*(qy+oy))
        v=np.sin((qlat-lat[a])/2)**2+np.cos(qlat)*np.cos(lat[a])*np.sin((qlon-lon[a])/2)**2
        km=2*radius*np.arctan2(np.sqrt(v),np.sqrt(1-v))/1000;weight=1/km**2;neighbor=z[qy,qx]
        total[a]+=weight;weighted[a]+=weight*neighbor;low[a]=np.minimum(low[a],neighbor);high[a]=np.maximum(high[a],neighbor)
        max_grade=max(max_grade,float(np.max(abs(neighbor-values[a])/km)))
    unknown=~np.isfinite(control[domain]);res=values*total-weighted;maximum_residual=float(np.max(abs(res[unknown])))
    checks['independent_harmonic_residual']=maximum_residual<1e-4
    checks['no_free_cell_extrema']=np.all(values[unknown]>=low[unknown]-1e-5) and np.all(values[unknown]<=high[unknown]+1e-5)
    checks['fixed_levels_exact']=np.array_equal(z[np.isfinite(control)],control[np.isfinite(control)])
    checks['within_fixed_elevation_envelope']=values.min()>=np.nanmin(control)-1e-5 and values.max()<=np.nanmax(control)+1e-5
    for row in part['features']:
        mask=features==row['code'];checks[row['id']+'_connected']=ndi.label(mask,np.ones((3,3)))[1]==1 and mask.sum()==row['cells']
        if row['kind']=='lake basin':checks[row['id']+'_exact_flat_level']=np.all(z[mask]==row['design_surface_m'])
    for code,name in [(1,'carrand'),(2,'wuran'),(3,'osul')]:
        body=water==code
        if code==1:
            for pocket in study['lake_side_pockets']:
                for y,x in pocket['native_cells_yx']:body[y-oy,x-ox]=True
        mouth=ndi.binary_dilation(body,np.ones((3,3)))&domain
        checks[name+'_complete_level_opening']=mouth.any() and np.all(z[mouth]==selection['lakes'][name]['design_surface_m'])
    outside,_=ndi.label(wet&~domain,np.ones((3,3)));tail=np.rint(load_json(paths['falls'])['falls']['course_native_yx'][-1]).astype(int)-origin
    sea_id=outside[tuple(tail)];head=ndi.binary_dilation(outside==sea_id,np.ones((3,3)))&domain
    checks['full_falls_head_400m']=sea_id>0 and head.any() and np.array_equal(kind==4,head) and np.all(z[head]==400)
    for edge in study['reaches']:
        p=np.array(edge['course_native_yx'])-origin;line=z[p[:,0],p[:,1]]
        checks[edge['source']+'_downstream_guide']=np.all(np.diff(line)<=1e-8)
    carrand=next(e for e in study['reaches'] if e['source']=='carrand');a=np.array(carrand['course_native_yx'])-origin;design=load_json(paths['design']);c4=next(v for v in design['proposal'] if v['code']==14)
    checks['C4_remains_flowing']=z[tuple(a[c4['first_index']])]>z[tuple(a[c4['last_index']])]+6
    sources={m['id']:m for m in study['receiving_roots']}
    for m in r['receivers']:
        old=sources[m['id']];y,x=m['support_cell_yx'];local=float(z[y-oy,x-ox])
        checks[m['id']+'_exact_authored_mouth_depth_local_datum']=m['mouth_native_yx']==old['mouth_native_yx'] and m['depth_below_receiving_m']==old['depth_below_receiving_m'] and m['design_local_surface_m']==local and m['design_mouth_bed_m']==local-old['depth_below_receiving_m']
    checks['design_scope_not_terrain_adoption']=not r['physical_partition_approved'] and not r['physical_water_surface_approved'] and not r['terrain_adopted']
    checks['source_hashes_unchanged']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},independent_max_equation_residual=maximum_residual,max_neighbor_design_gradient_m_per_km=max_grade,scope='Connected design interpolation and author-control preservation, not physical hydraulic validation.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
