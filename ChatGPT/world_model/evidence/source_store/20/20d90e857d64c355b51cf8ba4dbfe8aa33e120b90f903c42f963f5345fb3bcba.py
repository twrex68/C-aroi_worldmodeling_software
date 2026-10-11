"""Naturalized author island controls, local-height terrain and shore treatment.

New geometry is a review candidate. Original source fields are immutable. The
coast is a bounded multiscale perturbation of each registered general outline;
no unmarked islands or lakes are introduced. No hydrology is calculated.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
from register_carrand_break_islands_v2 import boundary
PROFILE=PKG/'profiles/carrand_break_island_build_v1.json'

def make_projection(record,transform):
    lat0,lon0=np.radians(record['origin_lat_lon_deg']);radius=record['planet_radius_km'];sl0,cl0=np.sin(lat0),np.cos(lat0);t=transform
    inverse=np.linalg.inv(np.array([[t[2],t[1]],[t[5],t[4]]]))
    def native(e,n):
        r=np.hypot(e,n);c=r/radius;nr=np.divide(n,r,out=np.zeros_like(r),where=r>0);er=np.divide(e,r,out=np.zeros_like(r),where=r>0)
        lat=np.arcsin(np.clip(np.cos(c)*sl0+nr*np.sin(c)*cl0,-1,1));lon=lon0+np.arctan2(er*np.sin(c),cl0*np.cos(c)-nr*sl0*np.sin(c))
        q=inverse@np.stack([np.degrees(lon)-t[0],np.degrees(lat)-t[3]]).reshape(2,-1);return q.reshape((2,*r.shape))
    def project(p):
        lat=np.radians(t[3]+t[4]*p[...,1]+t[5]*p[...,0]);dl=np.radians(t[0]+t[1]*p[...,1]+t[2]*p[...,0])-lon0;c=np.arccos(np.clip(sl0*np.sin(lat)+cl0*np.cos(lat)*np.cos(dl),-1,1));k=np.divide(c,np.sin(c),out=np.ones_like(c),where=c>1e-12)
        return np.stack([radius*k*np.cos(lat)*np.sin(dl),radius*k*(cl0*np.sin(lat)-sl0*np.cos(lat)*np.cos(dl))],axis=-1)
    return native,project

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    registration=load_json(paths['registration']);maprec=load_json(paths['map_record']);design=load_json(paths['design']);front=load_json(paths['fronts'])
    world,frame=inv.geometry(load_json(paths['geometry']));native,project=make_projection(maprec['projection'],frame.transform)
    def pack(j,keys):
        p=ROOT/j['payload']['path']
        if file_identity(p)['sha256']!=j['payload']['sha256']:raise ValueError('Payload')
        with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in keys}
    f=pack(design,['wet','potential','water_surface_m','depth_m','fine_origin_native_yx','fine_step_native_yx'])
    fo,fs=f['fine_origin_native_yx'],f['fine_step_native_yx'];_,near=ndi.distance_transform_edt(~f['wet'],return_indices=True)
    fine={k:f[k][near[0],near[1]] for k in ['potential','water_surface_m','depth_m']}
    levels=pack(load_json(paths['levels']),['water_surface_m','native_origin_yx']);no=levels['native_origin_yx'];nw=levels['water_surface_m'];depths=pack(load_json(paths['beds']),['middle_depth_m'])['middle_depth_m']
    with np.load(paths['patch'],allow_pickle=False) as a:original_wet=a['wet_after']
    def sample(e,n,key):
        y,x=native(e,n);fy=(y-fo[0])/fs[0];fx=(x-fo[1])/fs[1];inside=(fy>=0)&(fx>=0)&(fy<=f['wet'].shape[0]-1)&(fx<=f['wet'].shape[1]-1)
        v=ndi.map_coordinates(fine[key],[fy,fx],order=1,mode='nearest')
        if key in ['water_surface_m','depth_m']:
            yy=np.rint(y).astype(int)-no[0];xx=np.rint(x).astype(int)-no[1];old=(nw if key=='water_surface_m' else depths)[yy,xx];v=np.where(~inside&np.isfinite(old),old,v)
        return v
    allrows=[];arrays={};checks={};raster_masks=[]
    for index,row in enumerate(registration['islands']):
        ident=row['id'];size=row['size_class'];target=row['target_mean_height_above_upstream_water_m'];rng=np.random.default_rng(2026101000+index)
        general=np.array(row['outline_east_north_km']);area=row['general_area_km2'];char=np.sqrt(area);step=.05 if size!='small' else .025;padding=max(.3,char*(.22 if ident=='BI04' else .13))
        low=np.floor((general.min(axis=0)-padding)/step)*step;high=np.ceil((general.max(axis=0)+padding)/step)*step;shape=np.ceil((high-low)[::-1]/step).astype(int)
        # Grid row grows north here; the renderer transforms it explicitly.
        ee=low[0]+(np.arange(shape[1])+.5)*step;nn=low[1]+(np.arange(shape[0])+.5)*step;E,N=np.meshgrid(ee,nn)
        canvas=Image.new('1',(int(shape[1]),int(shape[0])));draw=ImageDraw.Draw(canvas);draw.polygon([tuple(v) for v in ((general-low)/step-.5)],fill=1);base=np.array(canvas,bool)
        signed=(ndi.distance_transform_edt(base)-ndi.distance_transform_edt(~base))*step
        texture=np.zeros(shape);bands=[]
        for ratio,amp in [(.12,.050),(.045,.021),(.016,.008),(.006,.003)]:
            sigma=max(.8,char*ratio/step);noise=ndi.gaussian_filter(rng.normal(size=shape),sigma,mode='reflect');noise/=max(noise.std(),1e-12);amplitude=max(step*.28,char*amp);texture+=noise*amplitude;bands.append(dict(correlation_km=sigma*step,amplitude_km=amplitude))
        y,x=native(E,N);yy=np.rint(y).astype(int)-no[0];xx=np.rint(x).astype(int)-no[1];allowed=original_wet[yy,xx]
        field=signed+texture;lo,hi=-padding,padding;target_cells=int(round(area/step**2))
        for _ in range(28):
            threshold=(lo+hi)/2;mask=(field>=threshold)&allowed
            if mask.sum()>target_cells:lo=threshold
            else:hi=threshold
        mask=ndi.binary_fill_holes(mask);labels,count=ndi.label(mask);sizes=np.bincount(labels.ravel());sizes[0]=0;mask=labels==sizes.argmax()
        # General size is held to one percent after rejecting stray fragments.
        dist=ndi.distance_transform_edt(mask)*step;coast_xy=boundary(mask);coast=low+(coast_xy+.0)*step
        if .5*np.sum(coast[:,0]*np.roll(coast[:,1],-1)-coast[:,1]*np.roll(coast[:,0],-1))<0:coast=coast[::-1]
        centre=np.array([E[mask].mean(),N[mask].mean()]);coast_cell=np.rint((coast-low)/step-.5).astype(int);coast_cell[:,0]=np.clip(coast_cell[:,0],0,shape[1]-1);coast_cell[:,1]=np.clip(coast_cell[:,1],0,shape[0]-1)
        scalar=sample(E,N,'potential');surface=sample(E,N,'water_surface_m');bed=surface-sample(E,N,'depth_m')
        min_u=float(scalar[mask].min());max_u=float(scalar[mask].max());crossed=[r for r in design['fronts'] if min_u<r['layout_scalar']<max_u]
        coast_s=sample(coast[:,0],coast[:,1],'potential');coast_w=sample(coast[:,0],coast[:,1],'water_surface_m');coast_bed=coast_w-sample(coast[:,0],coast[:,1],'depth_m')
        smooth_poly=ndi.gaussian_filter1d(coast,max(2,.10/step),axis=0,mode='wrap');tangent=np.roll(smooth_poly,-1,axis=0)-np.roll(smooth_poly,1,axis=0);normal=np.c_[tangent[:,1],-tangent[:,0]];normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-10)
        gE=sample(coast[:,0]+.08,coast[:,1],'potential')-sample(coast[:,0]-.08,coast[:,1],'potential');gN=sample(coast[:,0],coast[:,1]+.08,'potential')-sample(coast[:,0],coast[:,1]-.08,'potential');gn=np.hypot(gE,gN);flow=np.c_[np.where(gn>1e-9,gE/np.maximum(gn,1e-9),1),np.where(gn>1e-9,gN/np.maximum(gn,1e-9),0)]
        facing=np.sum(normal*flow,axis=1);up=facing<-.30;down=facing>.30;flank=~(up|down)
        over=coast_s>=crossed[0]['layout_scalar'] if crossed else np.zeros(len(coast),bool)
        shore_arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(coast,axis=0),axis=1))];patch=np.sin(2*np.pi*shore_arc/max(char*.9,.4)+index)+.45*np.sin(2*np.pi*shore_arc/max(char*.29,.15)+.6*index)
        beaches=(up | (flank&(patch>1.10)) | (down&(patch>1.39)))&~over
        # Average height uses one upstream datum, avoiding a water-step-shaped
        # cut through the island interior. Beaches themselves meet local water.
        upstream=coast_w[up&~over];datum=float(np.median(upstream if len(upstream) else coast_w[coast_s<=np.quantile(coast_s,.15)]))
        # Rasterize the coastline's classes and local water onto nearest shore.
        shore=np.zeros(shape,bool);classes=np.zeros(shape,np.uint8);shore_water=np.zeros(shape);shore_elev=np.zeros(shape)
        for i,(ix,iy) in enumerate(coast_cell):shore[iy,ix]=True;classes[iy,ix]=3 if over[i] else (1 if beaches[i] else 2);shore_water[iy,ix]=coast_w[i]
        _,nearest=ndi.distance_transform_edt(~shore,return_indices=True);kind=classes[nearest[0],nearest[1]];local_w=shore_water[nearest[0],nearest[1]]
        dshore=ndi.distance_transform_edt(~shore)*step;beachwidth=max(.12,min(.8,char*.055));ramp=np.clip(dshore/beachwidth,0,1);ramp=ramp*ramp*(3-2*ramp)
        coast_factor=np.where(kind==1,ramp,.30+.70*np.clip(dshore/max(.15,char*.055),0,1))
        # Hills, valleys and short ridge systems with independent correlation
        # scales; the largest alone has two deliberately prominent summits.
        terrain=np.ones(shape);terrain_noise=[]
        for ratio,amp in [(.16,.32),(.065,.18),(.022,.08)]:
            noise=ndi.gaussian_filter(rng.normal(size=shape),max(1,char*ratio/step));noise/=max(noise[mask].std(),1e-12);terrain+=amp*noise;terrain_noise.append(noise)
        terrain=np.maximum(.12,terrain);mountains=[]
        if size=='largest':
            candidates=mask&(dist>max(1.3,char*.10));score=dist.copy();score[~candidates]=-1
            for m in range(2):
                iy,ix=np.unravel_index(np.argmax(score),shape);peak=np.array([E[iy,ix],N[iy,ix]]);mountains.append(dict(id=f'{ident}.mountain.{m+1}',east_north_km=peak.tolist()))
                radius=char*(.095 if m==0 else .083);bump=(4.0 if m==0 else 3.4)*np.exp(-((E-peak[0])**2+(N-peak[1])**2)/(2*radius**2));terrain+=bump
                score[((E-peak[0])**2+(N-peak[1])**2)<(char*.33)**2]=-1
        elif size=='large':
            # Pronounced hills and a curving valley, milder than the two
            # designed mountains on BI01.
            angle=(index*.91+.35);along=(E-centre[0])*np.cos(angle)+(N-centre[1])*np.sin(angle);across=-(E-centre[0])*np.sin(angle)+(N-centre[1])*np.cos(angle)
            valley=across-.22*char*np.sin(along/(char*.3));terrain*=1-.62*np.exp(-(valley/(char*.065+.08))**2)
        radial=np.hypot(E,N)/maprec['projection']['planet_radius_km'];weights=np.sinc(radial/np.pi)*step**2
        offset=np.where(kind==1,(local_w-datum)*(1-ramp),0);unit=terrain*coast_factor
        gain=(target-np.average(offset[mask],weights=weights[mask]))/np.average(unit[mask],weights=weights[mask])
        # A nearest-shore datum can differ slightly from water beneath a cell.
        # Impose dryness inside the height fit, not as a post-fit elevation edit.
        low_gain,high_gain=0.,gain*2
        for _ in range(54):
            gain=(low_gain+high_gain)/2;height=np.maximum(datum+offset+gain*unit,surface+.02)
            if np.average(height[mask]-datum,weights=weights[mask])>target:high_gain=gain
            else:low_gain=gain
        height=np.maximum(datum+offset+gain*unit,surface+.02)
        # Full coast vectors supply exact water-touching beach endpoints; the
        # first land-cell centres sit slightly inland of those endpoints.
        coast_terrain=ndi.map_coordinates(terrain,[(coast[:,1]-low[1])/step-.5,(coast[:,0]-low[0])/step-.5],order=1,mode='nearest');coast_height=np.where(beaches,coast_w,np.maximum(datum+gain*.30*coast_terrain,coast_w+.25))
        height[~mask]=np.nan
        for m in mountains:
            point=np.array(m['east_north_km']);zone=mask&((E-point[0])**2+(N-point[1])**2<(char*.10)**2);iy,ix=np.unravel_index(np.nanargmax(np.where(zone,height,np.nan)),shape);m.update(east_north_km=[float(E[iy,ix]),float(N[iy,ix])],elevation_m=float(height[iy,ix]),above_upstream_water_m=float(height[iy,ix]-datum))
        exact_area=float(weights[mask].sum());mean=float(np.average(height[mask]-datum,weights=weights[mask]));boundary_length=np.linalg.norm(np.roll(coast,-1,axis=0)-coast,axis=1)
        def share(m,den):return float(boundary_length[m&den].sum()/max(boundary_length[den].sum(),1e-12))
        checks[ident+'_no_grid_edge_clip']=not (mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any());checks[ident+'_mean_height']=abs(mean-target)<1e-9;checks[ident+'_size_retained']=abs(exact_area/area-1)<.04;checks[ident+'_one_land_body']=ndi.label(mask)[1]==1;checks[ident+'_within_existing_water']=bool(np.all(allowed[mask]));checks[ident+'_upstream_beaches_present']=bool(np.any(beaches&up));checks[ident+'_overfalls_cliffs']=bool(np.all(~beaches[over]));checks[ident+'_all_land_above_adjacent_water']=bool(np.all(height[mask]>surface[mask]-1e-6));checks[ident+'_exact_beach_contact']=bool(np.all(coast_height[beaches]==coast_w[beaches]));checks[ident+'_submerged_cliff_to_bed']=bool(np.all(coast_height[over]>coast_bed[over]))
        rows=dict(id=ident,size_class=size,target_mean_above_upstream_m=target,measured_area_weighted_mean_m=mean,upstream_water_datum_m=datum,area_km2=exact_area,general_area_km2=area,centroid_east_north_km=centre.tolist(),native_grid_origin_east_north_km=low.tolist(),grid_step_km=step,grid_shape=shape.tolist(),coast_east_north_km=coast.tolist(),coast_kind=np.where(over,3,np.where(beaches,1,2)).tolist(),coast_top_m=coast_height.tolist(),coast_receiving_water_m=coast_w.tolist(),coast_toe_bed_m=coast_bed.tolist(),shore_class_names={'1':'beach meeting local water','2':'sharp bank / cliff','3':'over-falls cliff to submerged bed'},crossed_falls=[r['id'] for r in crossed],coast_naturalization_bands=bands,shore_beach_length_fraction=dict(upstream=share(beaches,up),flanks=share(beaches,flank),downstream=share(beaches,down)),mountains=mountains,maximum_height_above_upstream_m=float(np.nanmax(height)-datum),overfalls_cliff_height_range_m=[float((coast_height-coast_bed)[over].min()),float((coast_height-coast_bed)[over].max())] if over.any() else None,source_panel=row['panel'])
        allrows.append(rows);arrays[ident+'_land']=mask;arrays[ident+'_terrain_m']=height;arrays[ident+'_water_before_island_m']=surface.astype(np.float32);arrays[ident+'_bed_before_island_m']=bed.astype(np.float32);arrays[ident+'_shore_kind_nearest']=kind
        raster_masks.append((low,step,mask))
    checks['two_mountains_on_largest']=len(allrows[0]['mountains'])==2
    # Quantify actual remaining wet fronts; islands replace only their own
    # footprints. Fronts outside those footprints remain exactly as approved.
    pp=ROOT/front['payload']['path']
    with np.load(pp,allow_pickle=False) as a:segments={r['id']:a[r['id']+'_segments_native_yx'] for r in front['fronts']}
    fronts=[]
    def island_at(en):
        hit=np.zeros(en.shape[:-1],bool)
        for low,step,mask in raster_masks:
            ix=np.floor((en[...,0]-low[0])/step).astype(int);iy=np.floor((en[...,1]-low[1])/step).astype(int);valid=(ix>=0)&(iy>=0)&(ix<mask.shape[1])&(iy<mask.shape[0]);hit[valid]|=mask[iy[valid],ix[valid]]
        return hit
    for ident,sg in segments.items():
        en=project(sg);length=np.linalg.norm(en[:,1]-en[:,0],axis=1);pieces=[];blocked=0.
        for pair,ll in zip(en,length):
            n=max(1,int(np.ceil(ll/.025)));ends=pair[0]+np.linspace(0,1,n+1)[:,None]*(pair[1]-pair[0]);mid=(ends[:-1]+ends[1:])/2;keep=~island_at(mid);blocked+=float((~keep).sum())*ll/n;pieces.extend(np.stack([ends[:-1][keep],ends[1:][keep]],axis=1))
        arrays[ident+'_remaining_segments_en_km']=np.asarray(pieces);fronts.append(dict(id=ident,original_front_km=float(length.sum()),island_interruption_km=blocked,remaining_front_km=float(length.sum()-blocked)));checks[ident+'_open_front_majority']=(length.sum()-blocked)/length.sum()>.5
    payload=report.with_name('CARRAND_BREAK_ISLAND_DESIGN_v3.npz')
    with payload.open('xb') as f:np.savez_compressed(f,**arrays)
    dest=report.with_name('CARRAND_BREAK_ISLAND_DESIGN_v3.json');write_new_json(dest,dict(schema='carrand-break-island-design-v3',inputs=cfg['inputs'],islands=allrows,fronts=fronts,checks={k:bool(v) for k,v in checks.items()},payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),height_reference='One upstream local-water datum per island; mean is area weighted. Beaches meet the adjacent local water. Over-falls cliffs continue to the pre-island bed.',scope='New review candidate implementing ten general author outlines, multiscale coasts, specified average heights, varied larger-island terrain and two largest-island mountains. Original water, beds and sources unchanged; no hydraulic computation or final terrain adoption.',geometry_approved=False,terrain_adopted=False,hydrology_computed=False))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),islands=[{k:r[k] for k in ['id','area_km2','upstream_water_datum_m','measured_area_weighted_mean_m','maximum_height_above_upstream_m','crossed_falls','mountains']} for r in allrows],fronts=fronts))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(__file__).with_name('register_carrand_break_islands_v2.py'))))
