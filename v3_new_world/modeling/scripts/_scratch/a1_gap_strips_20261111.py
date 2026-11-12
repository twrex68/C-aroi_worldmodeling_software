"""Smaller same-centre source requests after two partial large transfers.
Reuse the preflight/native-phase and dated JPEG recipes; preserve failures.
The 100 m overlap is a readback witness, never additional admitted area.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json
import numpy as np
import rasterio
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
report=dict(status='RAW_STRIP_PREFLIGHT_NOT_QUALIFICATION',sources=[],layouts=0,newly_admitted_km2=0,terrain_attempts=0)
def save(): (O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
for old in [r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]:
    name=old['id'].removesuffix('_30km');l,b,r,t=old['requested_bounds'];bounds=[l-10000,b-10000,r+10000,b+100]
    row=dict(id=name,bounds_utm=bounds,crs='EPSG:25830',old_grid=old['path'],old_grid_sha256=old['sha256']);report['sources'].append(row)
    args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
    row['dem_url']='https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(args)
    try:
        with verified_windows_response(row['dem_url'],3_000_000,O/(name+'_south'),request_seconds=16):pass
        p=O/(name+'_south')/'response.bin';assert sha(R/old['path'])==old['sha256']
        with rasterio.open(p) as ds,rasterio.open(R/old['path']) as prior:
            z=ds.read(1);valid=ds.read_masks(1)>0
            assert ds.shape==(404,2000) and ds.res==(25,25) and list(ds.bounds)==bounds and ds.crs.to_epsg()==25830
            assert np.array_equal(z[:4,400:1600],prior.read(1)[-4:,:])
            new=valid.copy();new[:4,400:1600]=False
            row.update(dem_path=str(p.relative_to(R)),dem_sha256=sha(p),shape=list(ds.shape),transform=list(ds.transform),old_cells_exact=4800,
                raw_valid_km2=int(valid.sum())/1600,new_outer_numeric_km2=int(new.sum())/1600,new_outer_nonpositive_km2=int((new&(z<=0)).sum())/1600)
    except Exception as exc:row['failure']=repr(exc)
    save()
    if 'dem_path' not in row:continue
    layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
    args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bounds)),WIDTH=2500,HEIGHT=505,LAYERS=layer,STYLES='',FORMAT='image/jpeg')
    row['image_url']='https://www.ign.es/wms/pnoa-historico?'+urlencode(args)
    try:
        with verified_windows_response(row['image_url'],2_000_000,O/(name+'_south_image'),request_seconds=8):pass
        p=O/(name+'_south_image')/'response.bin'
        with Image.open(p) as im:assert im.size==(2500,505) and im.format=='JPEG';im.verify()
        row.update(image_path=str(p.relative_to(R)),image_sha256=sha(p),image_layer=layer,requested_image_sampling_m=20)
    except Exception as exc:row['image_failure']=repr(exc)
    save()
print(json.dumps(report,indent=2))
