"""Install island ground and its independently recoverable land-to-sea drainage on the 50 m chart."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import time

import numpy as np
from scipy import ndimage

from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from topography import build, DIRECTIONS

HERE=Path(__file__).resolve().parent
SURVEY=HERE/'survey_r2/out'
SR='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
RADIUS=10512070.


def variant():
    hashes=[file_identity(HERE/n)['sha256'] for n in ('topography.py','erosion.py','build.py','gis.py')]
    return hashlib.sha256(''.join(hashes).encode()).hexdigest()[:10]


def selected():
    records=load_json(SURVEY/'SITES.json')['candidates']
    rows=[]
    for row in records:
        f=row['regional_fields'];item=row['island'];geo=row['dispatch']
        if geo and not (geo['formation'] or geo['authored_feature']) and f['region_id']==[0] and not any(f['canyon_trunk']) and not any(f['glacial']) and max(f['fjord_intensity'])==0:
            if not item.get('plateau_top_proposed_m') or any(i in str(row.get('lookup',[])).lower() for i in ('farhold-hotspot','titha-hotspot')):
                continue
            rows.append(row)
    return sorted(rows,key=lambda r:r['island']['area_km2'])


def grid(transform,box):
    a,b,c,d=box
    lat0,lon0=map(float,transform.latlon(0,0));lat1,lon1=map(float,transform.latlon(1,1))
    theta,lam=lat0-lat1,lon1-lon0
    # Use the widest parallel in the island window so every cell is at most 50 m.
    limit=np.clip(0.,min(lat0-theta*(a-.5),lat0-theta*(c-.5)),max(lat0-theta*(a-.5),lat0-theta*(c-.5)))
    lat=lat0-theta*((a+c)/2-.5)
    sy=int(np.ceil(RADIUS*np.deg2rad(theta)/50))
    sx=int(np.ceil(RADIUS*np.deg2rad(lam)*np.cos(np.deg2rad(limit))/50))
    hy=RADIUS*np.deg2rad(theta/sy);hx=RADIUS*np.deg2rad(lam/sx)*np.cos(np.deg2rad(lat))
    return sy,sx,hy,hx,(lam/sx,0,lon0+(b-.5)*lam,0,-theta/sy,lat0-(a-.5)*theta)


def geometry_areas(transform,height):
    lat=transform[5]+np.arange(height+1)*transform[4]
    return RADIUS**2*abs(np.deg2rad(transform[0]))*-np.diff(np.sin(np.deg2rad(lat)))*1.e-6


def basename(key,row):
    return 'lp-plateau-island-'+key+'-'+row['island']['gazetteer_id'].lower()


def make(row,store,policy,transform,work,key,*,surface_builder=build,constructor_file=None):
    q=row['island'];id=q['gazetteer_id'];box=row['box']
    declared.require_inside('lp',box,root=Path(os.environ['CEAROI_ROOT']))
    mpath=SURVEY/(id+'.npz')
    assert file_identity(mpath)==row['native_mask']
    with np.load(mpath) as f:native=f['dry']
    guide=np.load(SURVEY/(id+'-upl_mean.npy'))
    groups=np.load(SURVEY/(id+'-upl_group.npy'))
    # The modern inventory geometry and cap control the island. A surviving earlier
    # regional grade can orient plateau structure only on the matching island group.
    guide=np.where(groups==25000+q['body'],guide,0)
    sy,sx,hy,hx,aff=grid(transform,box)
    z,code,acc,dry,core,bump,cliff,centres=surface_builder(native,guide,sy,sx,hy,hx,q)
    h,w=z.shape
    apron=~dry & (ndimage.distance_transform_edt(~dry,sampling=(hy,hx))<=max(220.,4*max(hy,hx)))
    sea=np.zeros(z.shape,'float32');sea[~apron]=np.nan
    ground=z.copy();ground[~dry]=np.nan
    ly,lx=np.gradient(z,hy,hx);slope=np.rad2deg(np.arctan(np.hypot(ly,lx)))
    high=q['plateau_top_proposed_m']
    surviving=core & (z-bump>=.72*high) & (slope<=12.)
    ring=dry & ~ndimage.binary_erosion(dry)
    area=geometry_areas(aff,h)
    def km(mask):return float(np.dot(mask.sum(axis=1),area))
    design=km(core)/km(dry);remaining=km(surviving)/km(dry)
    tif=work/'island.tif'
    np.save(work/'ground.npy',ground);np.save(work/'stage.npy',sea)
    write(work/'grid.json',dict(island=id,registry=declared.record()['registry_sha256'],transform=list(aff)))
    gis=Path(os.environ['CEAROI_ROOT'])/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    subprocess.run([str(gis),'-B',str(HERE/'gis.py'),str(work)],check=True)
    saved=work/'controls.npz'
    np.savez_compressed(saved,receiver=code,directions=np.array(DIRECTIONS,'int8'),province=np.packbits(core),
        cliff_reaches=np.packbits(ring & (cliff>.5)),
        prominence_m=bump.astype('float32'),native_dry=native,box=box,subdivision=[sy,sx],transform=list(aff)[:6],
        candidate_top_m=high,shore_stage_m=0)
    group=basename(key,row)
    base='islands/'+key+'/'+id
    raster='terrain/'+base+'/land-and-marine-stage-50m.tif'
    drainage='drainage/'+base+'/receivers-and-controls.npz'
    receipt='restart/'+base+'/construction.json'
    stats=dict(island=id,group=row['dispatch']['group'],formation=row['dispatch']['formation'],latitude=q['lat'],native_class=q['size_bin'],
        abundance=q['feature_category'],box=box,blocks=row['blocks'],raster=raster,drainage=drainage,
        samples=int(dry.sum()),water_apron_samples=int(apron.sum()),area_km2=km(dry),native_source_area_km2=q['area_km2'],
        intended_core_area=design,surviving_core_area=remaining,core_definition='Designed island plateau above 72% of its nominal height on slopes <=12 degrees, with added promontory relief subtracted. Incised gorges below this envelope are excluded.',
        island_plateau_target_m=high,nominal_blocks=q['plateau_blocks'],block_centres_local_km=centres,plateau_core_elevation_percentiles_m=np.percentile(z[core],[5,50,95]).tolist(),
        dry_elevation_percentiles_m=np.percentile(z[dry],[0,10,50,90,99,100]).tolist(),
        coastal_exposure_share=float(np.mean(cliff[ring]>.5)),local_slopes_deg=np.percentile(slope[dry],[10,50,90,99]).tolist(),
        maximum_prominence_above_envelope_m=float(bump.max()),outlets=int((acc[~dry]>0).sum()),maximum_catchment_km2=float(acc[~dry].max()),
        receiving_runoff_km2=float(acc[~dry].sum()),nominal_metric_area_km2=float(dry.sum()*hy*hx/1e6),
        pitch_at_middle_m=[hy,hx],elevation_category='constructed candidate pending independent class, drainage and native relief review',
        lookup_rows=row['lookup'],source_native=row['native_mask'],registry=declared.record()['registry_sha256'],
        survey_identity=file_identity(SURVEY/'SITES.json'),constructor=file_identity(constructor_file or HERE/'topography.py'))
    write(work/'construction.json',stats)
    files={n:(p,file_identity(p)) for n,p in ((raster,tif),(drainage,saved),(receipt,work/'construction.json'))}
    return publish(store,group,files,dict(island=id,raster=raster,drainage=drainage,construction=receipt,
        dry_samples=stats['samples'],dry_area_km2=stats['area_km2'],eligible_for_area_accounting=False),policy,work)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);key=variant()
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    start=time.perf_counter();done=[];resumed=[]
    limit=int(os.environ.get('LP_ISLAND_BATCH','3'))
    rows=selected()
    for row in rows:
        name=basename(key,row);receipt=store/'releases'/(name+'.json')
        if receipt.exists():
            doc=load_json(receipt)
            if not all(file_identity(store/p)==v for p,v in doc['files'].items()):raise ValueError('Changed island '+name)
            resumed.append(name);continue
        if len(done)>=limit or (done and time.perf_counter()-start>125):break
        with tempfile.TemporaryDirectory(dir=args.work) as d:
            done.append(make(row,store,policy,tr,Path(d),key))
    write(args.out/'ISLANDS.json',dict(status='BUILT',variant=key,eligible=len(rows),installed=done,verified_prior=resumed))


if __name__=='__main__':dispatch(main)
