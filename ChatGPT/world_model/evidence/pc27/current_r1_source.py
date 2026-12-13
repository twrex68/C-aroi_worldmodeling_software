"""Publish the current LP table and compare every detailed binding to the signed native masks."""
import argparse
from collections import Counter
import gc
import json
import os
from pathlib import Path
import traceback

import numpy as np

from current_inputs import BOX, HERE, MODEL, REGISTRY, TABLE, TABLE_SHA, digest, read, verify_inputs
from block_sources import BP, SHAPE, Sources, load_geography
from build_blocks import registry_blocks
from check_blocks import artwork
from world_model.lp_plain_blends import PlainBlends
from world_model.lp_terrain_bindings import FJORD, HIGH_PLAINS, RIFT, UPLIFT, LPGeologyMap
from world_model.obligations import declared


def histogram(a):
    pairs=np.bincount(a,minlength=16)
    return [[int(k),int(pairs[k])] for k in np.flatnonzero(pairs)]


def dump(path, data, compact=False):
    path.write_bytes((json.dumps(data,ensure_ascii=False,allow_nan=False,indent=None if compact else 2,
                                 separators=(',',':') if compact else None)+'\n').encode())


def run(args):
    data=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=data)
    manifest=verify_inputs()
    table=read(TABLE)
    sources=Sources(args.root,data)
    _,codes,unlocated,hits=registry_blocks(sources)
    gc.collect()
    native=load_geography(sources)
    atlas=LPGeologyMap.load()
    blend_info=atlas.controls['adjoining_plain_blends']
    blend_path=args.root/blend_info['path']
    assert digest(blend_path)==blend_info['sha256']
    blend_doc=read(blend_path)
    blend=PlainBlends.load(args.root,blend_info)
    expected_blend={(b['block_y'],b['block_x']):b['cells'] for b in blend_doc['blocks']}
    old_columns=list(table['columns'])
    table['columns'] += ['artwork_outline_difference','adjoining_plain_blend_cells']
    field={key:i for i,key in enumerate(table['columns'])}
    rows={(r[0],r[1]):r for r in table['rows']}
    assert len(rows)==table['totals']['all_listed_blocks']==3907
    sets={}
    sums={k:Counter() for k in ('source','bound','held','difference')}
    summary=Counter()
    witnesses={}
    mixed_ground=0
    source_image,iy,ix=artwork(MODEL/'obligations/records/lp_geology_20261127')
    sy,sx=source_image.shape
    x=np.arange(SHAPE[1])[None,:]
    for y0 in range(0,SHAPE[0],BP):
        y1=min(SHAPE[0],y0+BP)
        dry=native['dry'][y0:y1]
        rift=native['rift'][y0:y1]
        fjord=native['fjord'][y0:y1]
        y=np.arange(y0,y1)[:,None]
        result=atlas.bind(y,x,land=dry,rift_floor=rift,fjord_district=fjord)
        covered=((iy[y0:y1,None]>=0)&(iy[y0:y1,None]<sy)&(ix>=0)&(ix<sx))
        source=np.where(covered,source_image[iy[y0:y1,None].clip(0,sy-1),ix.clip(0,sx-1)],0)
        approved=np.where(dry,(source&(HIGH_PLAINS|UPLIFT)) | np.uint8(RIFT)*rift | np.uint8(FJORD)*fjord,0)
        changed=np.where(covered & dry,(approved^source)&(RIFT|FJORD),0)
        np.testing.assert_array_equal(result['bound_bits'],approved)
        np.testing.assert_array_equal(result['source_bits'],source)
        np.testing.assert_array_equal(result['disagreement_bits'],changed)
        assert not result['held_bits'].any()
        for label,mask in (
            ('fine_fjord_only',((source&FJORD)==0)&fjord&dry&covered),
            ('coarse_fjord_only',((source&FJORD)!=0)&~fjord&dry&covered),
            ('fine_rift_only',((source&RIFT)==0)&rift&dry&covered),
            ('coarse_rift_only',((source&RIFT)!=0)&~rift&dry&covered),
            ('uplift_fjord',((approved&(FJORD|UPLIFT))==(FJORD|UPLIFT))),
            ('fine_beyond_map',~covered&dry&(rift|fjord)),
            ('water_in_fine',~dry&(rift|fjord)),
        ):
            n=int(mask.sum())
            summary[label]+=n
            if n and label not in witnesses:
                wy,wx=np.unravel_index(np.argmax(mask),mask.shape)
                witnesses[label]=[y0+int(wy),int(wx)]
        for x0 in range(0,SHAPE[1],BP):
            x1=min(x0+BP,SHAPE[1])
            key=(y0//BP,x0//BP)
            row=rows.get(key)
            local=np.s_[:,x0:x1]
            land=dry[local]
            if row is None:
                assert not land.any()
                continue
            assert len(row)==len(old_columns) and row[field['dry_binding_cells']]==land.sum()
            raw=histogram(source[local][land])
            bound=histogram(approved[local][land])
            held=histogram(result['held_bits'][local][land])
            diff=histogram(changed[local][land])
            assert raw==row[field['source_geology']]
            assert diff==row[field['held_geology']],key
            assert int((land&fjord[local]).sum())==row[field['fine_fjord_cells']]
            assert int((land&rift[local]).sum())==row[field['fine_rift_cells']]
            for name, pairs in [('source',raw),('bound',bound),('held',held),('difference',diff)]:
                sums[name].update(dict(pairs))
            if any(k&UPLIFT for k,n in bound) and any(k&HIGH_PLAINS for k,n in bound):
                summary['mixed_substrate_blocks']+=1
                mixed_ground+=int(land.sum())
            members=tuple(hits[key])
            row[field['registry_set']]=sets.setdefault(members,len(sets))
            row[field['bound_geology']]=bound
            row[field['held_geology']]=held
            n=expected_blend.get(key,0)
            if n:
                fields=blend.window([y0,x0,y1,x1],land,approved[local])
                valid=fields['adjoining_plain_blend']
                assert int(valid.sum())==n and 'OBL-D110-PLAIN-BLENDS' in {codes[i] for i in members}
                np.testing.assert_array_equal(fields['adjoining_plain_weights'].sum(axis=-1),valid.astype(int)*10000)
            row.extend([diff,n])
    summary['blended_cells']=sum(expected_blend.values())
    assert summary['blended_cells']==4004 and len(expected_blend)==5
    for item in table['residual_high_plain_blocks']:
        key=item['block_y'],item['block_x']
        n=item['unresolved_cells']
        assert n==expected_blend.get(key,0)
        item.update(previously_unresolved_cells=n,adjoining_plain_blend_cells=n,
                    adjoining_plain_blend_km2_v9=item['unresolved_km2_v9'],unresolved_cells=0,unresolved_km2_v9=0.)
    for field_name,total in sums.items():
        table['totals'][field_name+'_cells_by_bits']=dict(sorted(total.items()))
    table['totals'].update(blocks_with_uplift_and_plain=summary['mixed_substrate_blocks'],
        dry_cells_with_two_substrates_in_block=mixed_ground,adjoining_plain_blend_cells=summary['blended_cells'])
    table.update(authority='D-107 mapped substrates, D-109 water and high plains, D-110 plain transitions and detailed outlines',
        registry_codes=codes,registry_sets=list(sets),unlocated=unlocated,numeric_controls=atlas.controls,
        map_provenance=atlas.provenance,prior_table_sha256=TABLE_SHA,
        binding_inputs_sha256=declared.record()['declaration']['binding_inputs_sha256'])
    table['source_sha256'].update(sources.ids)
    table['source_sha256'][blend_info['path']]=blend_info['sha256']
    table['field_evidence'].update(geology='Source stores the regional drawing. Bound stores its substrate on dry land and exact detailed R78-2 / R122 dry memberships. Held identifies missing fine inputs. Artwork disagreement is retained separately.',
        artwork_outline_difference='Disjoint [bitword,count] histogram where covered drawing and signed fine outline differ on dry land; D-110 resolves these cells.',
        adjoining_plain_blend_cells='Only the formerly unassigned five D-109 patches. The signed per-cell weights and adjacent sources are in numeric_controls.adjoining_plain_blends.',
        residual_high_plain_blocks='Historical 50-block review inventory, with previous unassigned area retained and D-110 blend counted separately.',
        outside_map='Detailed fjord and rift memberships apply to dry land wherever their own signed sources cover it.')
    expected=sum(v for k,v in sums['bound'].items() if k)
    assert sum(sums['bound'].values())==table['totals']['dry_binding_cells']
    assert sums['difference'][RIFT]==118903 and sums['difference'][FJORD]==1084447
    dump(args.out/'BLOCK_BINDINGS.json',table,True)
    result=dict(registry_sha256=manifest['registry_sha256'],block_table_sha256=digest(args.out/'BLOCK_BINDINGS.json'),
        previous_table_sha256=TABLE_SHA,blocks=len(rows),instances=len(table['instances']),dry_cells=sum(sums['bound'].values()),
        land_with_geology=expected,source_difference_remains_held=0,dry_cells_by_final_bitword=table['totals']['bound_cells_by_bits'],
        detailed_membership_and_blends=summary,witnesses=witnesses,unresolved_review_cells=0,
        unrelated_steep_candidates=sum(row[field['plain_proposal']]=='steeper than the A1 bank (no category)' for row in rows.values()))
    dump(args.out/'TERRAIN_SUMMARY.json',result)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
