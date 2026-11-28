"""Check each new river-bank sample against historical dry terrain and all current plain footprints."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
BASE='restart/whole-LP/catalog-1401e5246d26/BUILD.json'


def main(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    base=load_json(store/BASE)
    with (store/base['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        counts={r['block']:int(r['distinct_50m_dry_samples']) for r in csv.DictReader(f)}
    with (store/base['products']).open(encoding='utf-8',newline='') as f:
        products={r['relative_file']:r for r in csv.DictReader(f)}
    dry=load_json(EV/'wb33/readback_r2/out/CHECK.json')
    assert dry['status']=='PASS'
    current=load_json(store/'releases/northeastern-river-dry-banks-v1.json')
    water=load_json(store/'releases/northeastern-lake-to-existing-estuary-50m-v1.json')
    def source(doc,suffix):
        key=next(name for name in doc['files'] if name.endswith(suffix))
        assert file_identity(store/key)==doc['files'][key]
        return store/key
    with np.load(source(water,'/terrain-controls.npz')) as src:
        sy,sx=src['native_subdivisions']
        lat=float(src['latitude_at_y0']);lon=float(src['longitude_at_x0'])
        dy=float(src['dlat_deg']);dx=float(src['dlon_deg'])
    with np.load(source(current,'/banks.npz')) as src:
        coords=src['coords'];heights=src['height']
        k,y,x=np.nonzero(np.isfinite(heights))
    assert len(k)==dry['land_points']
    gy=coords[k,0]*sy+y-sy//2;gx=coords[k,1]*sx+x-sx//2
    plat=lat-gy*dy;plon=lon+gx*dx
    native_y=coords[k,0];native_x=coords[k,1]
    actual=Counter(f'{a}/{b}' for a,b in zip(native_y//96,native_x//96,strict=True))
    assert dict(actual)==dry['by_block_dry']
    tested=Counter()
    collision=np.zeros(len(k),bool)
    for block in actual:
        if counts[block]==0:continue
        prefix='terrain/'+block.replace('/','-')+'/'
        paths=[name for name in products if name.startswith(prefix) and name.endswith('.tif')]
        assert paths
        for key in paths:
            name=store/key
            assert file_identity(name)['sha256']==products[key]['sha256']
            with rasterio.open(name) as ds:
                if 'land_height_m' in ds.descriptions:
                    band=ds.descriptions.index('land_height_m')+1
                elif ds.count==1:
                    band=1
                else:
                    raise ValueError('Unidentified historical land band '+key+str(ds.descriptions))
                assert ds.crs.is_geographic
                b=ds.bounds
                points=np.flatnonzero((b.left<=plon)&(plon<b.right)&(b.bottom<plat)&(plat<=b.top))
                tested[key]=len(points)
                if not len(points):continue
                x,y=(~ds.transform)*(plon[points],plat[points])
                old=ds.read(band,masked=True)
                mask=np.isfinite(old.data)&~np.ma.getmaskarray(old)
                collision[points]|=mask[y.astype(int),x.astype(int)]
    overlaps={}
    for name in ('la33','ln33'):
        plan=load_json(EV/name/'survey_r1/out/CONTACTS.json')
        touched=np.zeros(len(coords),bool)
        for s in plan['contacts']:
            a,b,c,d=s['owner']
            cy,cx=coords.T
            touched|=(a<=cy)&(cy<c)&(b<=cx)&(cx<d)
        overlaps[name]=dict(parcels=len(plan['contacts']),dry_fine_positions=int(touched[k].sum()))
    assert not collision.any() and not any(v['dry_fine_positions'] for v in overlaps.values())
    result=dict(status='PASS',registry=declared.record()['registry_sha256'],dry_positions=len(k),
                historical_overlap=int(collision.sum()),current_plain_overlap=overlaps,
                contributing_dry_by_block=dry['by_block_dry'],contributing_area_km2_by_block=dry['by_block_area_km2'],
                source_native_blocks=len(np.unique(k)),physical_products=dry['vrt'],checked_source_tiles=tested,
                prior_dry={block:counts[block] for block in actual})
    (out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
