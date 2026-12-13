"""Independently read every ordinary-only GIS sample, receiver and native hill-relief frame."""

import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio

from world_model.evidence.ph37.verify import check_all, land_metrics, preview, read_tiles, trace_inherited
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    collection=load_json(HERE/'export_r4/out/PUBLISHED.json');assert collection['ordinary_only_partial']
    publication=store/collection['release']['manifest'];assert file_identity(publication)['sha256']==collection['release']['sha256']
    manifest=load_json(publication)
    for name,digest in manifest['files'].items():assert file_identity(store/name)==digest
    restart=store/collection['restart'];assert file_identity(restart)==collection['restart_identity']
    with np.load(restart) as f:
        p=f['coords'];z=f['height'];dxdy=f['chart']; receivers=f['codes'];signed=f['signed']; box=f['bbox']
        h,w=map(int,f['subdivision']); tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc'])
        assert not np.any(f['stamp'])
    declared.require_inside('lp',box.tolist(),root=root)
    base=load_json(HERE/'bind_r1/out/SURVEY.json'); geography=store/base['restart'];assert file_identity(geography)==base['geography']
    with np.load(geography) as f:
        local=tuple((p-box[:2]).T); assert not np.any(f['rough'][local]) and not np.any(f['stamp'][local])
        np.testing.assert_array_equal(f['signed'][local],signed)
    count,tiles=read_tiles(store,manifest,p,z,tid,dxdy,(h,w))
    assert count==collection['dry_samples'] and tiles==collection['tile_count']
    inherited=trace_inherited(store,collection['downstream'])
    assert z[tid,tr,tc]==collection['downstream']['terminal_ground_m']
    lo=p.min(axis=0)-1;hi=p.max(axis=0)+2;index=np.full(hi-lo,-1,np.int32)
    index[tuple((p-lo).T)]=np.arange(len(p),dtype=np.int32)
    lat,_,dy,dx=dxdy;radius=10512070.
    ns=radius*np.radians(dy);ew=radius*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    chains,drop=check_all(p,index,lo,z,receivers,ns,ew,tid,tr,tc)
    assert chains==count and drop>0.
    prior=load_json(HERE/'partial_r1/out/TERRAIN.json');assert file_identity(store/prior['restart'])==prior['identity']
    with np.load(store/prior['restart']) as f:
        np.testing.assert_array_equal(f['coords'],p); baseline=f['height']
    west=p[signed==58];east=p[signed==59];changes=np.nan_to_num(baseline-z,nan=0.)
    best=np.unravel_index(np.argmax(changes),z.shape);for_review=p[best[0]]
    windows=[];folder=Path(collection['terrain']).parent.as_posix()
    with tempfile.TemporaryDirectory(dir=args.work) as temp:
        t=Path(temp);files={}
        with rasterio.open(store/collection['terrain']) as atlas:
            for name,q in [('western-hills',west[len(west)//2]),('eastern-hills',east[len(east)//2]),('rounded-east-spill',for_review)]:
                png=t/(name+'.png');target=f'{folder}/qa/{name}.png';measure=preview(q,dxdy,(h,w),atlas,png)
                windows.append(measure|dict(preview=target));files[target]=(png,file_identity(png))
        qa=publish(store,'lp-d111-ordinary-hills-qa-'+collection['release']['sha256'][:12],files,
                   dict(charts=collection['release'],sampled_terrain=collection['terrain']),policy,t)
        assert all(file_identity(store/ref)==digest for ref,(_,digest) in files.items())
    metrics={f'19/{q}':land_metrics(z,signed==q,ns,ew) for q in (58,59)}
    write(args.out/'CHECK.json',dict(status='PASS',independent_physical_readback=True,ordinary_only_partial=True,
        terrain=collection['terrain'],verified_dry_samples=count,verified_tile_count=tiles,strict_local_receivers=chains,
        minimum_drop_m=drop,exact_inherited_receiver=collection['downstream']['terminal_ground_m'],final_water=inherited,
        physical_blocks=collection['physical_blocks'],signed_blocks=collection['signed_blocks'],dry_area_km2=collection['dry_area_km2'],
        native_relief=metrics,qa_release=qa,previews=windows))


if __name__=='__main__':dispatch(main)
