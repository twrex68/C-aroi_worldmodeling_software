"""Reconcile subcell island shoreline displacements across fixed reporting-block boundaries."""
import csv
import os
from collections import Counter
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
R=10512070.
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    baseline=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/baseline['land_coverage_table']).open(newline='',encoding='utf-8') as f:
        ref={r['block']:float(r['native_dry_area_km2']) for r in csv.DictReader(f)}
    actual=Counter();original=Counter();details=[]
    paths=[EV/'is35/catalogue_r1/out/ISLANDS.json',HERE/'islandviews_r2/out/ISLANDS.json',HERE/'ipviews_r1/out/ISLANDS.json']
    rows=[r for p in paths for r in load_json(p)['selected']]
    assert len(rows)==len({r['island'] for r in rows})==32
    for row in rows:
        manifest=load_json(store/'releases'/row['manifest'])
        assert file_identity(store/row['drainage'])==manifest['files'][row['drainage']]
        with np.load(store/row['drainage']) as f:
            native=f['native_dry'];box=f['box'];sy,sx=f['subdivision'];aff=f['transform']
        declared.require_inside('lp',list(map(int,box)),root=root)
        lat=aff[5]+np.arange(len(native)+1)*aff[4]*sy
        areas=R*R*np.deg2rad(aff[0]*sx)*(-np.diff(np.sin(np.deg2rad(lat))))*.000001
        samples=int(native.sum())*int(sx)*int(sy)
        assert samples==row['samples']
        yy,xx=np.where(native)
        group=((box[0]+yy)//96)*1000+((box[1]+xx)//96)
        coarse={}
        for k in np.unique(group):
            use=group==k;b=f'{k//1000}/{k%1000}';coarse[b]=float(areas[yy[use]].sum())
        for b,v in coarse.items():original[b]+=v
        for b,v in row['area_by_block'].items():actual[b]+=v
        net=row['km2']-sum(coarse.values())
        assert abs(net)<max(.02,sum(coarse.values())*.0002)
        details.append(dict(site=row['island'],same_dry_cell_count=samples,native_area_km2=sum(coarse.values()),fine_area_km2=row['km2'],
            signed_area_difference_km2=net,native_by_block=coarse,fine_by_block=row['area_by_block']))
    offsets={b:actual[b]-original[b] for b in set(original)|set(actual)}
    assert all(original[b]<=ref[b]+max(.001,ref[b]*1.e-6) for b in original)
    extras={b:dict(coarse_block_land_km2=ref[b],coarse_islands_km2=original[b],fine_islands_km2=actual[b],signed_change_km2=offsets[b])
            for b in actual if actual[b]>ref[b]*1.01}
    write(args.out/'AREAS.json',dict(status='PASS',registry=declared.record()['registry_sha256'],island_count=len(rows),sources={p.parent.parent.parent.name+'/'+p.parent.parent.name:file_identity(p) for p in paths},
        native_subdivided_dry_samples=sum(d['same_dry_cell_count'] for d in details),fine_dry_km2=sum(actual.values()),coarse_dry_km2=sum(original.values()),
        block_offsets_km2=offsets,subcell_shore_blocks_exceeding_coarse_land=extras,sites=details,
        accounting='A fine shoreline may redistribute land across a fixed block edge. Its island-wide dry subcell count matches the signed coarse count times subdivisions exactly. Geographic areas use each row’s actual latitude.'))
if __name__=='__main__':dispatch(main)
