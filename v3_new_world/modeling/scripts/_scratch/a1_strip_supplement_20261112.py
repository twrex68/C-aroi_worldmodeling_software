"""One image retry and one final bounded eastern strip within approved windows.
Reuse the same native overlap, fine imagery and feature catalogue recipes.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
report=dict(images=[],sources=[],features=[],layouts=0,newly_admitted_km2=0,trigger_report=str((B/'a1_strip_masks_20261112/out/REPORT.json').relative_to(R)))
gap=read(R/report['trigger_report'])['hypothetical_shortfall_km2'];assert gap>0;report['measured_gap_km2']=gap
def save():(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(ident,url,cap=6_000_000,seconds=18):
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin';return p,dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url)
old=next(r for r in read(B/'a1_extension_evidence_20261112/out/REPORT.json')['images'] if r['id']=='campina_cordoba_extension_0')
tile={k:v for k,v in old.items() if k not in ['failure','path','sha256','bytes']};tile['retry_of']=old;report['images'].append(tile)
try:
    args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,tile['bounds_utm'])),WIDTH=2020,HEIGHT=2000,LAYERS='PNOA2013',STYLES='',FORMAT='image/jpeg')
    p,receipt=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(args));
    with Image.open(p) as im:assert im.size==(2020,2000);im.verify()
    tile.update(receipt)
except Exception as exc:tile['failure']=repr(exc)
save()
current=read(B/'spain_confirmation_20261111/out/APPROVAL.json');old=next(r for r in current['additions'] if r['source_id']=='campina_guadalete')
with rasterio.open(R/old['grid_path']) as ds:l,b,r,t=ds.bounds
bounds=[r-100,b,r+10000,t];src=dict(id='campina_guadalete_east',source='campina_guadalete',bounds_utm=bounds,crs='EPSG:25830',old_grid=old['grid_path'],old_grid_sha256=old['grid_sha256']);report['sources'].append(src)
args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
try:
    p,receipt=fetch(src['id']+'_dem','https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(args),4_000_000,20)
    with rasterio.open(p) as ds,rasterio.open(R/old['grid_path']) as prior:
        assert sha(R/old['grid_path'])==old['grid_sha256'];z=ds.read(1);v=ds.read_masks(1)>0
        assert ds.shape==(1200,404) and ds.res==(25,25) and list(ds.bounds)==bounds and ds.crs.to_epsg()==25830
        assert np.array_equal(z[:,:4],prior.read(1)[:,-4:]) and np.array_equal(v[:,:4],(prior.read_masks(1)>0)[:,-4:])
        src.update(receipt,shape=list(ds.shape),transform=list(ds.transform),old_cells_exact=4800,new_outer_numeric_km2=int(v[:,4:].sum())/1600)
except Exception as exc:src['failure']=repr(exc)
save()
if 'path' in src:
    for k in range(3):
        bb=[bounds[0],t-(k+1)*10000,bounds[2],t-k*10000]
        tile=dict(id=f'campina_guadalete_east_{k}',source='campina_guadalete',index=k,bounds_utm=bb,width=2020,height=2000,sampling_m=5,layer='PNOA2016');report['images'].append(tile)
        args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bb)),WIDTH=2020,HEIGHT=2000,LAYERS='PNOA2016',STYLES='',FORMAT='image/jpeg')
        try:
            p,receipt=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(args))
            with Image.open(p) as im:assert im.size==(2020,2000);im.verify()
            tile.update(receipt)
        except Exception as exc:tile['failure']=repr(exc)
        save()
    bbox=transform_bounds('EPSG:25830','EPSG:4326',*bounds,densify_pts=21)
    for collection in ['standingwater','wetland','roadlink']:
        row=dict(source='campina_guadalete',collection=collection,complete=False);report['features'].append(row)
        url='https://api-features.idee.es/collections/'+collection+'/items?'+urlencode(dict(f='json',bbox=','.join(map(str,bbox)),limit=2000))
        try:
            p,receipt=fetch(src['id']+'_'+collection,url,6_000_000,11);data=read(p)
            links=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next'];row.update(receipt,count=len(data['features']),number_matched=data.get('numberMatched'),next_links=links)
            row['complete']=not links and (data.get('numberMatched') is None or len(data['features'])==data['numberMatched'])
        except Exception as exc:row['failure']=repr(exc)
        save()
save();print('Supplement collection closed',flush=True)
