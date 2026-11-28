"""Extend the approved fjord form onto the unbuilt banks of the signed marine forks."""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator

from sites import (APPROVED, FRAME, HERE, MASTER, POLICY, PROFILE, SIZE, STORE,
                   dispatch, save, signed_profiles)
from cearoi_native_geom_v1 import NativeTransform
from chart import inverse, project
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.obligations.epoch import require_fjord_epoch,fjord_product_tag
from world_model.safe_io import file_identity, load_json

sys.path.insert(0, str(HERE.parent/'fv31'))
sys.path.insert(0, str(HERE.parent/'fv32'))
from form import carve, fabric, fair_path, network_surface
from relief import drain_new_depressions, recut
from banks import classified_bed, pins, fixed_section, fit
from bay import fit_local_bay, touches_outer_shelf
from regional_support import shelf, coastal_strip

PITCH=50.
NO=-9999.
HALO=160
NATIVE='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
REGION='v3_new_world/modeling/intermediates/rf1/fjord_regions_20260926_v2_lp/lp_fjord_regions.npz'

class Geography:
    def __init__(self, root, p):
        self.tf=NativeTransform.from_json(root/FRAME)
        self.origin=np.array(self.tf.latlon(0,0))
        self.step=np.array(self.tf.latlon(1,1))-self.origin
        with np.load(root/NATIVE) as src:
            self.cls,self.lake=src['cls'],src['lake_id']
        with np.load(root/REGION) as src:
            self.region,self.upland=src['region'],src['t']
        cargo=HERE.parent/'fc29/cargo_r1/out/cells.npz'
        with np.load(cargo) as src:
            cells=src['checked_native_yx'];self.cargo=cells[:,0]*8192+cells[:,1]
        self.p=p
        off=p['feature_offsets']
        lat,lon=self.tf.latlon(*p['native_yx'].T)
        ry,cx,k=project(lat,lon)
        self.xx=cx*PITCH;self.yy=-ry*PITCH
        self.bounds=np.stack([np.minimum.reduceat(self.xx,off[:-1]),np.minimum.reduceat(self.yy,off[:-1]),
            np.maximum.reduceat(self.xx,off[:-1]),np.maximum.reduceat(self.yy,off[:-1])],axis=1)
        self.width=np.maximum.reduceat(p['width_m'],off[:-1])
        self.denied=set(load_json(HERE.parent/'wc29/build_r1/out/REGIONS.json')['affected_slots'])
        self.special=[]
        for n in (1,2):
            rect=load_json(STORE/f'restart/fjords/r13-{n}/revised-grid.json')['circled_region_native_yxyx']
            self.special.append(rect)

    def surface(self,x,y):
        lat,lon=inverse(-y/PITCH,x/PITCH)
        ny=(lat-self.origin[0])/self.step[0];nx=(lon-self.origin[1])/self.step[1]
        yl,xl=max(0,int(ny.min())-12),max(0,int(nx.min())-12)
        yh,xh=min(self.cls.shape[0],int(ny.max())+14),min(self.cls.shape[1],int(nx.max())+14)
        region=np.s_[yl:yh,xl:xh];ys=ny-yl;xs=nx-xl
        iy=np.clip(np.floor(ny+.5).astype(int),0,self.cls.shape[0]-1)
        ix=np.clip(np.floor(nx+.5).astype(int),0,self.cls.shape[1]-1)
        local_sea=(self.cls[region]<=1)&(self.lake[region]==0)
        native_m=(np.pi*10512070./180.)*abs(self.step)*[1.,np.cos(np.radians(lat.mean()))]
        if np.all(local_sea) or not np.any(local_sea):
            sea=np.full(x.shape,50000. if local_sea.all() else -50000.)
        else:
            signed=.5*(nd.distance_transform_edt(local_sea,sampling=native_m)-
                nd.distance_transform_edt(~local_sea,sampling=native_m))
            sea=nd.gaussian_filter(nd.map_coordinates(signed,[ys,xs],order=1,mode='nearest'),11,mode='nearest')
        t=self.upland[region].astype(float);mask=self.region[region]>0
        if mask.any():
            t=t[tuple(nd.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
        high=PchipInterpolator([0,1/3,1],[2000.,1500.,700.])(
            np.clip(abs(nd.map_coordinates(t,[ys,xs],order=1,mode='nearest')),0,1))
        fresh=(self.lake[iy,ix]>0)|np.isin(self.cls[iy,ix],[2,3])|np.isin(iy*8192+ix,self.cargo)
        reserved=fresh.copy()
        for y0,x0,y1,x1 in self.special:
            reserved|=(ny>=y0)&(ny<=y1)&(nx>=x0)&(nx<=x1)
        return sea,high,reserved, (self.region[iy,ix]>0), (self.cls[iy,ix]<=1)

    def controls(self,x,y):
        p=self.p;xa,ya,xb,yb=self.bounds.T;radius=self.width*.75+1900.
        pick=np.flatnonzero((xb+radius>=x.min())&(yb+radius>=y.min())&
            (xa-radius<=x.max())&(ya-radius<=y.max()))
        paths={};features=[];excluded=False
        for i in sorted(pick,key=lambda j:int(p['source_role'][j])):
            parent=p['parent_index'][i]
            if i in self.denied or p['feature_id'][p['root_index'][i]]=='LP_trunk_795' or p['stage_m'][i]!=0 or p['status'][i]!=0:
                excluded=True
                continue
            a,b=p['feature_offsets'][i:i+2]
            s=p['chainage_m'][a:b];z=p['floor_m'][a:b];width=p['width_m'][a:b]
            xx=self.xx[a:b];yy=self.yy[a:b]
            # Only genuinely submerged centres instruct a wet cut. The exposed
            # end of a rising profile belongs to the separately built dry valley.
            wet=z<-.01
            if not np.any(wet):continue
            k=int(np.flatnonzero(wet)[-1])+1
            s,z,width,xx,yy=(v[:k] for v in (s,z,width,xx,yy))
            ok=np.r_[True,np.diff(s)>.01]
            line=np.column_stack([s,xx,yy,z,width])[ok]
            if len(line)<2 or line[-1,0]<25:continue
            role=int(p['source_role'][i])
            child_stations=p['parent_station_m'][(p['parent_index']==i)&(p['source_role']<=4)]
            pins=np.unique(np.clip(np.r_[line[:,0],child_stations],line[0,0],line[-1,0])) if role<=4 else np.array([line[0,0],line[-1,0]])
            shift=np.zeros(2)
            if role>4 and str(parent) in paths:
                parent_path=paths[str(parent)]
                st=p['parent_station_m'][i]
                shift=np.array([np.interp(st,parent_path[:,0],parent_path[:,j]) for j in (1,2)])-line[0,1:3]
            # Source polylines are in increasing inland station order and their
            # branch joins are already explicit. Fair the intervening lengths.
            paths[str(i)]=fair_path(line,pins,role,shift)
            features.append(dict(i=int(i),role=role))
        return paths,features,excluded

def previous(ds,aff,shape):
    h,w=shape
    bounds=(aff.c,aff.f-h*PITCH,aff.c+w*PITCH,aff.f)
    win=from_bounds(*bounds,ds.transform).round_offsets().round_lengths()
    return ds.read(window=win,boundless=True,fill_value=NO)

def tile(geo,ds,approved,tile_rc,rows=SIZE,cols=SIZE,capture_east=0,regional=False,captures=(0,0,0,0)):
    by,bx=tile_rc
    shape=(rows+2*HALO,cols+2*HALO)
    r,c=np.indices(shape)
    gy=by*SIZE-HALO;gx=bx*SIZE-HALO
    x=(gx+c+.5)*PITCH;y=-(gy+r+.5)*PITCH
    aff=from_origin(gx*PITCH,-gy*PITCH,PITCH,PITCH)
    if not regional and touches_outer_shelf(STORE,aff,shape,ds.crs):return None,'Shared halo with installed 250 m outer shelf controls'
    sea,upland,reserved,fjord,native_sea=geo.surface(x,y)
    paths,features,excluded=geo.controls(x,y)
    if not paths:return None,'No submerged ordinary guides'
    if excluded:return None,'Shared halo with controlled inland, canonical overlap or revised-valley profiles'
    if np.any(reserved):return None,'Shared halo with fixed freshwater, cargo or revised-mouth footprint'
    old=previous(ds,aff,shape)
    shelf_input=shelf(STORE,aff,shape,ds.crs) if regional else np.full_like(old,NO)
    shelf_cells=shelf_input[0]!=NO
    old[:,shelf_cells]=shelf_input[:,shelf_cells]
    oldwet=old[1]!=NO;fixed=old[0]!=NO
    if np.any(oldwet&(old[1]!=0)):return None,'Independent fixed inland stage'
    if np.any(fixed & ~oldwet):return None,'Verified upper dry valley or revised banks in halo'
    # Read the previous approved fork in the same physical grid. Its numerical
    # terrain and stages own their entire footprint.
    accepted=previous(approved,aff,shape)
    immutable=accepted[0]!=NO
    bank,target,weight,axis,spine=network_surface(x,y,paths,features)
    ordinary=classified_bed(STORE,aff,old,[f['i'] for f in features])
    ordinary &= ~shelf_cells
    anchor=pins(aff,shape,paths,features,geo.p,oldwet)
    protected=fixed & (~ordinary | anchor)
    required=protected | (native_sea & oldwet)
    bank=fixed_section(bank,old[0],protected)
    if required.any():
        margin=180.-nd.distance_transform_edt(~required)*PITCH
        bank=np.logaddexp(bank/145.,margin/145.)*145.
    wet,z,area,plane=carve(x,y,bank,sea,target,weight,axis,spine,upland,required)
    if required.any() and not np.all(wet[required]):raise ValueError('A signed or pre-existing marine water control is dry')
    z,bay,bay_distance,bay_datum=fit_local_bay(x,y,wet,z,paths,features,axis,oldwet)
    z=fit(z,wet,protected,old[0])
    if not wet.any() or wet.all():return None,'No exposed rock/water contact on the expanded chart'
    change,flux,_=recut(z,wet,plane,area,upland,fabric(x,y))
    edge=np.zeros(shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    refined=np.where(wet,z,np.maximum(.001,z+change)).astype('float32')
    refined=drain_new_depressions(refined,z.astype('float32'),wet,edge)
    use=(fjord | (axis<2500.)) & ~reserved
    # The separate shelf constructor owns the offshore chart. Supply only the
    # marine approach beside a published fjord and dry relief in its district.
    if oldwet.any():
        near=nd.distance_transform_edt(~oldwet)*PITCH<1800.
        use &= (~native_sea | near)
        use |= wet & native_sea & near & ~reserved
    else:
        use &= ~native_sea
    use |= bay & ~reserved
    use |= (~wet) & ~reserved & (bay_distance<6000.) & (sea>-2000.)
    strip=coastal_strip(wet,bay,bay_distance,reserved) & ~use if regional else np.zeros(shape,bool)
    use |= strip
    if hasattr(geo, "d110"):
        native_ground,detailed=geo.d110.flags(x,y)
        use=np.where(native_ground,detailed & ~reserved,use)
    wet_stage=np.where(wet,0.,NO).astype('float32')
    # Keep assigned depths and stations exact. Ordinary atlas ownership was
    # established separately before replacing a prototype bed or bank.
    zfinal=np.where(use,refined,NO);stage=np.where(use,wet_stage,NO)
    protected|=(fixed & ~use)
    zfinal[protected]=old[0,protected];stage[protected]=old[1,protected]
    zfinal[immutable]=accepted[0,immutable];stage[immutable]=accepted[1,immutable]
    nt,st,wt,et=captures
    if max(nt,st,wt,et,capture_east)>HALO:raise ValueError('Requested output exceeds physical halo')
    center=np.s_[HALO-nt:HALO+rows+st,HALO-wt:HALO+cols+et+capture_east]
    data=np.stack([zfinal[center],stage[center]]).astype('float32')
    chartwet=data[1]!=NO
    groups,_=nd.label(chartwet)
    exits=np.unique(np.r_[groups[0],groups[-1],groups[:,0],groups[:,-1],groups[oldwet[center]|immutable[center]]])
    unsupported=chartwet & ~np.isin(groups,exits[exits>0])
    assert not np.any(unsupported & (fixed[center]|immutable[center]))
    # Native shelf openings may terminate at the edge of available bed coverage.
    # Leave unconnected, unsounded water masked for the shelf join.
    data[:,unsupported]=NO
    fresh_land=(data[0]!=NO)&(data[1]==NO)&~fixed[center]&~immutable[center]
    new_wet=(data[1]!=NO)&~fixed[center]&~immutable[center]
    if fresh_land.sum()<200:return None,'No substantive new dry fjord wall in this tile'
    signed=~immutable[center]&protected[center]
    np.testing.assert_array_equal(data[:,signed],old[:,center[0],center[1]][:,signed])
    metrics=dict(dry_added=int(fresh_land.sum()),wet_added=int(new_wet.sum()),fixed_previous=int(signed.sum()),
        exact_approved=int(immutable[center].sum()),features=len(features),signed_traces=sum(f['role']<5 for f in features),
        max_height_m=float(data[0,fresh_land].max()),dry_change_p50_p95_m=np.percentile(abs(change[center][fresh_land]),[50,95]).tolist(),
        change50_cells=int(np.sum(abs(change[center][fresh_land])>.05)),active_cells=int((data[0]!=NO).sum()))
    released=(ordinary & ~protected & ~immutable)[center]
    metrics.update(regraded_bed=int(np.sum(released & (data[1]!=NO) & (data[0]!=old[0][center]))),
        former_wet_now_dry=int(np.sum(released & (data[1]==NO))),
        fixed_drawn_stations=int(np.sum(anchor[center])),geometry_refined=True,version=3,local_bay_water=int((bay[center] & (data[1]!=NO)).sum()),
        remaining_unbuilt=int((data[0]==NO).sum()),
        new_water_deferred_for_shelf_join=int(unsupported.sum()))
    masks=dict(ordinary_released=released,drawn_pins=anchor[center],fixed=signed)
    if regional:
        coast=strip[center] & fresh_land
        masks.update(shelf=shelf_cells[center],new_coastal_face=coast)
        metrics.update(version=4,retained_shelf_display_cells=int(shelf_cells[center].sum()),
            retained_shelf_halo_cells=int(shelf_cells.sum()),new_coastal_face_cells=int(coast.sum()),
            coastal_face_native_classes={},coastal_face_separation_m=[])
        if coast.any():
            la,lo=inverse(-y[center][coast]/PITCH,x[center][coast]/PITCH)
            iy=np.floor((la-geo.origin[0])/geo.step[0]+.5).astype(int)
            ix=np.floor((lo-geo.origin[1])/geo.step[1]+.5).astype(int)
            cl,counts=np.unique(geo.cls[iy,ix],return_counts=True)
            metrics['coastal_face_native_classes']={str(int(k)):int(v) for k,v in zip(cl,counts)}
            ds_bay=nd.distance_transform_edt(~bay)[center][coast]*PITCH
            metrics['coastal_face_separation_m']=[float(ds_bay.min()),float(ds_bay.max())]
    return (data,from_origin(bx*SIZE*PITCH,-by*SIZE*PITCH,PITCH,PITCH),metrics,masks),'ok'

def write(path,data,crs,aff):
    with rasterio.open(path,'w',driver='GTiff',width=data.shape[2],height=data.shape[1],count=2,
        tiled=True,blockxsize=128,blockysize=128,dtype='float32',transform=aff,crs=crs,nodata=NO,compress='deflate',predictor=3) as ds:
        ds.write(data)
        ds.set_band_description(1,'Terrain or bed elevation (m)');ds.set_band_description(2,'Water surface (m)')
        ds.set_band_unit(1,'m');ds.set_band_unit(2,'m')

def run(a):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256']
    require_fjord_epoch(reg)
    assert reg==load_json(HERE.parent/'rr46/BINDING_INPUTS.json')['registry_sha256']
    plan=load_json(HERE/'sites_r2/out/SITES.json')
    p=signed_profiles();geo=Geography(root,p)
    reviewed=load_json(APPROVED);baseline=Path(reviewed['terrain'])
    assert file_identity(baseline)['sha256']=='14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34'
    policy=load_json(POLICY);done={};skipped={}
    for f in sorted(HERE.glob('build_r*/out/BUILT.json')):
        prev=load_json(f)
        for row in prev['products']:
            if row.get('version')==3:done[tuple(row['tile'])]=row
        for row in prev['deferred']:skipped[tuple(row['tile'])]=row
    pending=[s for s in plan['queue'] if tuple(s['tile']) not in done and tuple(s['tile']) not in skipped]
    completed=[];deferred=[];visited=set()
    with rasterio.open(STORE/MASTER) as ds, rasterio.open(baseline) as approved:
        for plate in range(1,6):
            for site in (s for s in pending if s['plate']==plate):
                key=tuple(site['tile'])
                if key in visited:continue
                visited.add(key)
                result,reason=tile(geo,ds,approved,key)
                if result is None:
                    deferred.append(dict(tile=list(key),plate=plate,branch=site['branch'],reason=reason))
                    continue
                data,aff,metrics,masks=result
                token=f'p{plate}-r{key[0]}-c{key[1]}-v3'
                with tempfile.TemporaryDirectory(dir=a.work) as temp:
                    local=Path(temp);tif=local/'terrain.tif';write(tif,data,ds.crs,aff)
                    with rasterio.open(tif) as test:np.testing.assert_array_equal(test.read(),data)
                    producer={f.name:file_identity(f) for f in (Path(__file__),Path(__file__).resolve().parent/'eligible.py',HERE/'banks.py',HERE/'bay.py',
                        HERE.parent/'fv31/form.py',HERE.parent/'fv32/relief.py',HERE.parent/'rr46/EPOCH_BRIDGE.json',
                        HERE.parent/'rr46/BINDING_INPUTS.json',HERE.parent.parent/'obligations/epoch.py')}
                    tag=fjord_product_tag(file_identity(tif),producer,reg,plan['source'])
                    prefix='terrain/fjords/v5/'+token+'-'+tag
                    files={prefix+'/terrain.tif':(tif,file_identity(tif))}
                    record=dict(**site,**metrics,source_plan=plan['source'],terrain=prefix+'/terrain.tif',
                        identity=file_identity(tif),approved=file_identity(baseline),registry=reg,
                        producer=producer,
                        stage_m=0.,pitch_m=PITCH,context_m=HALO*PITCH,
                        bounds=[aff.c,aff.f-SIZE*PITCH,aff.c+SIZE*PITCH,aff.f])
                    mask_file=local/'owned.npz';np.savez_compressed(mask_file,**masks)
                    record['ownership']='restart/'+prefix[8:]+'/owned.npz'
                    files[record['ownership']]=(mask_file,file_identity(mask_file))
                    record['producer']['banks.py']=file_identity(HERE/'banks.py')
                    record['producer']['bay.py']=file_identity(HERE/'bay.py')
                    r=local/'restart.json';save(r,record)
                    files['restart/'+prefix[8:]+'/restart.json']=(r,file_identity(r))
                    pub=publish(STORE,'fjord-v5-'+token+'-'+tag, files,
                        dict(plate=plate,scope='50 m marine fork and ice-scoured walls',registry=reg),policy,local)
                    assert file_identity(STORE/record['terrain'])==record['identity']
                    completed.append(dict(**record,release=pub['manifest']))
                break
    save(a.out/'BUILT.json',dict(status='PASS',products=completed,deferred=deferred,previously_done=len(done),
        queue=plan['distinct_tiles'],source=plan['source'],registry=reg))
    assert len(completed)>0,'No eligible new fork tiles in this batch'

if __name__=='__main__':
    dispatch(run)
