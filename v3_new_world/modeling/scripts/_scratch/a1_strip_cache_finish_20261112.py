"""Extend the saved screening caches without spending another render layout."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from PIL import Image
from scipy.ndimage import label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--final',action='store_true');a=ap.parse_args();O=a.out;O.mkdir()
rows=read(B/'a1_strip_screen_20261112/out/REPORT.json')['results'];supp=read(B/'a1_strip_supplement_20261112/out/REPORT.json')
cord=next(r for r in rows if r['id']=='campina_cordoba_extension');retry=next(r for r in supp['images'] if r['id']=='campina_cordoba_extension_0')
if 'path' in retry:cord['images']=[retry]+cord['images']
src=supp['sources'][0];assert 'path' in src
rows.append(dict(id=src['id'],source=src['source'],kind='east',grid_path=src['path'],grid_sha256=src['sha256'],shape=src['shape'],transform=src['transform'],crs=src['crs'],images=[r for r in supp['images'] if r['id'].startswith('campina_guadalete_east') and 'path' in r]))
newrows=[cord,rows[-1]]
if a.final:
    for kind in ['northwest','westmid']:
        supplement=read(B/('a1_'+kind+'_evidence_20261112/out/REPORT.json'));src=supplement['sources'][0];assert 'path' in src
        row=dict(id=src['id'],source=src['source'],kind=kind,grid_path=src['path'],grid_sha256=src['sha256'],shape=src['shape'],transform=src['transform'],crs=src['crs'],images=[v for v in supplement['images'] if 'path' in v])
        rows.append(row);newrows.append(row)
for row in newrows:
    with rasterio.open(R/row['grid_path']) as ds:t=ds.transform;h,w=ds.shape
    photo=np.zeros((h,w,3),np.uint8);coverage=np.zeros((h,w),bool);dark=coverage.copy();bright=coverage.copy()
    for image in row['images']:
        assert sha(R/image['path'])==image['sha256']
        with Image.open(R/image['path']) as im:rgb=np.asarray(im.convert('RGB'))
        ih,iw=rgb.shape[:2];ch,cw=ih//5,iw//5;rr=round((t.f-image['bounds_utm'][3])/25);cc=round((image['bounds_utm'][0]-t.c)/25);dest=(slice(rr,rr+ch),slice(cc,cc+cw))
        maximum=rgb.max(axis=2);labs,n=label(maximum<55);sizes=np.bincount(labs.ravel());coherent=sizes>=40;coherent[0]=False
        photo[dest]=rgb.reshape(ch,5,cw,5,3).mean(axis=(1,3)).astype('uint8');coverage[dest]=(maximum>=5).reshape(ch,5,cw,5).all(axis=(1,3))
        dark[dest]=coherent[labs].reshape(ch,5,cw,5).any(axis=(1,3));bright[dest]=(maximum>=200).reshape(ch,5,cw,5).any(axis=(1,3))
    p=O/(row['id']+'.npz');np.savez_compressed(p,photo=photo,coverage=coverage,dark=dark,bright=bright)
    row.update(cache=str(p.relative_to(R)),cache_sha256=sha(p),covered_km2=int(coverage.sum())/1600)
(O/'REPORT.json').write_text(json.dumps(dict(results=rows,layouts=0,newly_admitted_km2=0),indent=2)+'\n',encoding='utf-8')
