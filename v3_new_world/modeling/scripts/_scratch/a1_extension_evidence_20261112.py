"""Measure retained-strip ceiling, then bounded extensions of the same windows.

Reuse registered WCS overlap witnesses and dated fine-image acquisition. The
whole-tile holds below are conservative unresolved mosaics, not an orchard ban.
They preserve the previous review standard without pretending imagery alone
establishes every cultivated field's terrain fidelity.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
import numpy as np
import rasterio
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
O=ap.parse_args().out;O.mkdir();start=time.monotonic()
report=dict(status='RAW_EXTENSION_NOT_ADMISSION',sources=[],images=[],layouts=0,newly_admitted_km2=0)
def save(): (O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(ident,url,seconds,cap):
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin'
    return p,dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url)
oldstrips=read(B/'a1_gap_strips_20261111/out/REPORT.json')['sources']
ceiling=[]
for src in oldstrips:
    assert sha(R/src['dem_path'])==src['dem_sha256']
    with rasterio.open(R/src['dem_path']) as ds: valid=ds.read_masks(1)>0
    allowed=np.zeros(valid.shape,bool)
    if src['id']=='campina_guadalete':allowed[:,800:1600]=True
    allowed[:4,400:1600]=False
    area=int((allowed&valid).sum())/1600
    p=O/(src['id']+'_south_ceiling.npz');np.savez_compressed(p,upper_bound=allowed&valid)
    ceiling.append(dict(id=src['id'],upper_bound_km2=area,path=str(p.relative_to(R)),sha256=sha(p),
        holds=('All five tiles held as unresolved orchard/settlement/works mosaics, not rejected forever.' if 'cordoba' in src['id'] else
        'Western two tiles held as urban/estuary/altered floodplain; eastern tile held as reservoir/woodland/works mosaic. Middle two still need exclusions.')))
report['retained_strip_ceiling']=ceiling
report['retained_ceiling_km2']=sum(r['upper_bound_km2'] for r in ceiling)
assert report['retained_ceiling_km2']<214.765
report['measured_gap_before_remaining_cuts_km2']=214.765-report['retained_ceiling_km2'];save()
for old in [r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]:
    name=old['id'].removesuffix('_30km');l,b,r,t=old['requested_bounds']
    west='cordoba' in name
    bounds=[l-10000,b,l+100,t] if west else [l-10000,t-100,r+10000,t+10000]
    shape=(1200,404) if west else (404,2000)
    row=dict(id=name,extension='west' if west else 'north',bounds_utm=bounds,crs='EPSG:25830',old_grid=old['path'],old_grid_sha256=old['sha256'])
    report['sources'].append(row)
    args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
    try:
        p,receipt=fetch(name+'_dem','https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(args),20,4_000_000)
        with rasterio.open(p) as ds,rasterio.open(R/old['path']) as prior:
            assert sha(R/old['path'])==old['sha256']
            z=ds.read(1);v=ds.read_masks(1)>0;z0=prior.read(1);v0=prior.read_masks(1)>0
            assert ds.shape==shape and list(ds.bounds)==bounds and ds.res==(25,25) and ds.crs.to_epsg()==25830
            witness=(z[:,-4:],z0[:,:4],v[:,-4:],v0[:,:4]) if west else (z[-4:,400:1600],z0[:4,:],v[-4:,400:1600],v0[:4,:])
            assert np.array_equal(witness[0],witness[1]) and np.array_equal(witness[2],witness[3])
            new=v.copy()
            if west:new[:,-4:]=False
            else:new[-4:,400:1600]=False
            row.update(receipt,shape=list(shape),transform=list(ds.transform),old_cells_exact=4800,new_outer_numeric_km2=int(new.sum())/1600)
    except Exception as exc:row['failure']=repr(exc)
    save()
    if 'path' not in row:continue
    tiles=range(3) if west else range(5)
    for k in tiles:
        if time.monotonic()-start>225:break
        bb=[bounds[0],bounds[3]-(k+1)*10000,bounds[2],bounds[3]-k*10000] if west else [bounds[0]+k*10000,bounds[1],bounds[0]+(k+1)*10000,bounds[3]]
        w,h=(2020,2000) if west else (2000,2020)
        tile=dict(id=name+f'_extension_{k}',source=name,index=k,bounds_utm=bb,width=w,height=h,sampling_m=5,layer='PNOA2013' if west else 'PNOA2016')
        report['images'].append(tile)
        args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bb)),WIDTH=w,HEIGHT=h,LAYERS=tile['layer'],STYLES='',FORMAT='image/jpeg')
        try:
            p,receipt=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(args),18,6_000_000)
            with Image.open(p) as im:assert im.size==(w,h) and im.format=='JPEG';im.verify()
            tile.update(receipt)
        except Exception as exc:tile['failure']=repr(exc)
        save();print(tile['id'],tile.get('bytes'),tile.get('failure'),flush=True)
save()
