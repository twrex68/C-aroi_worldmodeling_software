"""Refine the F3 fork from local geography and signed confluences; retain a reproducible review surface."""
import argparse,json,os,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from form import fair_path,network_surface,carve,ease,PITCH
from diagnose import HERE,EV,PREV,CHECK,REGION,STORE

TF='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
NATIVE='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
PROFILE='drainage/fjords/s13/carve-profiles-v1.npz'
GEOG='+proj=longlat +R=10512070 +no_defs'
PAD=160

def save(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def native_geography(data,crs,x,y):
    tf=NativeTransform.from_json(data/TF)
    lon,lat=transform(crs,GEOG,x.ravel(),y.ravel())
    origin=np.array(tf.latlon(590.,4530.))
    basis=np.array([np.array(tf.latlon(590.+dy,4530.+dx))-origin for dy,dx in np.eye(2)])
    native=(np.column_stack([lat,lon])-origin)@np.linalg.inv(basis)+[590.,4530.]
    native=native.reshape((*x.shape,2))
    low=np.floor(native.min(axis=(0,1))).astype(int)-10
    high=np.ceil(native.max(axis=(0,1))).astype(int)+11
    region=np.s_[low[0]:high[0],low[1]:high[1]]
    with np.load(data/NATIVE) as z:sea=(z['cls'][region]<=1)&(z['lake_id'][region]==0)
    metres=np.pi*10512070./180.
    km_axes=metres*np.hypot(basis[:,0],basis[:,1]*np.cos(np.radians(origin[0])))
    signed=nd.distance_transform_edt(sea,sampling=km_axes)-nd.distance_transform_edt(~sea,sampling=km_axes)
    # Interpolate geography in the native metric frame. Smooth the directional
    # staircase smaller than the input lattice while retaining true sea contacts.
    signed*=.5
    iy,ix=(native-low).transpose(2,0,1)
    shelf=nd.map_coordinates(signed,[iy,ix],order=1,mode='nearest')
    shelf=nd.gaussian_filter(shelf,11,mode='nearest')
    with np.load(data/REGION) as z:
        t=z['t'][region].astype(float);mask=z['region'][region]>0
    if mask.any():
        t=t[tuple(nd.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
    support=nd.map_coordinates(t,[iy,ix],order=1,mode='nearest')
    assert np.isfinite(support).all() and np.max(abs(support))<=1.001
    highland=PchipInterpolator([0.,1/3,1.],[2000.,1500.,700.])(np.clip(abs(support),0,1))
    return shelf,highland,native

def paths_and_forks(old,features,fork,prof):
    paths={};saved={};anchors=[fork]
    for rec in sorted(features,key=lambda f:f['role']):
        i=rec['i'];line=old[str(i)];s=line[:,0]
        # Authored attachments on a parent are binding; generated arms can
        # follow the new tangent where the parent moves between drawn points.
        extra=[float(prof['parent_station_m'][f['i']]) for f in features
               if f['role']<=4 and prof['parent_index'][f['i']]==i]
        if rec['role']<=4:
            lo,hi=prof['feature_offsets'][i:i+2]
            extra.extend(prof['chainage_m'][lo:hi].tolist())
        if np.linalg.norm(line[:,1:3]-fork,axis=1).min()<.2:
            extra.append(s[np.argmin(np.linalg.norm(line[:,1:3]-fork,axis=1))])
        extra=np.unique(np.clip(extra,s[0],s[-1]))
        shift=np.zeros(2);parent=str(prof['parent_index'][i])
        if parent in paths and rec['role']>=5:
            p=paths[parent];ps=float(prof['parent_station_m'][i])
            shift=np.array([np.interp(ps,p[:,0],p[:,k]) for k in (1,2)])-line[0,1:3]
        res=fair_path(line,extra,rec['role'],shift)
        if rec['role']<=4:
            anchors.extend([line[0,1:3],line[-1,1:3]])
            anchors.extend(np.column_stack([np.interp(extra,s,line[:,k]) for k in (1,2)]))
        paths[str(i)]=res
    return paths,np.unique(np.round(anchors,6),axis=0)

def match_controls(bed,wet,fixed,prior):
    if not fixed.any():return bed,wet
    # Carry fixed heights into the new bed over a short gradient. At measured
    # samples use their original float32 values exactly.
    assert np.all(wet[fixed]),'Fixed marine depths must be inside a constructed bank'
    nearest=nd.distance_transform_edt(~fixed)
    bank_distance=nd.distance_transform_edt(wet)
    for scale in [25.,10.,4.,1.4]:
        delta=np.where(fixed,prior-bed,0.)
        influence=np.exp(-.5*(nearest/(scale*1.5))**2)
        den=nd.gaussian_filter(fixed.astype(float),scale)
        correction=nd.gaussian_filter(delta,scale)/np.maximum(den,1.e-10)
        supported=ease(bank_distance/np.maximum(1.,.48*nearest))
        bed=np.where(wet,np.minimum(-.002,bed+supported*influence*correction),bed)
    bed[fixed]=prior[fixed]
    return bed,wet

def run(a):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    previous=load_json(PREV);checks=load_json(CHECK);manifest=load_json(STORE/previous['release'])
    for product in previous['paths'][1:]:assert file_identity(STORE/product)==manifest['files'][product]
    with rasterio.open(STORE/previous['paths'][1]) as ds:
        baseline=ds.read();aff,profile,crs=ds.transform,ds.profile,ds.crs
    with np.load(STORE/previous['paths'][2]) as source,np.load(STORE/PROFILE) as p:
        paths,anchors=paths_and_forks(source,previous['features'],np.array(checks['source_fork_xy']),p)
        fixed=(source['protected']&~source['collar'])|source['native_marine']|source['fresh']|source['foreign_wins']
        fixed&=baseline[0]!=-9999
        historical_wet=fixed.copy()
        # A v3 replay discrepancy flagged old constructed banks as immutable in the
        # comparison. Regrade only cells attributed to this family by the actual
        # numerical atlas AND reproducing its depth bit for bit. Every other owner,
        # marine/freshwater control and drawn station keeps its inherited depth.
        from ownership import source_cells
        kind,slot,source_bed,owner_tiles=source_cells(STORE,aff,fixed.shape)
        local=np.isin(slot,[r['i'] for r in previous['features']])
        regrade=fixed&(kind==1)&local&(source_bed==baseline[0])&(source['foreign_bed_m']==-9999)
        # Native marine classification binds the wet surface. Within it, a role-1
        # atlas bed still belongs to the indicated generator. Role 2–6 controls,
        # other families, and every independent water or depth overlay are excluded.
        regrade&=~source['fresh']&~source['foreign_wins']
        ar,ac=rasterio.transform.rowcol(aff,anchors[:,0],anchors[:,1])
        ar=np.asarray(ar);ac=np.asarray(ac);inside=(ar>=0)&(ar<fixed.shape[0])&(ac>=0)&(ac<fixed.shape[1])
        regrade[ar[inside],ac[inside]]=False
        fixed&=~regrade
    # Work beyond all four visible edges to give the crop physical neighbours.
    h,w=baseline.shape[1:];pad=PAD
    r,c=np.indices((h+2*pad,w+2*pad))
    x=aff.c+(c-pad+.5)*PITCH;y=aff.f-(r-pad+.5)*PITCH
    window=np.s_[pad:pad+h,pad:pad+w]
    sea,highland,native=native_geography(data,crs,x,y)
    bank,target,weight,axis,spine=network_surface(x,y,paths,previous['features'])
    old=baseline[0];rr,cc=rasterio.transform.rowcol(aff,*checks['source_fork_xy']);fixed[rr,cc]=True
    # A fixed depth belongs inside a physical section, even at the edge of an old swath.
    # Build bank and depth support first, then solve the constrained shared valley bed.
    witness=np.zeros_like(x,dtype=bool)
    margin=np.full_like(x,-50000.)
    for depth,radius in [(0.,260.),(8.,310.),(25.,500.),(55.,820.),(85.,1040.),(120.,1370.)]:
        witness[window]=(fixed&(old< -depth))|(historical_wet if depth==0 else False)
        if witness.any():
            setback=nd.distance_transform_edt(~witness)*PITCH
            margin=np.maximum(margin,radius-setback)
    margin=nd.gaussian_filter(margin,3.1)
    bank=np.logaddexp(bank/160.,margin/160.)*160.
    required=np.zeros_like(x,dtype=bool);required[window]=historical_wet|fixed
    wet,z,area,sdf=carve(x,y,bank,sea,target,weight,axis,spine,highland,required)
    cut=z[window].copy();wet=wet[window].copy()
    assert np.all(baseline[1,fixed]==0) and np.all(old[fixed]<0)
    assert np.all(wet[historical_wet]),'Inherited wet support must remain connected to its banks'
    cut,wet=match_controls(cut,wet,fixed,old)
    z=np.stack([cut,np.where(wet,0.,-9999.)]).astype('float32')
    assert np.array_equal(z[:,fixed],baseline[:,fixed]) and np.isfinite(z).all()
    directory=a.out
    f=directory/'candidate.tif'
    profile.update(compress='deflate',predictor=3)
    with rasterio.open(f,'w',**profile) as ds:
        ds.write(z);ds.set_band_description(1,'Terrain or bed elevation (m)');ds.set_band_description(2,'Water surface (m)')
        ds.set_band_unit(1,'m');ds.set_band_unit(2,'m')
    with rasterio.open(f) as ds:np.testing.assert_array_equal(ds.read(),z)
    restart=directory/'restart.npz'
    np.savez_compressed(restart,**paths,anchor_xy=anchors,protected=fixed,legacy_wet=historical_wet,regraded_local=regrade,
        old_wet=baseline[1]!=-9999,candidate_wet=wet,glacial_margin_metres=sdf[window].astype('float32'),
        dry_contributing_area_cells=area[window].astype('int32'),native_yx_bounds=[native.min(axis=(0,1)),native.max(axis=(0,1))])
    report=dict(status='PASS',active=False,review_only=True,candidate=str(f),candidate_path=str(f),restart=str(restart),
            candidate_identity=file_identity(f),restart_identity=file_identity(restart),v3=previous['paths'][1],signed_manifest=previous['release'],
            registry_sha256=declared.record()['registry_sha256'],bounds=previous['projected_bounds_m'],shape=[h,w],pitch_m=PITCH,context_m=pad*PITCH,
            wet=int(wet.sum()),dry=int((~wet).sum()),fixed=int(fixed.sum()),original_no_data=int((old==-9999).sum()),
            closed_form_elevation_range_m=[float(cut.min()),float(cut.max())],source_profiles=PROFILE,source_masks=[NATIVE,REGION],
            local_regraded_samples=int(regrade.sum()),legacy_wet_stage_verified=int(historical_wet.sum()),numerical_ownership=owner_tiles,
            constructed_bay='Local seaward continuation inferred from the adjoining signed fjord bed; depth outside the previous measured area is modeled.',
            shoreline='Continuous native marine envelope and authored valley bank envelopes with bedrock-controlled lateral retreat.',
            dry_shore='Apply the subcell shore correction only on land adjacent to actual marine water.',
            full_plate_activation=False)
    save(directory/'BUILD.json',report)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
