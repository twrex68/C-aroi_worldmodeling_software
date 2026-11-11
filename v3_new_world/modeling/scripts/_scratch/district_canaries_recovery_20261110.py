"""Retain valid numeric Canary Islands cells from existing WCS payloads.
The undeclared -32767 value is quarantined, never interpreted as elevation.
This preserves an explicit unresolved provider-nodata and integer-precision gate.
"""
from pathlib import Path
import json,hashlib,math
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer
import numpy as np
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_canaries_recovery_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};results=[]
for ident in ['tenerife','la_palma','gran_canaria']:
    row=rows[ident];r=read(B/f'district_spain_samples_20261110/out/{ident}.READBACK.json');lat,lon=row['centre_latlon'];half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20);h=round(half*1300/25)*25;n=round(2*h/25);cx,cy=Transformer.from_crs(4326,4083,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25;tr=from_origin(cx-h,cy+h,25,25)
    z=np.full((n,n),-9999,dtype='float32');bad=np.zeros((n,n),dtype='uint8');tiles=[];complete=True
    for tile in r['tiles']:
        p=B/'district_spain_samples_20261110/out'/tile['id']/'response.bin'
        if not p.exists():complete=False;continue
        stats=read(p.with_name('curl_stats.json'))
        if stats.get('http_code')!=200 or stats.get('ssl_verify_result')!=0:complete=False;continue
        with rasterio.open(p) as ds:
            assert ds.count==1 and ds.crs.to_epsg()==4083 and ds.res==(25,25) and ds.dtypes[0]=='int16'
            a=ds.read(1);invalid=(a==-32767);assert not np.any((~invalid)&((a<-1000)|(a>9000)))
            col=round((ds.transform.c-tr.c)/25);rr=round((tr.f-ds.transform.f)/25);assert col>=0 and rr>=0 and col+ds.width<=n and rr+ds.height<=n
            assert abs(tr.c+col*25-ds.transform.c)<.01 and abs(tr.f-rr*25-ds.transform.f)<.01
            v=a.astype('float32');v[invalid]=-9999;z[rr:rr+ds.height,col:col+ds.width]=v;bad[rr:rr+ds.height,col:col+ds.width]=invalid
            tiles.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),quarantined_cells=int(invalid.sum()),source_nodata=ds.nodata,transform=list(ds.transform),shape=list(ds.shape)))
    valid=z!=-9999;assert np.any(valid);p=OUT/(ident+'.tif')
    with rasterio.open(p,'w',driver='GTiff',width=n,height=n,count=1,dtype='float32',crs='EPSG:4083',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(z,1)
    with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),z)
    np.savez_compressed(OUT/(ident+'_support.npz'),undeclared_invalid_value=bad)
    result=dict(id=ident,bank=row['bank'],provider='IGN/CNIG MDT05 WCS',qualified=False,status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(ROOT)),grid_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),valid_cells=int(valid.sum()),total_cells=n*n,complete_request_set=complete,spacing_m=25,source_native_spacing_m=5,source_value_quantization_m=1,quarantined_cells=int(bad.sum()),tiles=tiles,limitations=['WCS returns Int16 whole-metre elevation; native-product vertical precision has not been preserved or independently verified.','The provider does not declare -32767 as nodata. It is explicitly quarantined as an invalid elevation, with its original bytes retained.','Zero cells, coastlines, original lineage, vegetation, datum, imagery and exclusions still require qualification.'])
    (OUT/(ident+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
