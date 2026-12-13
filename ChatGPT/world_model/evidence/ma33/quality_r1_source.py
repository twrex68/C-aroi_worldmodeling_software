"""Independently measure low-relief seams and grid-facing cuts on exactly matched source crops."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage as nd

from world_model.evidence.fv32.check import directional_texture
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def plain_metric(z,columns):
    # High-pass against the local undulation, then calculate squared gradients in every interior row.
    local=z-nd.gaussian_filter(z,6)
    gy,gx=np.gradient(local)
    amplitude=np.sqrt(np.mean((gx*gx+gy*gy)[12:-12],axis=0))
    values=[]
    for c in columns:
        if c<34 or c>=len(amplitude)-34:
            continue
        close=amplitude[c-3:c+4].mean()
        left=amplitude[c-32:c-16].mean()
        right=amplitude[c+17:c+33].mean()
        far=(left+right)*.5
        values.append(dict(column=int(c),fine_slope_at_boundary=float(close),fine_slope_interior=float(far),
                           boundary_to_surroundings=float(close/far) if far else None))
    return values


def hill_metrics(z):
    data={}
    for scale,(parallel,oblique,band) in directional_texture(z).items():
        use=np.s_[22:-22,22:-22]
        pg=float(np.percentile(parallel[use],90))
        po=float(np.percentile(oblique[use],90))
        data[scale]=dict(grid_p90=pg,oblique_p90=po,grid_over_oblique=pg/po,
                         band_rms_m=float(np.mean(band[use]**2)**.5))
    return data


def main(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    spec=load_json(HERE/'QUALITY_SOURCES.json')
    base=load_json(store/'releases/plain-interior-la33-011.json')
    sites=load_json(store/base['summary']['catalog'])
    results={}
    for label,manifest in spec['plain_batches'].items():
        receipt=load_json(store/manifest)
        assert file_identity(store/receipt['summary']['catalog'])==receipt['files'][receipt['summary']['catalog']]
        candidates={tuple(s['native_bbox']):s for s in load_json(store/receipt['summary']['catalog'])}
        result=[]
        for original in sites:
            site=candidates.get(tuple(original['native_bbox']))
            if site is None:continue
            folder=store/original['construction']
            assert file_identity(folder)==base['files'][original['construction']]
            cuts=[p['last']-1 for p in load_json(folder)['panels'][:-1]]
            tif=store/site['terrain']
            assert file_identity(tif)==receipt['files'][site['terrain']]
            with rasterio.open(tif) as ds:
                z=ds.read(1)
                assert np.isfinite(z).all()
            result.append(dict(block=site['block'],native_bbox=site['native_bbox'],source=site['terrain'],
                               at_original_boundaries=plain_metric(z,cuts),ordinary_cross_sections=plain_metric(z,[c+71 for c in cuts])))
        assert result
        results[label]=result
    hills={}
    for label,manifest in spec['hill_versions'].items():
        doc=load_json(store/manifest)
        name=doc['summary']['terrain']
        assert file_identity(store/name)==doc['files'][name]
        with rasterio.open(store/name) as ds:
            # Center of the signed hill interior is fixed to the previously visualized V2 location.
            packet=next(p for p in doc['files'] if p.endswith('terrain-and-drainage.npz'))
            assert file_identity(store/packet)==doc['files'][packet]
            with np.load(store/packet) as f:
                sy,sx=f['subdivision']
                origin=f['coords'].min(axis=0)
            views=[]
            for cy,cx in spec['hill_centres']:
                y,x=np.floor((np.array([cy,cx])-origin+.5)*[sy,sx]-[224,256]).astype(int)
                z=ds.read(1,window=Window(x,y,512,448))
                assert z.shape==(448,512) and np.isfinite(z).all(),(cy,cx)
                views.append(dict(native_yx=[cy,cx],height_range_m=[float(z.min()),float(z.max())],bands=hill_metrics(z)))
            hills[label]=views
    record=dict(status='MEASURED',registry=declared.record()['registry_sha256'],sources=spec,plains=results,hills=hills,
                use='Compare the same crop and seam coordinates across versions. These measurements accompany inspection of the native relief.')
    (out/'QUALITY.json').write_text(json.dumps(record,allow_nan=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
