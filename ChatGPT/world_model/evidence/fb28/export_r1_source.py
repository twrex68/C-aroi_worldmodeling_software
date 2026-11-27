"""Publish four verified original-art fjord terrain components without counting their beds as dry land."""
import argparse,json,os,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
NAME='northern-lp-authored-fjord-junctions-001'
SUB='northern-fjords/authored-junctions'
BANDS=['land_height_m','water_surface_m','seabed_m','red_trunk_wet','orange_branch_wet','prior_connected_marine']

def main(work,out):
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    audit=HERE/'check_r1/out/CHECK.json'
    controls=load_json(audit)
    assert controls['status']=='PASS' and len(controls['tiles'])==4
    sources=HERE/'plan_r5/out/SOURCE.json'
    assert file_identity(sources)['sha256']==controls['source_census_sha256']
    source_set=load_json(HERE/'plan_r5/out/JUNCTIONS.json')
    root=Path(os.environ['CEAROI_ROOT']);files={};selected=[];summaries=[]
    for tile in controls['tiles']:
        declared.require_inside('lp',tile['native_bbox'],root=root)
        plate=tile['plate'];key='trunk-'+tile['signed']['trunk'].split('_')[-1]
        selected.append(next(r for r in source_set if r['branch']['id']==tile['signed']['branch']))
        blob=REPO/tile['blob'];journal=REPO/tile['journal'];commit=journal/'commit-000001.json'
        assert file_identity(blob)['sha256']==tile['blob_sha256'] and file_identity(commit)['sha256']==tile['commit_sha256']
        frame=np.asarray(tile['axes_across_inward_east_north'])
        n,t=tile['cross_bounds_km'][0]*1000,tile['along_bounds_km'][0]*1000
        xx,yy=n*frame[0]+t*frame[1]
        affine=Affine(50*frame[0,0],50*frame[1,0],xx,50*frame[0,1],50*frame[1,1],yy)
        lat,lon=tile['origin_latlon']
        crs=CRS.from_proj4(f'+proj=ortho +lat_0={lat:.14f} +lon_0={lon:.14f} +R=10512070 +units=m +no_defs')
        local=work/(plate+'-'+key+'.tif');h,w=tile['shape']
        with np.load(blob,allow_pickle=False) as arrays,rasterio.open(local,'w',driver='GTiff',height=h,width=w,count=len(BANDS),dtype='float32',
            transform=affine,crs=crs,nodata=np.nan,tiled=True,blockxsize=64,blockysize=64,compress='deflate',predictor=3) as ds:
            for i,k in enumerate(BANDS,1):
                ds.write(arrays[k].astype(np.float32),i);ds.set_band_description(i,k);ds.set_band_unit(i,'m' if i<=3 else '1')
            ds.update_tags(datum='Cearoi planetary mean sea level',component='partial red/orange terrain cut',trunk=tile['signed']['trunk'],
                           branch=tile['signed']['branch'],source_plate=plate,source_checkpoint_sha256=tile['commit_sha256'])
        tiff='terrain/'+SUB+'/'+plate+'-'+key+'.tif'
        restart='restart/'+SUB+'/'+plate+'-'+key+'/journal/'
        files[tiff]=local;files[restart+'commit-000001.json']=commit;files[restart+blob.relative_to(journal).as_posix()]=blob
        summaries.append(dict(plate=plate,geo_tiff=tiff,restart_journal=restart,signed=tile['signed'],native_bbox=tile['native_bbox'],
                              corner_latlon=tile['corner_latlon'],projected_cross_km=tile['cross_bounds_km'],
                              projected_along_km=tile['along_bounds_km'],shape=tile['shape'],original_ink=tile['original_plate_witnesses'],
                              original_dry_now_water=tile['original_dry_now_water'],distinct_orange_new_wet=tile['distinct_orange_new_wet'],
                              former_dry_submerged_km2=tile['original_dry_now_water_km2'],dry_flank_samples=tile['dry_flank_cells'],
                              rebuilt_prior_water_bed_samples=tile['existing_water_with_rebuilt_bed'],all_bed_samples=tile['all_carved_beds']))
    raw=work/'FOUR_SIGNED_PAIRS.json';raw.write_text(json.dumps(selected,indent=1)+'\n',encoding='utf8')
    files['restart/'+SUB+'/signed-pairs.json']=raw
    files['drainage/'+SUB+'/verification.json']=audit
    files['drainage/'+SUB+'/source-ink-census.json']=sources
    summary=dict(spatial_units=summaries,original_dry_now_water=controls['original_dry_now_water'],
                 original_dry_now_water_km2=controls['original_dry_now_water_km2'],distinct_orange_new_wet=controls['distinct_orange_new_wet'],
                 rebuilt_bed_samples=controls['distinct_bed_cells'],whole_northern_network_complete=False,
                 scope='Four original red/orange junction component DEMs, newly submerged samples reported separately from dry terrain coverage.')
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    receipt=publish(Path(policy['destination']),NAME,{k:(v,file_identity(v)) for k,v in files.items()},summary,policy,work)
    (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',**receipt,**summary),indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
