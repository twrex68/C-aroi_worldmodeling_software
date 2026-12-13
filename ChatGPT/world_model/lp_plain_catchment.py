"""Build a complete D-115 coastal watershed on the registered northeastern LP regional terrain."""
import heapq
from pathlib import Path

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
import l3_plains_stage_v153 as plains
from .contracts import ContractError
from .district_carver import LEVEL_PLAIN_FORM,LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from .district_descriptors_v5 import generated_metric_summary
from .lp_district_window import INPUTS,grid_window
from .lp_level_plain_bindings import AcceptedPlains
from .lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from .lp_terrain_bindings import MODEL,checked_sha
from .obligations import declared
from .safe_io import load_json

EV=MODEL/'evidence'
CENSUS=EV/'is28/census_r2/out'
REGIONAL=EV/'ro28/region_r1/out/REGIONAL_BASE.npz'
REG_SHA='6d433b9ce234a54bfda286a73527f136216d8907acffec1287b02d7b0af505cd'
OFFSETS=[(-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)]
NY,NX=45,28


def _need(ok,message):
    if not ok:
        raise ContractError(message)


def raw_receivers(z,active,dy,pitch):
    h,w=z.shape
    padded=np.pad(z,1,constant_values=np.nan)
    ids=np.arange(z.size,dtype=np.int32).reshape(h,w)
    rec=np.full(z.shape,-1,np.int32)
    steep=np.zeros(z.shape)
    for v,u in OFFSETS:
        other=padded[1+v:1+v+h,1+u:1+u+w]
        grade=(z-other)/np.hypot(v*dy,u*pitch[:,None])
        chosen=active&(grade>steep)
        steep[chosen]=grade[chosen]
        rec[chosen]=ids[chosen]+v*w+u
    return rec


def minimal_drainage(z,dry,wet):
    """Smallest local raw lift admitting a strictly descending in-basin path."""
    h,w=z.shape
    solved=z.copy()
    seen=wet.copy()
    q=[(0.,int(y),int(x)) for y,x in np.argwhere(wet)]
    heapq.heapify(q)
    while q:
        elev,y,x=heapq.heappop(q)
        for v,u in OFFSETS:
            yy,xx=y+v,x+u
            if yy<0 or xx<0 or yy>=h or xx>=w or seen[yy,xx] or not dry[yy,xx]:
                continue
            seen[yy,xx]=True
            solved[yy,xx]=max(z[yy,xx],elev+.00002)
            heapq.heappush(q,(solved[yy,xx],yy,xx))
    _need(np.all(seen[dry]),'Fine land is disconnected from the open sea')
    return solved


def check_routes(field,dry,water,dy,pitch):
    valid=np.isfinite(field)
    receivers=raw_receivers(field,valid&~water,dy,pitch)
    dest=receivers.ravel().copy()
    original=np.arange(dest.size)
    stalled=dest<0
    dest[stalled]=original[stalled]
    for _ in range(dest.size.bit_length()): dest=dest[dest]
    hits=np.unique(dest[dry.ravel()])
    edge=ndimage.binary_dilation(dry,np.ones((3,3),bool))&valid&~dry&~water
    border_rec=receivers[edge]
    inside=dry.ravel()
    incoming=int(np.count_nonzero((border_rec>=0)&inside[np.maximum(border_rec,0)]))
    outgoing=int(np.sum(~(inside|water.ravel())[np.maximum(receivers[dry],0)]))
    bad=valid&~water&(receivers>=0)&(dry!=inside[np.maximum(receivers,0)])&~water.ravel()[np.maximum(receivers,0)]
    coords=np.argwhere(bad)
    examples=[]
    for y,x in coords[:12]:
        v,u=np.unravel_index(receivers[y,x],field.shape)
        examples.append([int(y),int(x),int(v),int(u),round(float(field[y,x]),5),round(float(field[v,u]),5)])
    return receivers,dict(raw_sinks=int((stalled&inside).sum()),external_donors=incoming,
        dry_edges_crossing_divide=outgoing,all_reach_sea=bool(water.ravel()[hits].all()),
        fine_outlets=int(np.count_nonzero(water.ravel()[hits])),crossing_examples=examples)


def fit_divide_shoulders(surface,labels,dry,sea,dy,pitch):
    """Carve the least interior shoulder step needed to keep native divides on the sampling grid."""
    z=np.where(dry,surface,np.where(sea,0.,np.nan))
    h,w=z.shape
    for _ in range(12):
        rec=raw_receivers(z,dry,dy,pitch)
        safe=np.maximum(rec,0)
        crossing=dry&(rec>=0)&dry.ravel()[safe]&(labels!=labels.ravel()[safe])
        crossing[:2]=crossing[-2:]=False
        crossing[:,:2]=crossing[:,-2:]=False
        if not crossing.any():break
        changes={}
        for y,x in np.argwhere(crossing):
            yy,xx=np.unravel_index(rec[y,x],z.shape)
            worst=(z[y,x]-z[yy,xx])/np.hypot((yy-y)*dy,(xx-x)*pitch[y])
            options=[]
            for v,u in OFFSETS:
                nr,nc=y+v,x+u
                if not dry[nr,nc] or labels[nr,nc]!=labels[y,x]:continue
                distance=np.hypot(v*dy,u*pitch[y])
                wanted=z[y,x]-(worst+2.e-7)*distance
                decrement=z[nr,nc]-wanted
                if wanted>0 and decrement>=0:
                    options.append((decrement,int(nr),int(nc),wanted))
            if options:
                _,nr,nc,wanted=min(options)
                changes[nr,nc]=min(changes.get((nr,nc),np.inf),wanted)
        if not changes:break
        for (nr,nc),wanted in changes.items():z[nr,nc]=wanted
    return np.where(dry,z,surface)


def grade_divide_spills(surface,dry,wet,sea,land,dy,pitch):
    """Cut the already descending interior spill route just enough to retain its divide donors."""
    z=surface.copy()
    for _ in range(16):
        physical=np.where(land,z,np.where(sea,0.,np.nan))
        outside=raw_receivers(physical,dry,dy,pitch)
        outward=dry&(outside>=0)&land.ravel()[np.maximum(outside,0)]&~dry.ravel()[np.maximum(outside,0)]
        if not outward.any():break
        restricted=np.where(dry,z,np.where(wet,0.,np.nan))
        road=raw_receivers(restricted,dry,dy,pitch).ravel()
        changed=False
        for y,x in np.argwhere(outward):
            receiver=road[y*z.shape[1]+x]
            if receiver<0 or not dry.ravel()[receiver]:continue
            ey,ex=np.unravel_index(outside[y,x],z.shape)
            iy,ix=np.unravel_index(receiver,z.shape)
            out_grade=(z[y,x]-z[ey,ex])/np.hypot((ey-y)*dy,(ex-x)*pitch[y])
            target=z[y,x]-(out_grade+2.e-7)*np.hypot((iy-y)*dy,(ix-x)*pitch[y])
            while receiver>=0 and dry.ravel()[receiver] and target>0 and z.ravel()[receiver]>target:
                # Preserve every pre-existing downstream connection while grading the shoulder.
                if surface.ravel()[receiver]-target>.50:break
                changed=True
                z.ravel()[receiver]=target
                target-=.000025
                receiver=road[receiver]
        if not changed:break
    return z


def adjoining_ground(rows,grid):
    """Recover signed terrain and divide controls on the exact shared geographic samples."""
    dry=grid['dry']
    result=np.full(dry.shape,np.nan)
    rank=np.zeros(dry.shape,np.uint8)
    py,px=grid['row']['native_bbox'][:2]
    y0,x0=py*NY-grid['pad'],px*NX-grid['pad']
    sources=[]
    for row in rows:
        oy,ox=row['global_origin']
        h,w=row['frame']['H'],row['frame']['W']
        y,x=max(oy,y0),max(ox,x0)
        bottom,right=min(oy+h,y0+dry.shape[0]),min(ox+w,x0+dry.shape[1])
        if not (bottom>y and right>x):continue
        mine=np.s_[y-y0:bottom-y0,x-x0:right-x0]
        other=np.s_[y-oy:bottom-oy,x-ox:right-ox]
        blob=MODEL.parents[1]/row['journal']/row['blob']['path']
        checked_sha(blob,row['blob']['sha256'])
        with np.load(blob,allow_pickle=False) as packet:
            land=packet['land_height_m'][other]
            collar=packet['divide_collar_m'][other]
        _need(not np.any(np.isfinite(land)&dry[mine]),'Overlapping existing dry ownership')
        # The established watershed owns its true dry terrain. Its saved two-cell collar
        # fixes the opposite shoulder where both polygons will meet.
        z=np.where(np.isfinite(land),land,collar)
        priority=np.where(np.isfinite(land),2,1)
        active=np.isfinite(z)&grid['dry_native'][mine]
        if active.any():
            target=result[mine]
            prior=rank[mine]
            shared=active&np.isfinite(target)&(dry[mine]|((prior==2)&(priority==2)))
            _need(np.allclose(target[shared],z[shared],atol=1.e-6,rtol=0.),'Conflicting established shoulders')
            # Carry prior outside-only collars forward through a triple point. Where a
            # real dry owner is present its physical terrain has first priority.
            use=active&(priority>prior)
            target[use]=z[use]
            prior[use]=priority[use]
            sources.append(row['blob']['sha256'])
    return result,sources


def _native_surface(root,tr):
    checked_sha(REGIONAL,REG_SHA)
    with np.load(REGIONAL,allow_pickle=False) as f:
        a,b,c,d=map(int,f['native_bbox_yx'])
        z=f['regional_ground_m'].astype(float)
    cls=grid_window(root/INPUTS['partition'][0],'cls',[a,b,c,d])
    dry=np.isfinite(z)
    ocean=cls==0
    connected=np.zeros_like(ocean)
    connected[2336-a,7136-b]=True
    connected=ndimage.binary_propagation(connected,mask=ocean)
    base=np.where(connected,0,z)
    gy,gx=np.indices(base.shape)
    lat,lo=tr.latlon(gy+a,gx+b)
    rec=np.arange(base.size,dtype=np.int32).reshape(base.shape)
    grade=np.zeros_like(base)
    padded=np.pad(base,1,constant_values=np.nan)
    for v,u in OFFSETS:
        adj=padded[1+v:1+v+z.shape[0],1+u:1+u+z.shape[1]]
        step=planet.gc_km(lat,lo,*tr.latlon(gy+a+v,gx+b+u))
        slope=(base-adj)/step
        match=dry&(slope>grade)
        grade[match]=slope[match]
        rec[match]=(gy[match]+v)*z.shape[1]+gx[match]+u
    dest=rec.ravel()
    for _ in range(dest.size.bit_length()):dest=dest[dest]
    return (a,b),z,cls,connected,dest.reshape(z.shape)


class PlainCatchments:
    def __init__(self,root):
        self.root=Path(root)
        declared.require_inside('lp',[0,0,7572,8192],root=root)
        self.tr=NativeTransform.from_json(self.root/TRANSFORM)
        checked_sha(self.root/TRANSFORM,TRANSFORM_SHA)
        checked_sha(self.root/INPUTS['partition'][0],INPUTS['partition'][1])
        self.source=_native_surface(self.root,self.tr)
        roster=load_json(CENSUS/'CENSUS.json')
        self.rows={tuple(r['outlet_yx']):r for r in roster['candidates']}
        self.forms=AcceptedPlains()
        prof=MODEL.parents[1]/LEVEL_PLAIN_PROFILE
        checked_sha(prof,LEVEL_PLAIN_PROFILE_SHA256)
        self.targets=load_json(prof)['typical_values']
        self.ranges=load_json(prof)['referee_ranges']

    def sample(self,key,pad):
        row=self.rows[key]
        checked_sha(CENSUS/row['packet'],row['identity']['sha256'])
        with np.load(CENSUS/row['packet']) as f:
            native=f['native_yx']
        a,b,c,d=map(int,row['native_bbox'])
        ny=(c-a)*NY
        nx=(d-b)*NX
        fi=np.arange(-pad,ny+pad)
        fj=np.arange(-pad,nx+pad)
        fy=a-.5+(fi+.5)/NY
        fx=b-.5+(fj+.5)/NX
        lat,lon0=self.tr.latlon(fy,float(b))
        lat0,lon=self.tr.latlon(float(a),fx)
        _need(np.allclose(lon0,lon0[0]) and np.allclose(lat0,lat0[0]),'Unrotated native LP frame is required')
        dlat=float(lat[0]-lat[1]);dlon=float(lon[1]-lon[0])
        # Derive steps from the whole coordinate vectors to avoid cancellation at one adjacent pair.
        dlat=float((lat[0]-lat[-1])/(len(lat)-1));dlon=float((lon[-1]-lon[0])/(len(lon)-1))
        frame=dict(H=len(lat),W=len(lon),lat_n=float(lat[0]+dlat/2),lon_w=float(lon[0]-dlon/2),dlat_deg=dlat,dlon_deg=dlon)
        dy=dlat*planet.KM_PER_DEG*1000
        pitch=dlon*np.cos(np.radians(lat))*planet.KM_PER_DEG*1000
        _need(47<min(dy,pitch.min()) and max(dy,pitch.max())<=50.00001,'Physical samples exceed 50 m or leave an unsupported stretch')
        (ay,ax),regional,cls,marine,term=self.source
        ry,rx=np.broadcast_arrays(np.floor(fy[:,None]+.5).astype(int),np.floor(fx[None,:]+.5).astype(int))
        bounds=[int(ry.min()),int(rx.min()),int(ry.max())+1,int(rx.max())+1]
        declared.require_inside('lp',bounds,root=self.root)
        iy,ix=ry-ay,rx-ax
        ids=term[iy,ix]
        sea=marine[iy,ix]
        dry_native=np.isfinite(regional[iy,ix])
        ey,ex=key
        sink=(ey-ay)*regional.shape[1]+ex-ax
        dry=dry_native&(ids==sink)
        owned=ry*8192+rx
        _need(np.array_equal(np.unique(owned[dry]),np.sort(native[:,0]*8192+native[:,1])) and int(dry.sum())==len(native)*NY*NX,
              'Regional terminal and exact whole native footprint disagree')
        masks=self.forms.window(bounds)[0]
        _need(np.all(masks['accepted_level_plain'][(ry[dry]-bounds[0],rx[dry]-bounds[1])]),'Unsigned plain within watershed')
        wet=ndimage.binary_dilation(dry,structure=np.ones((3,3)))&sea
        fixed=np.zeros_like(dry)
        fixed[:]=False
        for v,u in [(-1,0),(1,0),(0,-1),(0,1)]:
            rolled=np.roll(ids,(v,u),axis=(0,1))
            other=np.roll(dry_native,(v,u),axis=(0,1))
            fixed|=dry_native&other&(rolled!=ids)
        # Territorial divides are face features of the native graph, shared by adjacent catchments.
        # Their registered crest is a single field in absolute frame coordinates.
        fixed[:2]=fixed[-2:]=False
        fixed[:,:2]=fixed[:,-2:]=False
        dist=ndimage.distance_transform_edt(~fixed,sampling=(dy,float(pitch.mean())))
        coastdist=ndimage.distance_transform_edt(~sea,sampling=(dy,float(pitch.mean())))
        y0,x0=max(0,iy.min()-2),max(0,ix.min()-2)
        y1,x1=iy.max()+3,ix.max()+3
        patch=np.where(marine[y0:y1,x0:x1],0.,regional[y0:y1,x0:x1])
        if not np.isfinite(patch).all():
            nearest=ndimage.distance_transform_edt(~np.isfinite(patch),return_distances=False,return_indices=True)
            patch=patch[tuple(nearest)]
        py,px=np.broadcast_arrays((fy-ay-y0)[:,None],(fx-ax-x0)[None,:])
        back=ndimage.map_coordinates(patch,np.stack((py,px)),order=1,mode='nearest')
        return dict(row=row,native=native,dry=dry,wet=wet,sea=sea,dry_native=dry_native,ry=ry,rx=rx,
            labels=ids,dist=dist,coastdist=coastdist,back=back,lat=lat,lon=lon,pitch=pitch,dy=dy,frame=frame,bounds=bounds,pad=pad)

    def _texture(self,ref,key):
        dy,pitch=ref['dy'],ref['pitch']
        h,w=ref['dry'].shape
        # The registered texture is generated on a fixed global footprint independent of proof padding.
        p=ref['pad']
        offset=p-6
        cut=np.s_[offset:h-offset or None,offset:w-offset or None]
        if offset==0: cut=np.s_[:,:]
        f=dict(ref['frame'])
        lat,lon=ref['lat'][cut[0]],ref['lon'][cut[1]]
        f.update(H=len(lat),W=len(lon),lat_n=float(lat[0]+f['dlat_deg']/2),lon_w=float(lon[0]-f['dlon_deg']/2))
        yy=np.arange(len(lat))
        heights=np.maximum(0.,(np.arange(len(lon))-.5)[None,:])*pitch[cut[0],None]*.00006
        base=heights.astype(np.float32)
        edge=np.zeros_like(base,bool)
        edge[[0,-1]]=True;edge[:,[0,-1]]=True
        sea=np.zeros_like(edge);sea[:,0]=True
        settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*self.targets['relief_1km_mw_m'])
        seed=20261119+key[0]*8192+key[1]
        z,_,rep=plains.carve_reference_district_network_first_form(base,np.zeros_like(edge),edge,sea,self.targets,
            metric_frame=f,spacing_m=50,seed=seed,enabled=True,taper_m=1000.,construction=settings)
        _need(rep['component_drainage_pass'],'Registered fine texture failed its own raw readback')
        out=np.zeros((h,w))
        out[cut]=z-base
        return out,seed

    def make(self,key,pad=6,*,texture_shares=(1.,.85,.7,.55,.4),adjoining=()):
        r=self.sample(key,pad)
        dry,wet=r['dry'],r['wet']
        tex,seed=self._texture(r,key)
        # Taper high-frequency structure at the inter-basin divide and at mapped marine contacts.
        taper=np.minimum(np.clip((r['dist']-155.)/275.,0.,1.),np.minimum(1.,r['coastdist']/350.))
        regional=r['back']*np.minimum(1.,r['coastdist']/300.)
        bank=np.maximum(0.,1.-r['dist']/220.)*np.minimum(1.,r['coastdist']/220.)
        base=regional+2.2*bank
        shaped=fit_divide_shoulders(base,r['labels'],r['dry_native'],r['sea'],r['dy'],r['pitch'])
        maximum_shoulder_cut_m=float(np.max((base-shaped)[dry]))
        base=shaped
        fixed,sources=adjoining_ground(adjoining,r)
        fixed_mask=np.isfinite(fixed)
        # Include all ordinary ground outside the explicit coastal grade and raised divide.
        core=dry&(r['dist']>220.)&(r['coastdist']>350.)
        results=[]
        chosen=None
        _need(bool(texture_shares) and all(s in (1.,.85,.7,.55,.4) for s in texture_shares),'Unknown class texture setting')
        for share in texture_shares:
            trial=base+tex*taper*share
            trial[fixed_mask]=fixed[fixed_mask]
            lifted=minimal_drainage(trial,dry,wet)
            lifted[fixed_mask]=fixed[fixed_mask]
            z=grade_divide_spills(lifted,dry,wet,r['sea'],r['dry_native'],r['dy'],r['pitch'])
            z[fixed_mask]=fixed[fixed_mask]
            full=np.where(r['dry_native'],z,np.where(r['sea'],0.,np.nan))
            rec,flow=check_routes(full,dry,r['sea'],r['dy'],r['pitch'])
            measurements=generated_metric_summary(full,core,r['frame'])['metrics']
            metrics={k:None if measurements[k] is None else float(measurements[k]) for k in self.ranges}
            failed=[k for k,v in metrics.items() if v is None or not self.ranges[k][0]<=v<=self.ranges[k][1]]
            record=dict(texture_share=share,metrics=metrics,outside=failed,**flow,
                complete_1km_windows=measurements['relief_1km_mw_m_centres'],
                spill_cut_samples=int(np.count_nonzero(z[dry]<lifted[dry])),maximum_spill_cut_m=float(np.max(lifted[dry]-z[dry])),
                repaired_pixels=int(np.sum(z[dry]>trial[dry])),maximum_raise_m=float(np.max(z[dry]-trial[dry])))
            results.append(record)
            if not failed and flow['all_reach_sea'] and not flow['raw_sinks'] and not flow['external_donors'] and not flow['dry_edges_crossing_divide']:
                chosen=(full,rec,record)
                break
        details=dict(outlet_yx=list(key),attempted=results,accepted=chosen is not None,seed=seed,plain_core_m=[220,350],
                     fixed_shared_dry_samples=int((fixed_mask&dry).sum()),adjoining_blob_sha256=sources,
                     maximum_shoulder_cut_m=maximum_shoulder_cut_m,measured_core_cells=int(core.sum()),native_cells=len(r['native']),fine_cells=int(dry.sum()),frame=r['frame'])
        if chosen is None:return None,details
        full,rec,record=chosen
        keep=np.where(dry,rec,-1).astype(np.int32)
        # The two-cell exterior is verification support, not extra production land.
        collar=ndimage.binary_dilation(dry,np.ones((3,3)),iterations=2)&~dry&~wet
        outputs=dict(land_height_m=np.where(dry,full,np.nan),water_surface_m=np.where(wet,0.,np.nan),receiver=keep,
                     native_y=r['ry'].astype(np.int16),native_x=r['rx'].astype(np.int16),latitude=r['lat'],longitude=r['lon'],
                     divide_collar_m=np.where(collar,full,np.nan),regional_base_m=np.where(dry,r['back'],np.nan))
        terminals=np.unique(rec[dry&(np.isin(rec,np.flatnonzero(wet)))])
        marine_ids=np.unique((r['ry']*8192+r['rx']).ravel()[terminals])
        _need(key[0]*8192+key[1] in marine_ids,'The signed regional marine outlet is missing from the fine terrain')
        details.update(selected=record,native_bbox=r['row']['native_bbox'],area_km2=r['row']['area_km2'],
                       global_fine_origin=[r['row']['native_bbox'][0]*NY-pad,r['row']['native_bbox'][1]*NX-pad],
                       marine_native_yx=[[int(v//8192),int(v%8192)] for v in marine_ids],
                       marine_samples=int(wet.sum()),pitch_meridian_m=r['dy'],pitch_parallel_m=[float(r['pitch'].min()),float(r['pitch'].max())],
                       fine_area_km2=float(np.sum(dry*r['pitch'][:,None])*r['dy']/1.e6),whole_native_coverage=1.)
        return outputs,details
