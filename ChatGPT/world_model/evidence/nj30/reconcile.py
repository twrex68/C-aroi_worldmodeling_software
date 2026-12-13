"""Measure the real shared faces of all installed north- and south-facing coast extensions and neighboring coastal products."""
import argparse
from collections import Counter
from functools import lru_cache
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
POLICY=HERE.parent/'rg28/EXTERNAL_RETENTION.json'
DEG_M=np.pi/180.*10512070.
PREC=2e-10


def bounds(f):
    return dict(N=f['lat_n'],S=f['lat_n']-f['H']*f['dlat_deg'],
                W=f['lon_w'],E=f['lon_w']+f['W']*f['dlon_deg'])


@lru_cache(maxsize=300)
def face(path,which):
    with rasterio.open(path) as ds:
        h,w=ds.height,ds.width
        row,col,nr,nc={'N':(0,0,1,w),'S':(h-1,0,1,w),'W':(0,0,h,1),'E':(0,w-1,h,1)}[which]
        win=Window(col,row,nc,nr)
        land=ds.read(1,window=win).ravel()
        water=ds.read(2,window=win).ravel()
        assert ds.units==('m','m')
        height=np.where(np.isfinite(land),land,water)
        rr=row+np.arange(nr if nr>1 else nc)*(nr!=1)
        cc=col+np.arange(nr if nr>1 else nc)*(nc!=1)
        lon=ds.transform.c+(cc+.5)*ds.transform.a
        lat=ds.transform.f+(rr+.5)*ds.transform.e
        along=lon if which in 'NS' else -lat
        assert np.all(np.diff(along)>0)
        return along,lat,lon,height


def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    rows={}
    news={}
    for source in sorted((store/'releases').glob('*.json')):
        if not source.name.startswith(('coastal-plain-', 'coastal-catchments-', 'inland-plain-42-19-')):
            continue
        manifest=load_json(source)
        if 'catalog' not in manifest['summary']:
            continue
        cat=manifest['summary']['catalog']
        assert file_identity(store/cat)==manifest['files'][cat]
        for x in load_json(store/cat):
            name=x['tile']
            if name in rows:
                assert rows[name]['terrain']==x['terrain']
            rows[name]=x
            if source.name.startswith('coastal-plain-inland-ns-'):
                news[name]=x
    assert news
    box={key:bounds(v['frame']) for key,v in rows.items()}
    seen=set()
    results=[]
    for name,row in news.items():
        a=box[name]
        for other,p in rows.items():
            if name==other or tuple(sorted((name,other))) in seen:
                continue
            b=box[other]
            for A,B in [('N','S'),('S','N'),('W','E'),('E','W')]:
                if abs(a[A]-b[B])>PREC:
                    continue
                if A in 'NS':
                    low=max(a['W'],b['W']); high=min(a['E'],b['E'])
                else:
                    low=max(-a['N'],-b['N']); high=min(-a['S'],-b['S'])
                if high-low<PREC:
                    continue
                seen.add(tuple(sorted((name,other))))
                aa,ay,ax,az=face(store/row['terrain'],A)
                ba,by,bx,bz=face(store/p['terrain'],B)
                ia=np.flatnonzero((aa>=low-PREC)&(aa<=high+PREC))
                ib=np.flatnonzero((ba>=low-PREC)&(ba<=high+PREC))
                if not ia.size or not ib.size:
                    continue
                # Pair every centre on the finer face with its nearest opposing centre.
                if ia.size<ib.size:
                    ia,ib=ib,ia
                    aa,ay,ax,az,ba,by,bx,bz=ba,by,bx,bz,aa,ay,ax,az
                j=np.searchsorted(ba[ib],aa[ia])
                below=ib[np.maximum(0,j-1)]; above=ib[np.minimum(len(ib)-1,j)]
                right=np.where(np.abs(ba[below]-aa[ia])<=np.abs(ba[above]-aa[ia]),below,above)
                finite=np.isfinite(az[ia])&np.isfinite(bz[right])
                ia,right=ia[finite],right[finite]
                if not ia.size:
                    continue
                dy=(ay[ia]-by[right])*DEG_M
                dx=(ax[ia]-bx[right])*DEG_M*np.cos(np.deg2rad((ay[ia]+by[right])*.5))
                span=np.hypot(dx,dy); delta=np.abs(az[ia]-bz[right])
                assert np.all(span>0)
                results.append(dict(terrain=name,other=other,face=A,primary=other==row['source_tile'],
                    comparisons=len(delta),maximum_difference_m=float(delta.max()),
                    maximum_slope_deg=float(np.rad2deg(np.arctan(delta/span)).max())))
                break
    primary=[r for r in results if r['primary']]
    secondary=[r for r in results if not r['primary']]
    assert len(primary)==len(news)
    def summarize(group):
        return dict(contacts=len(group),paired_samples=sum(r['comparisons'] for r in group),
                    maximum_difference_m=max((r['maximum_difference_m'] for r in group),default=None),
                    maximum_slope_deg=max((r['maximum_slope_deg'] for r in group),default=None))
    (out/'CONTACTS.json').write_text(json.dumps(dict(status='PASS',tile_count=len(news),
        neighbor_catalog_tiles=len(rows),primary=summarize(primary),secondary=summarize(secondary),
        pairs=results),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

