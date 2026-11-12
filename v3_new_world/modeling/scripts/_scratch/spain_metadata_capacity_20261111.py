"""Bounded same-centre Spain capacity and official metadata checks.

REUSE CHECK: spain_registration supplies the verified native grid phase;
the approved roster permits bounded retries as anchor providers cooperate.
30 km squares keep the named centres and are raw acquisition, not masks.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import Affine
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]; B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True)
out = ap.parse_args().out; out.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
rows = []
def fetch(name, url, cap=8_000_000):
    row = dict(id=name, url=url); rows.append(row)
    try:
        with verified_windows_response(url, cap, out/name, request_seconds=25):
            pass
        p = out/name/'response.bin'
        row.update(path=str(p.relative_to(R)), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        return p, row
    except Exception as exc:
        row['failure'] = repr(exc); return None, row
p, row = fetch('api_collections', 'https://api-coverages.idee.es/collections?f=json')
if p:
    j = read(p); selected = [c for c in j['collections'] if c['id'].endswith(('_25830_25', '_25830_5'))]
    row['selected'] = selected
    metadata_urls = {l['href'] for c in selected for l in c['links'] if l.get('type')=='text/xml' and l.get('rel')=='about'}
    for i, url in enumerate(sorted(metadata_urls)):
        mp, mr = fetch(f'product_metadata_{i}', url)
        if mp:
            tree = ET.fromstring(mp.read_bytes())
            mr['lineage_and_constraints'] = [' '.join(e.itertext()).strip() for e in tree.iter()
                if e.tag.rsplit('}',1)[-1] in ('statement', 'otherConstraints', 'abstract', 'title')]
base = 'https://servicios.idee.es/wcs-inspire/mdt?'
p, _ = fetch('describe_v1', base+urlencode(dict(service='WCS',version='1.0.0',request='DescribeCoverage',coverage='Elevacion25830_25')))
registration = read(B/'spain_registration_20261111/out/REPORT.json')
screen = read(B/'qualification_screen_20261110/out/READBACK.json')
approval = read(B/'qualification_confirmation_20261110/APPROVAL.json')
with np.load(approval['mask_path']) as f:
    accepted = {k:f[k+'_proposed'] for k in ('campina_cordoba','campina_guadalete')}
for name in accepted:
    prior = next(r for r in registration['results'] if r['id']==name+'_25')
    left, bottom, right, top = prior['requested_bounds']
    cx, cy = (left+right)/2, (bottom+top)/2
    bounds = [cx-15000,cy-15000,cx+15000,cy+15000]
    args = [('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),
            ('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
    p, row = fetch(name+'_30km',base+urlencode(args)); row['requested_bounds']=bounds
    if p:
        with rasterio.open(p) as ds:
            z=ds.read(1); valid=(ds.read_masks(1)>0)&np.isfinite(z)
            assert ds.shape==(1200,1200) and ds.res==(25,25) and ds.crs.to_epsg()==25830
            assert valid.all() and -1000<z.min()<z.max()<9000
            ref=next(r for r in screen['references'] if r['id']==name)
            old=np.zeros(ds.shape,np.uint8)
            reproject(accepted[name].astype('uint8'),old,src_transform=Affine(*ref['transform'][:6]),src_crs=ref['crs_wkt'],
                      dst_transform=ds.transform,dst_crs=ds.crs,resampling=Resampling.nearest)
            row.update(numeric_readback=True,shape=list(ds.shape),transform=list(ds.transform),dtype=ds.dtypes[0],
                raw_numeric_area_km2=int(valid.sum())/1600, prior_anchor_overlap_rasterized_km2=int(old.sum())/1600,
                maximum_raw_additional_km2=int((valid&~old.astype(bool)).sum())/1600,
                minimum=float(z.min()),maximum=float(z.max()),zero_cells=int((z==0).sum()),
                centre_latlon=ref['centre_latlon'],native_spacing_m=25,
                scope='Same approved centre, bounded 30 km acquisition; not a source mask or terrain footprint change.')
report=dict(results=rows,newly_admitted_area_km2=0,layouts=0,terrain_attempts=0,
    limitations='All new capacity is held for imagery, exclusion masks, product lineage, no-copy variety checks and author confirmation. Rasterized overlap is a capacity estimate, not a replacement for the accepted masks.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{k:r[k] for k in ('id','maximum_raw_additional_km2') if k in r} for r in rows]))
