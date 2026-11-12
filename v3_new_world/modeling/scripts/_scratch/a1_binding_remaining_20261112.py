"""Measured sampler-support shortfall: unread strips in approved 50 km windows.
Reuse native-phase WCS, exact overlap witnesses and dated 5 m image requests.
No provider round, centre move, source admission or rendered layout.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json,sys,traceback,time
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir();start=time.monotonic()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
proof=read(B/'a1_binding_verify_r2_20261112/out/REPORT.json');assert proof['passed'] and proof['minimum_shortfall_against_7774_km2']>0
old=read(B/'spain_confirmation_20261111/out/APPROVAL.json')['additions']
specs=[('campina_cordoba','north_remaining',[331562.5,4172387.5,361562.5,4182487.5],3,'x'),('campina_cordoba','east_remaining',[351462.5,4142487.5,361562.5,4172487.5],3,'y'),('campina_guadalete','west_upper',[207337.5,4081862.5,217437.5,4091862.5],1,'y'),('campina_guadalete','west_lower',[207337.5,4061862.5,217437.5,4071862.5],1,'y')]
report=dict(status='RAW_REMAINING_WINDOW_CHECKS_NOT_ADMISSION',trigger=proof['minimum_shortfall_against_7774_km2'],sources=[],images=[],features=[],layouts=0,newly_admitted_km2=0)
def save():(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(ident,url,cap,seconds):
    if time.monotonic()-start>325:raise RuntimeError('Bounded request reserve reached')
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin';return p,dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url)
for name,suffix,bounds,n,axis in specs:
    ident=name+'_'+suffix;prior=next(x for x in old if x['source_id']==name);assert sha(R/prior['grid_path'])==prior['grid_sha256']
    row=dict(id=ident,source=name,bounds_utm=bounds,crs='EPSG:25830');report['sources'].append(row)
    params=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
    try:
        p,receipt=fetch(ident+'_dem','https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(params),4000000,20)
        with rasterio.open(p) as ds,rasterio.open(R/prior['grid_path']) as previous:
            z=ds.read(1);valid=ds.read_masks(1)>0;assert list(ds.bounds)==bounds and ds.res==(25,25) and ds.crs.to_epsg()==25830
            l=max(ds.bounds.left,previous.bounds.left);r=min(ds.bounds.right,previous.bounds.right);b=max(ds.bounds.bottom,previous.bounds.bottom);t=min(ds.bounds.top,previous.bounds.top);assert r>l and t>b
            def cut(src):
                yy=round((src.transform.f-t)/25);xx=round((l-src.transform.c)/25);return src.read(1)[yy:yy+round((t-b)/25),xx:xx+round((r-l)/25)],(src.read_masks(1)>0)[yy:yy+round((t-b)/25),xx:xx+round((r-l)/25)]
            a,va=cut(ds);a0,v0=cut(previous);assert np.array_equal(a,a0) and np.array_equal(va,v0)
            row.update(receipt,shape=list(ds.shape),transform=list(ds.transform),overlap_cells_exact=a.size,raw_valid_km2=int(valid.sum())/1600)
    except Exception as exc:row['failure']=repr(exc)
    save()
    if 'path' not in row:continue
    for k in range(n):
        bb=[bounds[0]+k*10000,bounds[1],bounds[0]+(k+1)*10000,bounds[3]] if axis=='x' else [bounds[0],bounds[3]-(k+1)*10000,bounds[2],bounds[3]-k*10000]
        w,h=round((bb[2]-bb[0])/5),round((bb[3]-bb[1])/5);layer='PNOA2013' if 'cordoba' in name else 'PNOA2016'
        tile=dict(id=ident+f'_{k}',source=name,index=k,bounds_utm=bb,width=w,height=h,sampling_m=5,layer=layer);report['images'].append(tile)
        params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bb)),WIDTH=w,HEIGHT=h,LAYERS=layer,STYLES='',FORMAT='image/jpeg')
        try:
            p,receipt=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(params),6000000,18)
            with Image.open(p) as im:assert im.size==(w,h);im.verify()
            tile.update(receipt)
        except Exception as exc:tile['failure']=repr(exc)
        save()
    bbox=transform_bounds('EPSG:25830','EPSG:4326',*bounds,densify_pts=21)
    for collection in ['standingwater','wetland','roadlink']:
        item=dict(id=ident,source=name,collection=collection,complete=False);report['features'].append(item)
        url='https://api-features.idee.es/collections/'+collection+'/items?'+urlencode(dict(f='json',bbox=','.join(map(str,bbox)),limit=2000))
        try:
            p,receipt=fetch(ident+'_'+collection,url,6000000,11);data=read(p);links=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next']
            item.update(receipt,count=len(data['features']),number_matched=data.get('numberMatched'),next_links=links,complete=not links and (data.get('numberMatched') is None or len(data['features'])==data['numberMatched']))
        except Exception as exc:item['failure']=repr(exc)
        save()
save()
