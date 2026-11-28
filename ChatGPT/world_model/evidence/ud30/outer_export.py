"""Publish additional P9 hills and combine their true terrain with the installed river in GIS."""
import argparse
import json
import os
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from export import CRS_WKT,write

HERE=Path(__file__).resolve().parent

def vrt(file,frame,inner,dx,dy):
    root=ET.Element('VRTDataset',rasterXSize=str(frame['W']),rasterYSize=str(frame['H']))
    ET.SubElement(root,'SRS').text=CRS_WKT
    ET.SubElement(root,'GeoTransform').text=','.join(map(str,(frame['lon_w'],frame['dlon_deg'],0,frame['lat_n'],0,-frame['dlat_deg'])))
    for i,name in enumerate(('terrain_m','water_surface_m'),1):
        layer=ET.SubElement(root,'VRTRasterBand',dataType='Float64',band=str(i))
        ET.SubElement(layer,'Description').text=name;ET.SubElement(layer,'UnitType').text='m';ET.SubElement(layer,'NoDataValue').text='nan'
        def add(path,band,w,h,x,y):
            source=ET.SubElement(layer,'ComplexSource')
            ET.SubElement(source,'SourceFilename',relativeToVRT='1').text=path
            ET.SubElement(source,'SourceBand').text=str(band)
            ET.SubElement(source,'SrcRect',xOff='0',yOff='0',xSize=str(w),ySize=str(h))
            ET.SubElement(source,'DstRect',xOff=str(x),yOff=str(y),xSize=str(w),ySize=str(h))
            ET.SubElement(source,'NODATA').text='nan'
        if i==1:add('upper-hills/P9-valley-sides-50m.tif',1,frame['W'],frame['H'],0,0)
        add('east-shore/P9-hill-valley-50m.tif',i,inner['W'],inner['H'],dx,dy)
    ET.ElementTree(root).write(file,encoding='UTF-8',xml_declaration=True)

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    check=sorted(HERE.glob('outercheck_r*/out/CHECK.json'))[-1];v=load_json(check);assert v['status']=='PASS' and v['max_outer_above_own_R102_peak_m']<=1e-6
    source=HERE/v['construction'];b=load_json(source);declared.require_inside('lp',b['native_bbox'],root=root)
    blob=source.parent/'HILLS.npz';assert file_identity(blob)==v['result']==b['result']
    geo='terrain/P9/upper-hills/P9-valley-sides-50m.tif';drain='drainage/P9/upper-hills/P9-receivers-50m.tif'
    combined='terrain/P9/P9-hills-and-east-shore-50m.vrt';directory='restart/P9/upper-hills/'
    parent=load_json(store/'restart/P9/east-shore/build.json');f=b['frame'];bf=parent['frame']
    a,bx,c,d=b['native_bbox'];ia,ib,ic,id_=parent['inputs']['native_bbox'];dy=(ia-a)*f['sub_y'];dx=(ib-bx)*f['sub_x']
    transform=Affine(f['dlon_deg'],0,f['lon_w'],0,-f['dlat_deg'],f['lat_n'])
    common=dict(driver='GTiff',height=f['H'],width=f['W'],transform=transform,crs=CRS.from_wkt(CRS_WKT),
                tiled=True,blockxsize=256,blockysize=256,compress='deflate')
    work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp);land=tmp/'terrain.tif';flow=tmp/'flow.tif';overlay=tmp/'joined.vrt';index=tmp/'index.json'
        vrt(overlay,f,bf,dx,dy)
        with np.load(blob) as z:
            with rasterio.open(land,'w',**common,count=1,dtype='float64',nodata=np.nan,predictor=3) as ds:
                ds.write(z['land_height_m'],1);ds.set_band_description(1,'land_height_m');ds.set_band_unit(1,'m')
                ds.update_tags(basin='P9',district='LP-4',vertical_datum='Cearoi mean sea level',construction_sha256=file_identity(source)['sha256'])
            with rasterio.open(flow,'w',**common,count=1,dtype='uint8',nodata=255) as ds:
                ds.write(z['receiver_code'],1);ds.set_band_description(1,'downstream_fine_cell')
                ds.update_tags(direction_codes='0=N,1=W,2=E,3=S,4=NW,5=NE,6=SW,7=SE,255=refer to lower valley or unbuilt')
        spec=dict(terrain=geo,drainage=drain,all_p9_terrain=combined,earlier_terrain='terrain/P9/east-shore/P9-hill-valley-50m.tif',
            earlier_drainage='drainage/P9/east-shore/P9-receivers-50m.tif',native_controls=directory+'native-inputs.npz',
            restart=directory+'hills.npz',drained_side_valleys=directory+'tributary-profiles.json',earlier_release=b['source_native_release'],
            source_extent='All 2,231 original adjudicated P9 hill-valley native cells. Of the 978 native source-basin cells 274 have eligible hill terrain; 704 are in other protected forms.')
        write(index,spec)
        names={geo:land,drain:flow,combined:overlay,directory+'catalog.json':index,spec['restart']:blob,
            spec['native_controls']:HERE/'outercensus_r1/out/CONTROLS.npz',directory+'geography.json':HERE/'outercensus_r1/out/GEOGRAPHY.json',
            directory+'build.json':source,directory+'verified.json':check,spec['drained_side_valleys']:check.parent/'TRIBUTARIES.json'}
        info=dict(**{k:v[k] for k in ('dry_samples_by_block','dry_area_by_block_km2','dry_samples','dry_area_km2',
            'downstream_boundary_crossings','complete_native_source_hill_cells')},combined_terrain=combined,drainage=drain,terrain=geo,
            catalog=directory+'catalog.json',verified_tiles=1,profiled_tributaries=len(v['tributaries']))
        receipt=publish(store,'p9-east-shore-upper-hills-001',{k:(p,file_identity(p)) for k,p in names.items()},info,policy,work)
        for name,identity in load_json(store/receipt['manifest'])['files'].items():assert file_identity(store/name)==identity
        with rasterio.open(store/geo) as ds,rasterio.open(store/drain) as df,rasterio.open(store/combined) as joined,np.load(store/spec['restart']) as outer,np.load(store/'restart/P9/east-shore/terrain.npz') as inner:
            assert np.array_equal(ds.read(1),outer['land_height_m'],equal_nan=True) and np.array_equal(df.read(1),outer['receiver_code'])
            assert joined.descriptions==('terrain_m','water_surface_m') and joined.units==('m','m'),(joined.descriptions,joined.units)
            assert all(crs.is_geographic and '10512070' in crs.to_wkt() for crs in (joined.crs,ds.crs))
            assert joined.crs.to_dict()==ds.crs.to_dict(),(joined.crs.to_dict(),ds.crs.to_dict())
            terrain=outer['land_height_m'];water=np.full(terrain.shape,np.nan)
            at=np.s_[dy:dy+bf['H'],dx:dx+bf['W']]
            ih=inner['terrain_m'];iw=inner['water_surface_m']
            new=terrain[at];built=np.isfinite(ih);assert np.isnan(new[built]).all()
            new[built]=ih[built];water[at]=iw
            assert np.array_equal(joined.read(1),terrain,equal_nan=True) and np.array_equal(joined.read(2),water,equal_nan=True)
            assert joined.transform==ds.transform
        write(out/'PUBLISHED.json',dict(status='PASS',receipt=receipt,summary=info,reopened_all_geographic_cells=True))

if __name__=='__main__':
    import traceback
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    try:run(a.work,a.out)
    except Exception:
        a.out.mkdir(exist_ok=True,parents=True);(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
