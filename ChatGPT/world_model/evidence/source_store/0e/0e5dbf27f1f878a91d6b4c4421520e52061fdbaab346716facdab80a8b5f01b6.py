"""Separate named-lake bed proposal, with exact area-weighted mean and maximum.

Spherical nearest-bank distances set broad basin geometry. Inherited shore
relief and seeded broad texture vary the floor. Depth targets are art-direction
proposals, not topographically measured depths or a hydraulic inversion.
"""
from pathlib import Path
import heapq
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import inventory_carrand_v4 as inv
import survey_carrand_relief_v1 as survey
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=None


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    with np.load(paths['mask'],allow_pickle=False) as a:whole=a['water_feature_id']
    code=cfg['code'];yy,xx=np.where(whole==code);origin=np.array(cfg['crop_origin_native_yx'])
    y0,y1=max(0,int(yy.min())-3),min(whole.shape[0],int(yy.max())+4)
    x0,x1=max(0,int(xx.min())-3),min(whole.shape[1],int(xx.max())+4)
    mask=whole[y0:y1,x0:x1].copy();del whole,yy,xx
    low=origin+[y0,x0];body=mask==code;h,w=body.shape
    z=survey.read_crop(paths['terrain'],[int(low[0]),int(low[0]+h),int(low[1]),int(low[1]+w)])
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m/1000
    surface=load_json(paths['selection'])['lakes'][cfg['lake']]['design_surface_m']
    def xyz(y,x):
        lat=np.radians(t[3]+t[4]*x+t[5]*y);lon=np.radians(t[0]+t[1]*x+t[2]*y)
        return R*np.stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)],axis=-1)
    banks=[];land_context=[]
    for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
        neighbor=np.roll(mask,(-dy,-dx),(0,1));edge=body&(neighbor==0);ey,ex=np.where(edge)
        banks.append(np.c_[ey+low[0]+dy/2,ex+low[1]+dx/2]);land_context.append(z[ey+dy,ex+dx])
    bank=np.vstack(banks);context=np.concatenate(land_context);tree=cKDTree(xyz(bank[:,0],bank[:,1]));by,bx=np.where(body)
    clear=np.empty(len(by));proxy=np.empty(len(by));median=float(np.median(context));spread=max(float(np.percentile(context,90)-np.percentile(context,10)),50.)
    for start in range(0,len(by),32768):
        end=start+32768;dist,which=tree.query(xyz(by[start:end]+low[0],bx[start:end]+low[1]),workers=1)
        clear[start:end]=2*R*np.arcsin(np.clip(dist/(2*R),0,1));proxy[start:end]=np.clip((context[which]-median)/spread,-1,1)
    del tree,z
    lat=np.radians(t[3]+t[4]*(bx+low[1])+t[5]*(by+low[0]))
    area=R*R*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)*np.cos(lat)
    shape=np.zeros(body.shape,np.float32);shape[body]=proxy;shape=ndi.gaussian_filter(shape,4,mode='nearest')
    rng=np.random.default_rng(2026101100+code);noise=ndi.gaussian_filter(rng.normal(size=body.shape).astype(np.float32),12,mode='reflect');noise/=max(float(noise[body].std()),1e-8)
    shapeval=(clear/clear.max())*np.exp(.12*shape[body]+.09*np.clip(noise[body],-2,2));del shape,noise
    # Pin selected northern connector interface depths. Multi-source bounded
    # water-only distance spreads their influence through this lake alone.
    levels=load_json(paths['northern_levels']);beds=load_json(paths['northern_beds'])
    def pack(j,keys):
        p=ROOT/j['payload']['path']
        if file_identity(p)['sha256']!=j['payload']['sha256']:raise ValueError('Payload')
        with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in keys}
    nl=pack(levels,['native_origin_yx','water_surface_m']);nb=pack(beds,['middle_depth_m'])['middle_depth_m'];no=nl['native_origin_yx'];anchors=[]
    for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
        ey,ex=np.where(body&(np.roll(mask,(-dy,-dx),(0,1))==5))
        for y,x in zip(ey,ex):
            ny,nx=int(y+low[0]+dy-no[0]),int(x+low[1]+dx-no[1])
            if 0<=ny<nb.shape[0] and 0<=nx<nb.shape[1] and np.isfinite(nb[ny,nx]):anchors.append(dict(cell_yx=[int(y),int(x)],depth_m=float(nb[ny,nx]),kind='selected_northern_interface',source_native_yx=[int(ny+no[0]),int(nx+no[1])],adjacent_surface_m=float(nl['water_surface_m'][ny,nx])))
    receiving=load_json(paths['receiving_profiles']);rp=pack(receiving,['geometry_native_yx','geometry_offset'])
    for i,row in enumerate(receiving['features']):
        if row['parent'] is not None:continue
        mouth=rp['geometry_native_yx'][rp['geometry_offset'][i]];y,x=np.rint(mouth-low).astype(int)
        if 0<=y<h and 0<=x<w and body[y,x]:anchors.append(dict(cell_yx=[int(y),int(x)],depth_m=row['mouth_depth_m'],kind='authored_primary_mouth',feature_id=row['id'],native_yx=mouth.tolist()))
    fixed={};collisions=[]
    for a in anchors:
        key=tuple(a['cell_yx'])
        if key in fixed and abs(fixed[key]-a['depth_m'])>1e-8:collisions.append(dict(cell_yx=list(key),depths_m=[fixed[key],a['depth_m']]))
        fixed[key]=max(fixed.get(key,0),a['depth_m'])
    distance=np.full(body.shape,np.inf);target=np.zeros(body.shape);queue=[]
    for (y,x),depth in sorted(fixed.items()):distance[y,x]=0;target[y,x]=depth;heapq.heappush(queue,(0.,y,x))
    dy_km=R*abs(math.radians(t[5]));dx_rows=R*abs(math.radians(t[1]))*np.cos(np.radians(t[3]+t[5]*(low[0]+np.arange(h))))
    while queue:
        dist,y,x=heapq.heappop(queue)
        if dist!=distance[y,x]:continue
        for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and body[ny,nx]:
                new=dist+(dy_km if dy else dx_rows[y])
                if new<distance[ny,nx] and new<cfg['port_blend_km']:
                    distance[ny,nx]=new;target[ny,nx]=target[y,x];heapq.heappush(queue,(new,ny,nx))
    u=np.clip(distance[body]/cfg['port_blend_km'],0,1);weight=(1-u)**2*(1+2*u);fixeddepth=target[body];del distance,target
    shapeval/=shapeval[weight==0].max();shapeval=np.clip(shapeval,1e-12,1)
    minimum=cfg['cell_edge_depth_m'];maximum=cfg['proposal_maximum_depth_m'];target_mean=cfg['proposal_mean_depth_m']
    def make(exponent):return (minimum+(maximum-minimum)*shapeval**exponent)*(1-weight)+fixeddepth*weight
    loexp,hiexp=.015,20.
    if not np.average(make(loexp),weights=area)>target_mean>np.average(make(hiexp),weights=area):raise ValueError('Depth target cannot fit supported shape')
    for _ in range(52):
        mid=(loexp+hiexp)/2
        if np.average(make(mid),weights=area)>target_mean:loexp=mid
        else:hiexp=mid
    exponent=(loexp+hiexp)/2;depth=make(exponent);grid=np.full(body.shape,np.nan);grid[body]=depth
    payload=report.with_name('CARRAND_'+cfg['lake'].upper()+'_BED_v3.npz')
    # Sparse arrays preserve exact float64 depths without persisting dry cells.
    with payload.open('xb') as f:np.savez_compressed(f,cell_y=by.astype(np.int32),cell_x=bx.astype(np.int32),depth_m=depth)
    peak=int(np.argmax(depth));cy,cx=int(by[peak]),int(bx[peak]);left=right=cx
    while left>0 and body[cy,left-1]:left-=1
    while right+1<w and body[cy,right+1]:right+=1
    sx=np.arange(left,right+1);section_depth=grid[cy,sx];dist=(sx-left)*dx_rows[cy]
    checks=dict(all_named_lake_cells_present=len(depth)==int(body.sum()),all_depths_positive=bool(np.all(depth>0)),mean_target_met=abs(np.average(depth,weights=area)-target_mean)<1e-8,maximum_target_met=abs(depth.max()-maximum)<1e-8,each_fixed_support_exact=all(grid[y,x]==d for (y,x),d in fixed.items()),surface_unchanged=surface==load_json(paths['selection'])['lakes'][cfg['lake']]['design_surface_m'],inputs_unchanged=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items()))
    record=dict(schema='carrand-named-lake-bed-proposal-v3',inputs=cfg['inputs'],lake=cfg['lake'],code=code,origin_native_yx=low.tolist(),shape=list(body.shape),surface_m=surface,area_km2=float(area.sum()),mean_depth_m=float(np.average(depth,weights=area)),maximum_depth_m=float(depth.max()),bed_minimum_m=float(surface-depth.max()),volume_km3=float(np.dot(depth,area)/1000),depth_percentiles_m=np.percentile(depth,[10,50,90]).tolist(),maximum_clearance_km=float(clear.max()),shape_exponent=exponent,shore_context=dict(source='Inherited F80 land heights beside the actual lake coast; relative relief only, not a bathymetric measurement.',p10_p50_p90_m=np.percentile(context,[10,50,90]).tolist()),anchors=anchors,coarse_anchor_collisions=collisions,anchor_semantics='Coarse cells carry deepest overlapping support, while exact primary mouth points/depths remain separate controls for fine integration.',shoreline_depth_m=0,cell_edge_minimum_parameter_m=minimum,deepest_native_yx=[int(cy+low[0]),int(cx+low[1])],section=dict(axis='east-west through candidate deepest point',distance_km=dist.tolist(),depth_m=section_depth.tolist(),native_y=int(cy+low[0]),native_x_range=[int(left+low[1]),int(right+low[1])]),parameters={k:v for k,v in cfg.items() if k!='inputs'},payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),bed_design_approved=False,terrain_adopted=False,hydrology_computed=False,scope=cfg['scope'])
    dest=report.with_name('CARRAND_'+cfg['lake'].upper()+'_BED_v3.json');write_new_json(dest,record)
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),lake=cfg['lake'],area_km2=record['area_km2'],mean_depth_m=record['mean_depth_m'],maximum_depth_m=record['maximum_depth_m'],volume_km3=record['volume_km3'],anchor_count=len(anchors),coarse_anchor_collisions=len(collisions)))
