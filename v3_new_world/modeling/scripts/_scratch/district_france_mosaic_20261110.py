"""Union retained department parts on their identical approved 25 m grids.
First-valid input wins; no height fitting, datum correction or new source count.
"""
from pathlib import Path
import json,hashlib,traceback
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_france_mosaic_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));groups={};results=[]
expected={'beauce':['D028','D045','D078','D091'],'landes_gascony':['D040'],'cerdanya':['D009','D066'],'ecrins':['D005','D038'],'upper_tarentaise':['D073'],'bauges':['D038','D073','D074'],'corsica_interior':['D02A','D02B'],'ile_d_oleron':['D017'],'reunion':['D974'],'mayotte':['D976'],'basse_terre':['D971'],'marie_galante':['D971'],'martinique':['D972']}
for p in sorted(B.glob('district_france*sample*/out/*.READBACK.json')):
    j=read(p)
    if j.get('id') in expected and j.get('valid_cells',0):groups.setdefault(j['id'],[]).append((p,j))
for ident,records in groups.items():
    result=dict(id=ident,bank=records[0][1]['bank'],provider='IGNFR RGE ALTI 5 m',qualified=False,inputs=[])
    try:
        seen=set();z=None;indices=None;native_indices=None;departments=set()
        for rp,j in records:
            if j['department'] in seen:continue
            seen.add(j['department']);p=ROOT/j['grid'];assert hashlib.sha256(p.read_bytes()).hexdigest()==j['grid_sha256']
            with rasterio.open(p) as ds:
                a=ds.read(1)
                if z is None:z=np.full(ds.shape,-9999,dtype='float32');indices=np.zeros(ds.shape,dtype='uint8');native_indices=np.zeros(ds.shape,dtype='uint16');profile=ds.profile.copy();tr=ds.transform;crs=ds.crs
                assert ds.shape==z.shape and ds.transform==tr and ds.crs==crs and ds.res==(25,25)
                good=np.isfinite(a)&(a!=ds.nodata);take=good&(indices==0);z[take]=a[take];indices[take]=len(result['inputs'])+1
            sp=p.with_name(p.stem+'_support.npz')
            with np.load(sp,allow_pickle=False) as s:assert s['native_tile_index'].shape==z.shape;native_indices[take]=s['native_tile_index'][take]
            result['inputs'].append(dict(readback=str(rp.relative_to(ROOT)),readback_sha256=hashlib.sha256(rp.read_bytes()).hexdigest(),grid=str(p.relative_to(ROOT)),grid_sha256=j['grid_sha256'],department=j['department'],contributed_cells=int(take.sum()),native_archive=j['native_archive'],native_archive_sha256=j['native_archive_sha256']))
            if j['complete_request_set']:departments.add(j['department'])
        valid=indices!=0;assert np.any(valid);dest=OUT/(ident+'.tif')
        with rasterio.open(dest,'w',**profile) as ds:ds.write(z,1)
        with rasterio.open(dest) as ds:assert np.array_equal(ds.read(1),z)
        np.savez_compressed(OUT/(ident+'_support.npz'),input_grid_index=indices,native_tile_index=native_indices)
        missing=sorted(set(expected[ident])-departments)
        result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(dest.relative_to(ROOT)),grid_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),valid_cells=int(valid.sum()),total_cells=z.size,spacing_m=25,epsg=crs.to_epsg(),complete_request_set=not missing,missing_departments=missing,height_min=float(z[valid].min()),height_max=float(z[valid].max()),limitations=['Department parts and repeated reads count as one approved source.','Complete department requests do not prove complete land coverage or scientific qualification.','Native survey lineage, datum, imagery, exclusions and variety remain open. Small-island rectangles can contain neighboring land.'])
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL_SOURCE_READ',failure=str(exc));(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    (OUT/(ident+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
