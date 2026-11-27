"""Recover source-native ownership without assigning any district by proximity."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage

from world_model.lp_coastal_dispatch import TYPE
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE.parent
MODEL=EVIDENCE.parent
TABLE=EVIDENCE/'xp27/current_r1/out/BLOCK_BINDINGS.json'
WORK=EVIDENCE/'wh27/measure_r1/out/WORK_WINDOWS.json'
sys.path.insert(0,str(EVIDENCE/'bd27'))
from block_sources import Sources, RF, load_geography, islands

V7=RF+'districts_20260920_v7/lp_coverage'
PART=RF+'partition_20260924_v17d_lp/lp_partition.npz'
S8=np.ones((3,3),bool)


def histogram(array):
    values,counts=np.unique(array[array>0],return_counts=True)
    return {int(key):int(n) for key,n in zip(values,counts)}


def run(args):
    root=Path(os.environ['CEAROI_ROOT'])
    bbox=[0,0,7572,8192]
    declared.require_inside('lp',bbox,root=root)
    registry=Registry(str(root),str(MODEL/'obligations/REGISTRY.json'))
    lookup=registry.check({'bbox':bbox})
    ids={row['obligation_id'] for row in lookup['hits']}
    assert 'OBL-D115-LEVEL-PLAIN-BLOCK-ACCEPTANCE' in ids
    tbl=load_json(TABLE)
    assert file_identity(TABLE)['sha256']=='60d956657f2ff7cb011a330386d53ab0c12481ea91e366fb3f03d9b16e1f5d4c'
    idx={(r[0],r[1]):dict(zip(tbl['columns'],r,strict=True)) for r in tbl['rows']}
    jobs=[r for r in load_json(WORK)['windows'] if r['instance'] is None]
    assert len(jobs)==723 and sum(r['native_land_cells'] for r in jobs)==841434
    sources=Sources(args.root,root)
    geo=load_geography(sources)
    dry=geo['dry']; label, island_info=islands(sources,dry)
    hist_path=sources.file(V7+'_components.json',expected='fb75becca30c17c60ee14de0a1f69478a47e8c1c1537848754a88b8a1b12c5a7')
    with np.load(sources.file(V7+'.npz',expected='e319c5702d78c62f9dcd5d7ea8cbdf09e22cb328f571a6d1399c734758dcafd1'),allow_pickle=False) as mask:
        assert list(mask['shape'])==list(dry.shape)
        unc=np.unpackbits(mask['uncovered'],count=dry.size).reshape(dry.shape)
    active, num=ndimage.label(unc,structure=S8,output=np.uint16)
    records=load_json(hist_path)['components']
    assert num==len(records)==606 and not any(r['artifact_suspect'] for r in records)
    expected={r['component']:r for r in records}
    classes={r['district_instance_id']:r['class_id'] for r in geo['v9']['instances']}
    owners=np.zeros(num+1,np.uint8)
    patch_sizes=np.bincount(active.reshape(-1))
    for i,bb in enumerate(ndimage.find_objects(active),1):
        r=expected[i]
        assert [bb[0].start,bb[1].start,bb[0].stop,bb[1].stop]==r['bbox_native'] and patch_sizes[i]==r['n_px']
        if r['assigned_instance']:
            assert r['assigned_instance'] in classes
            owners[i]=int(r['assigned_instance'].split('E')[1])
    def field(rel,name):
        path=RF+rel
        with np.load(sources.file(path,expected=tbl['source_sha256'][path]),allow_pickle=False) as z:
            return z[name]
    ranges=field('ranges_20260918_v3/lp_ranges.npz','range_id')
    rough=field('uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id')
    ocean=(geo['classes']==0)
    ocean_contacts=ndimage.binary_dilation(ocean,structure=ndimage.generate_binary_structure(2,1))
    atlas=LPGeologyMap.load()
    windows=[]; arrays={}; summary=Counter()
    modes=Counter()
    for job in jobs:
        a,b,c,d=job['bbox_yx']
        by,bx=a//96,b//96
        crop=np.s_[a:c,b:d]
        dry_cells=dry[crop]
        row=idx[by,bx]
        assert row['instance'] is None and int(dry_cells.sum())==row['dry_binding_cells']==job['native_land_cells']
        signed=atlas.bind(np.arange(a,c)[:,None],np.arange(b,d)[None,:],land=dry_cells,rift_floor=geo['rift'][crop],fjord_district=geo['fjord'][crop])
        layer=np.zeros(dry_cells.shape,TYPE)
        vals=dict(native_class=geo['classes'][crop],component=active[crop],district=owners[active[crop]],
                  island=label[crop],range_id=ranges[crop],rough_id=rough[crop],geology=signed['bound_bits'],
                  sea_face=ocean_contacts[crop])
        for k,value in vals.items():
            if int(np.max(value))>np.iinfo(layer[k].dtype).max:
                raise ValueError('Coastal field exceeds dtype '+k)
            layer[k][dry_cells]=value[dry_cells]
        def has(k):
            return layer[k]>0
        district, isl, comp=has('district'),has('island'),has('component')
        # Preserve both district and named island; the specific island contract takes precedence.
        counts=dict(dry=int(dry_cells.sum()),recorded_district=int(district.sum()),inventory_island=int(isl.sum()),
                    both_district_and_inventory_island=int((district&isl).sum()),island_only=int((~district&isl).sum()),
                    historical_island_only=int((comp&~district&~isl).sum()),
                    no_district_or_island=int((dry_cells&~comp&~isl).sum()),outside_historical_component=int((dry_cells&~comp).sum()),
                    mapped_ranges=int(has('range_id').sum()),mapped_rough=int(has('rough_id').sum()),mapped_geology=int(has('geology').sum()),
                    faces_open_ocean=int(has('sea_face').sum()))
        assert sum(counts[k] for k in ('recorded_district','island_only','historical_island_only','no_district_or_island'))==counts['dry']
        assert histogram(layer['island'])==dict(row['island_bodies'])
        assert histogram(layer['range_id'])==dict(row['range_ids'])
        assert histogram(layer['rough_id'])==dict(row['rough_region_ids'])
        assert not row['ruled_terrain_cells_by_code'] and not row['adjoining_plain_blend_cells']
        assert histogram(layer['geology'])=={int(k):n for k,n in row['bound_geology'] if k}
        distinct=histogram(layer['district'])
        modes['multi_district_windows']+=len(distinct)>1
        modes['mixed_district_island_windows']+=bool(distinct) and bool(counts['inventory_island'])
        modes['with_unresolved_cells']+=counts['no_district_or_island']>0
        summary.update(counts)
        arrays[f'b{by}_{bx}']=layer
        windows.append(dict(block_yx=[by,bx],bbox_yx=[a,b,c,d],district_cells=distinct,
                            island_cells=histogram(layer['island']),component_cells=histogram(layer['component']),
                            counts=counts))
    assert summary['dry']==841434
    np.savez_compressed(args.out/'FACES.npz',**arrays)
    index=dict(schema='lp-dry-coast-dispatch-v1',source_sha256=sources.ids, face_sha256=file_identity(args.out/'FACES.npz')['sha256'],
               registry_sha256=declared.record()['registry_sha256'],totals=summary,window_types=modes,
               islands=island_info,district_classes=classes,components={row['component']:{k:row[k] for k in ('assigned_instance','artifact_suspect','bbox_native','n_px')} for row in records},
               windows=windows)
    (args.out/'INDEX.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    result=dict(status='PASS',windows=len(windows),totals=summary,window_types=modes,source_components=num,
                index_sha256=file_identity(args.out/'INDEX.json')['sha256'],archive_sha256=index['face_sha256'])
    (args.out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
