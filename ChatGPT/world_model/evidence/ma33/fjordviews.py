"""Inspect an independently selected mid-water-area numerical square on each of the five plates."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
import rasterio

from render_relief import render
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    src=load_json(HERE.parent/'fa33/check_r6/out/CHECK.json')
    v=load_json(store/src['release'])
    assert file_identity(store/src['queue'])==v['files'][src['queue']]
    table=load_json(store/src['queue'])['completed']
    options={}
    for row in table:
        if row['remaining_unbuilt'] or row['exact_approved']>0:continue
        path=store/row['terrain']
        assert file_identity(path)==row['identity']
        with rasterio.open(path) as ds:
            stage=ds.read(2)
            wet=np.isfinite(stage)&(stage!=ds.nodata)
        share=wet.mean()
        if .02<share<.98:
            options.setdefault(row['plate'],[]).append((share,row))
    results=[]
    assert set(options)=={1,2,3,4,5}
    for p,entries in sorted(options.items()):
        middle=np.median([v for v,_ in entries])
        share,chosen=min(entries,key=lambda pair:(abs(pair[0]-middle),tuple(pair[1]['tile'])))
        plan={k:chosen[k] for k in ('release','terrain')}
        stats=render(out,plan,'plate-'+str(p)+'.png')
        results.append(dict(plate=p,tile=chosen['tile'],wet_fraction=float(share),latitude_longitude=chosen['lat_lon'],
                        marked_branch=chosen['branch'],**stats))
    (out/'VIEWS.json').write_text(json.dumps(dict(status='PASS',tiles=results),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
