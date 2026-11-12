"""Measured 18.628125 km2 gap: two tiles inside the existing Cordoba window."""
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
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--west-mid',action='store_true');a=ap.parse_args();O=a.out;O.mkdir()
gap=read(B/'a1_strip_masks_r2_20261112/out/REPORT.json')['hypothetical_shortfall_km2'];assert gap>0
bounds=[207337.5,4071862.5,217437.5,4081862.5] if a.west_mid else [311562.5,4172387.5,331562.5,4182487.5]
name='campina_guadalete' if a.west_mid else 'campina_cordoba';ident=name+('_westmid' if a.west_mid else '_northwest')
report=dict(images=[],features=[],sources=[],trigger_gap_km2=gap,layouts=0,newly_admitted_km2=0)
def save():(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(ident,url,cap=6_000_000,seconds=18):
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin';return p,dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url)
src=dict(id=ident,source=name,bounds_utm=bounds,crs='EPSG:25830');report['sources'].append(src)
args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
try:
    p,receipt=fetch(src['id']+'_dem','https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(args),3_000_000,20)
    west=next(r for r in read(B/'a1_extension_evidence_20261112/out/REPORT.json')['sources'] if r['id']=='campina_cordoba')
    if a.west_mid:
        old=next(r for r in read(B/'spain_confirmation_20261111/out/APPROVAL.json')['additions'] if r['source_id']==name)
        west=dict(path=old['grid_path'],sha256=old['grid_sha256'])
    with rasterio.open(p) as ds,rasterio.open(R/west['path']) as prior:
        assert sha(R/west['path'])==west['sha256'];z=ds.read(1);v=ds.read_masks(1)>0
        assert ds.shape==((400,404) if a.west_mid else (404,800)) and ds.res==(25,25) and list(ds.bounds)==bounds and ds.crs.to_epsg()==25830
        if a.west_mid:
            assert np.array_equal(z[:,-4:],prior.read(1)[400:800,:4]) and np.array_equal(v[:,-4:],(prior.read_masks(1)>0)[400:800,:4])
            new=v[:,:-4];witnesses=1600
        else:
            assert np.array_equal(z[-4:,:404],prior.read(1)[:4,:]) and np.array_equal(v[-4:,:404],(prior.read_masks(1)>0)[:4,:])
            new=v[:-4];witnesses=1616
        src.update(receipt,shape=list(ds.shape),transform=list(ds.transform),overlap_cells_exact=witnesses,new_outer_numeric_km2=int(new.sum())/1600)
except Exception as exc:src['failure']=repr(exc)
save()
if 'path' in src:
    for k in range(1 if a.west_mid else 2):
        bb=bounds if a.west_mid else [bounds[0]+k*10000,bounds[1],bounds[0]+(k+1)*10000,bounds[3]]
        width,height=(2020,2000) if a.west_mid else (2000,2020)
        tile=dict(id=ident+f'_{k}',source=name,index=k,bounds_utm=bb,width=width,height=height,sampling_m=5,layer='PNOA2016' if a.west_mid else 'PNOA2013');report['images'].append(tile)
        args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bb)),WIDTH=width,HEIGHT=height,LAYERS=tile['layer'],STYLES='',FORMAT='image/jpeg')
        try:
            p,receipt=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(args))
            with Image.open(p) as im:assert im.size==(width,height);im.verify()
            tile.update(receipt)
        except Exception as exc:tile['failure']=repr(exc)
        save()
    bbox=transform_bounds('EPSG:25830','EPSG:4326',*bounds,densify_pts=21)
    for collection in ['standingwater','wetland','roadlink']:
        row=dict(source=name,collection=collection,complete=False);report['features'].append(row)
        url='https://api-features.idee.es/collections/'+collection+'/items?'+urlencode(dict(f='json',bbox=','.join(map(str,bbox)),limit=2000))
        try:
            p,receipt=fetch(src['id']+'_'+collection,url,6_000_000,11);data=read(p);links=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next']
            row.update(receipt,count=len(data['features']),number_matched=data.get('numberMatched'),next_links=links,complete=not links and (data.get('numberMatched') is None or len(data['features'])==data['numberMatched']))
        except Exception as exc:row['failure']=repr(exc)
        save()
save()
