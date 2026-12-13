"""Assemble the constructed 24/74 frontage without resampling and retain the separate water datum."""
import argparse
import csv
import json
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

EVIDENCE=Path(__file__).resolve().parent.parent
MODEL=EVIDENCE.parent
CRS_WKT='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
BANDS=('land_height_m','water_surface_m')

def journal(folder):
    path=folder/'journal/commit-000001.json'
    doc=load_json(path)
    blob=path.parent/doc['blob']['path']
    assert file_identity(blob)=={k:doc['blob'][k] for k in ('sha256','bytes')}
    return doc['state'],blob,path

def export(out):
    out.mkdir(parents=True,exist_ok=True)
    root=Path(os.environ['CEAROI_ROOT'])
    unit=EVIDENCE/'fh27'
    verified=load_json(unit/'check_r1/out/CHECK.json')
    assert verified['status']=='PASS' and verified['all_reach_sea']
    rows=[]
    for label in ('north','south'):
        state,blob,commit=journal(unit/(label+'_r1')/'out/terrain')
        declared.require_inside('lp',state['native_bbox'],root=root)
        assert file_identity(blob)['sha256']==verified['tiles'][f"{state['frame']['H']}x{state['frame']['W']}"]['terrain_blob_sha256']
        with np.load(blob,allow_pickle=False) as f:
            rows.append((state,{key:f[key] for key in (*BANDS,'latitude','longitude')},file_identity(commit),file_identity(blob)))
    dlat,dlon=(rows[0][0]['frame'][k] for k in ('dlat_deg','dlon_deg'))
    north=max(s['frame']['lat_n'] for s,*_ in rows)
    west=min(s['frame']['lon_w'] for s,*_ in rows)
    positions=[]
    for s,a,_,_ in rows:
        frame=s['frame']
        assert (frame['dlat_deg'],frame['dlon_deg'])==(dlat,dlon)
        y=(north-frame['lat_n'])/dlat
        x=(frame['lon_w']-west)/dlon
        assert np.allclose([y,x],np.round([y,x]),rtol=0,atol=1e-8)
        positions.append((round(y),round(x),frame['H'],frame['W']))
    h=max(y+i for y,x,i,j in positions); w=max(x+j for y,x,i,j in positions)
    grid=np.full((2,h,w),np.nan,dtype=np.float64)
    for (y,x,i,j),(_,a,_,_) in zip(positions,rows,strict=True):
        for ix,band in enumerate(BANDS):
            view=grid[ix,y:y+i,x:x+j]
            valid=np.isfinite(a[band])
            share=valid & np.isfinite(view)
            assert np.array_equal(view[share],a[band][share])
            view[valid]=a[band][valid]
    assert np.isfinite(grid[0]).sum()==verified['unique_dry_cells'] and np.isfinite(grid[1]).sum()==verified['marine_stage_cells']
    assert not np.any(np.isfinite(grid[0]) & np.isfinite(grid[1]))
    file=out/'LP_24-74_coastal_plain_50m.tif'
    transform=Affine(dlon,0,west,0,-dlat,north)
    with rasterio.open(file,'w',driver='GTiff',width=w,height=h,count=2,dtype='float64',
                       nodata=np.nan,compress='deflate',predictor=3,tiled=True,blockxsize=64,blockysize=64,
                       crs=CRS.from_wkt(CRS_WKT),transform=transform) as ds:
        ds.write(grid)
        for idx,band in enumerate(BANDS,1):
            ds.set_band_description(idx,band)
            ds.set_band_unit(idx,'m')
        ds.update_tags(planet_radius_m='10512070',vertical_datum='Cearoi planetary mean sea level',
                       terrainground='D-115 selected plain; coast at registered native face',
                       stage='D-116 first joined 50 m terrain; regional joins and fine shoreline pending')
    with rasterio.open(file) as ds:
        assert ds.descriptions==BANDS and ds.units==('m','m')
        assert '10512070' in ds.crs.to_wkt()
        for idx in (1,2):
            assert np.array_equal(ds.read(idx),grid[idx-1],equal_nan=True)
        for (y,x,i,j),(_,a,_,_) in zip(positions,rows,strict=True):
            px,py=ds.xy([y,y+i-1],[x,x+j-1])
            assert np.allclose(px,a['longitude'][[0,-1]],rtol=0,atol=1e-10) and np.allclose(py,a['latitude'][[0,-1]],rtol=0,atol=1e-10)
    stages=EVIDENCE/'cg27/stages_r2/out/STAGES.json'
    verified_stage=load_json(unit/'water_r1/out/WATER.json')
    assert file_identity(stages)['sha256']==verified_stage['grade_sha256']
    channels=load_json(stages)['channels']
    target=out/'LP_24-74_channel_levels.csv'
    with target.open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream)
        writer.writerow(['native_row','native_col','lake_head_fraction','example_stage_m_if_lake_35_m',
                         'example_stage_m_if_lake_105_m','distance_to_sea_m','receiving_row','receiving_col'])
        for r in channels:
            writer.writerow([*r['native_yx'],r['stage_fraction'],r['water_m_35'],r['water_m_105'],r['distance_to_sea_m'],*r['receiver_yx']])
    assert len(channels)==55
    result=dict(status='PASS',dimensions_yx=[h,w],dry_samples=verified['unique_dry_cells'],marine_samples=verified['marine_stage_cells'],
                area_km2=verified['unique_land_area_km2'],terrain=file_identity(file),channel_control=file_identity(target),
                conditional_water_stations=verified_stage['station_records'],normalized_stage_source=file_identity(stages),
                input_journals=[dict(commit=a,terrain_payload=b) for _,_,a,b in rows],landform='coastal level plain',
                construction_status='joined and checked; fine shore, regional neighbours and visual acceptance pending')
    (out/'DELIVERY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    try:
        export(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
