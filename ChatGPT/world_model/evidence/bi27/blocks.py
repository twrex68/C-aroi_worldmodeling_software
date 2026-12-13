"""Count the available plain and its overlapping ruled features in each D-114 review block."""
import argparse
from collections import Counter
import gc
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lp_mega_rivers
from world_model.lp_plain_blends import PlainBlends
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.lp_terrain_bindings import LPGeologyMap, UPLIFT, HIGH_PLAINS, RIFT, FJORD
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
REG = MODEL/'obligations/REGISTRY.json'
MANIFEST = HERE.parent/'pr27/BINDING_INPUTS.json'
TABLE = HERE.parent/'xp27/current_r1/out/BLOCK_BINDINGS.json'
PLACES = HERE.parent/'ls27/places_r1/out/PLACES.json'
sys.path.append(str(HERE.parent/'bd27'))
from block_sources import BBOX, BP, PLAINS, RF, Sources, islands, lake_controls, load_geography
from build_blocks import read_aux

CLASSES = ('ocean','fjord water','lake','channel','range','lone mountain','hill','authored pass','valley',
           'pass corridor','rift','range margin','plain')
ORDER = ('v9 land boundary','detailed rift floor','detailed fjord','uplifted seabed','surrounding high plain',
         'authored terrain patch','adjoining plain blend','mapped range','mountain interior','rough country',
         'island','lake-country raised ground','four-lake country','authored river guide','built outlet terrain')
HYDRO = {
    'LP split-outlet lake valleys and divide': ('mr27/divlow_r1/out/d000', 'divide'),
    'P7 coastal approach': ('bc27/coast_r1/out/1f','drainage_elevation_m'),
    'P11 regional valley': ('bc27/rough_r2/out/0f','surface_m'),
    'P12 outlet': ('bc27/extend_r1/out/2f','drainage_elevation_m'),
    'P14 outlet': ('bc27/extend_r1/out/3f','drainage_elevation_m'),
    'P9 isthmus outlet': ('pi27/build_r3/out/0f','surface_m')}


def inputs(data):
    declared.require_inside('lp', BBOX, root=data)
    m = load_json(MANIFEST)
    receipt = declared.record()
    assert receipt['declaration']['binding_inputs_sha256']==file_identity(MANIFEST)['sha256']
    assert receipt['registry_sha256']==m['registry_sha256']==file_identity(REG)['sha256']
    for path, sig in m['files'].items():
        assert file_identity(ROOT/path)['sha256']==sig, path
    assert m['individual_plain_review']['block_assignments_approved_by_D114']==0
    return m


def slice_box(box):
    return np.s_[box[0]:box[2],box[1]:box[3]]


def intersect(box, source_box, source):
    a,b,c,d = box
    y,x,y1,x1 = source_box
    out = np.zeros((c-a,d-b),bool)
    top,left,bottom,right=max(y,a),max(x,b),min(y1,c),min(x1,d)
    if top<bottom and left<right:
        out[top-a:bottom-a,left-b:right-b]=source[top-y:bottom-y,left-x:right-x]
    return out


def hydro_surfaces():
    layers, signatures = {}, {}
    for name,(folder,key) in HYDRO.items():
        journal = HERE.parent/folder/'journal'
        commit_path = journal/'commit-000001.json'
        commit = load_json(commit_path)
        blob = journal/commit['blob']['path']
        assert file_identity(blob)['sha256']==commit['blob']['sha256']
        with np.load(blob,allow_pickle=False) as f:
            active = ((f['channel_id']>0)|(f['raised_divide']>0)) if key=='divide' else np.isfinite(f[key])
        box=commit['state']['native_bbox']
        assert active.shape==(box[2]-box[0],box[3]-box[1])
        layers[name]=(box,active)
        signatures[name]=dict(commit=commit_path.relative_to(ROOT).as_posix(),journal_sha256=file_identity(commit_path)['sha256'],
            blob_sha256=commit['blob']['sha256'])
    return layers,signatures


def searches(data, blocks):
    reg = Registry(str(data),str(REG))
    whole = reg.check(dict(bbox=BBOX))
    assert 'OBL-D114-LEVEL-PLAIN-BLOCK-REVIEW' in [row['obligation_id'] for row in whole['hits']]
    rows = {r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    result = {key:{} for key in blocks}
    for oid,row in rows.items():
        if not row['locator'] or not (row.get('routing',{}).get('legs') or oid in {
            'OBL-D112-LP-MEGA-RIVERS','OBL-D112-LP-OUTLET-GRADES','OBL-D111-CARGO-PASSING'}):
            continue
        packed = reg._packed_locator(row['locator'])
        for key,box in blocks.items():
            a,b,c,d=box
            hit=int(np.unpackbits(packed[a:c,b//8:(d+7)//8],axis=1)[:,:d-b].sum())
            if hit:
                result[key][oid]=hit
    return rows,result,whole['untested_ids']


def mountain_interior(classes,box,transform):
    a,b,c,d=box
    lat,_=transform.latlon((a+c-1)*.5,(b+d-1)*.5)
    spacing=np.asarray(transform.mean_step_km(lat))
    radii={max(1,round(30./s)) for s in (*spacing,np.sqrt(spacing.prod()))}
    pad=max(radii)
    top,left=max(0,a-pad),max(0,b-pad)
    patch=np.isin(classes[top:c+pad,left:d+pad],[4,5]).astype(float)
    roi=np.s_[a-top:c-top,b-left:d-left]
    return np.logical_or.reduce([ndimage.uniform_filter(patch,2*r+1,mode='nearest')[roi]>=.35 for r in radii])


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    manifest=inputs(data)
    t=load_json(TABLE)
    places=load_json(PLACES)
    assert file_identity(TABLE)['sha256']==places['table_sha256']
    table={(x[0],x[1]):dict(zip(t['columns'],x,strict=True)) for x in t['rows']}
    old=load_json(ROOT/PLAINS)
    oldrows={(x[1],x[2]):dict(zip(old['columns'],x,strict=True)) for x in old['blocks'] if x[4]=='level interior'}
    blocks={tuple(p['block_yx']):p['box'] for p in places['blocks']}
    assert set(blocks)==set(oldrows) and len(blocks)==225
    rows,search,unlocated=searches(data,blocks)
    gc.collect()
    src=Sources(ROOT,data)
    geo=load_geography(src)
    named,raised,country=lake_controls(src,rows)
    island,islands_by_id=islands(src,geo['dry'])
    ranges,rough,_,basins,range_info=read_aux(src)
    transform=NativeTransform.from_json(src.file(TRANSFORM))
    assert all(t['source_sha256'][rel]==sig for rel,sig in src.ids.items() if rel in t['source_sha256'])
    atlas=LPGeologyMap.load()
    blends=PlainBlends.load(ROOT,atlas.controls['adjoining_plain_blends'])
    patches=RuledTerrainPatches.load(ROOT,atlas.controls['ruled_terrain_patches'])
    graph=load_json(ROOT/lp_mega_rivers.REFERENCE['path'])
    assert file_identity(ROOT/lp_mega_rivers.REFERENCE['path'])['sha256']==lp_mega_rivers.REFERENCE['sha256']
    surfaces,hydro_refs=hydro_surfaces()
    result, masks = [],[]
    for key,box in sorted(blocks.items()):
        row,col=key
        a,b,c,d=box
        win=slice_box(box)
        tb=table[key]
        assert oldrows[key]['instance']==tb['instance']==geo['v9']['instances'][int(geo['owners'][key])-1]['district_instance_id']
        dry=geo['dry'][win] & (named[win]==0)
        cls=geo['classes'][win]
        plain=dry & (cls==12)
        bits=atlas.bind(np.arange(a,c)[:,None],np.arange(b,d)[None,:],land=dry,
                        rift_floor=geo['rift'][win],fjord_district=geo['fjord'][win])['bound_bits']
        blend=blends.window(box,dry,bits)['adjoining_plain_blend']
        patch=patches.window(box,dry,bits,blend)
        guide,guide_meta=lp_mega_rivers.window(graph,box)
        river=guide['mega_river_guide']
        built={name:intersect(box,*value) for name,value in surfaces.items()}
        exclusions=[~geo['ledger_land'][win],(bits&RIFT)!=0,(bits&FJORD)!=0,(bits&UPLIFT)!=0,(bits&HIGH_PLAINS)!=0,
                    patch!=0,blend,ranges[win]>0,mountain_interior(geo['classes'],box,transform),rough[win]>0,island[win]>0,
                    raised[win],country[win],river,np.logical_or.reduce(list(built.values()))]
        counts,detail={},{}
        flags=np.zeros(plain.shape,np.uint32)
        flags[plain]|=1
        for i,(name,mask) in enumerate(zip(ORDER,exclusions,strict=True),1):
            hits=mask & plain
            n=int((hits & (flags==1)).sum())
            if n: counts[name]=n
            if hits.any(): detail[name]=int(hits.sum())
            flags[hits]|=np.uint32(1<<i)
        masks.append(flags)
        ordinary=flags==1
        center=[(a+c-1)*.5,(b+d-1)*.5]
        lat,lon=map(float,transform.latlon(*center))
        neighbors=[]
        for dy,dx,face in ((-1,0,'north'),(0,1,'east'),(1,0,'south'),(0,-1,'west')):
            k=(row+dy,col+dx)
            if k not in table: continue
            n=table[k]
            neighbors.append(dict(id=f'{k[0]}/{k[1]}',district=n['instance'],face=face,
                proposal=n['plain_proposal'] or n['class'] or 'outside district inventory'))
        major=sorted(counts,key=counts.get,reverse=True)[:2]
        eligible_n=int(ordinary.sum())
        if not eligible_n:
            proposal=('Keep the existing '+(' and '.join(major) if major else 'terrain')+
                      ' controls across the '+format(int(plain.sum()),',')+' dry plain cells. No ordinary plain is available.')
        elif not major:
            proposal=f'Apply level texture to all {eligible_n:,} ordinary plain cells.'
        else:
            proposal=f'Apply level texture to the {eligible_n:,} ordinary plain cells around '+ ' and '.join(major)+'.'
        by_class={CLASSES[v]:int((cls==v).sum()) for v in np.unique(cls)}
        record=dict(id=f'{row}/{col}',district=tb['instance'],row=row,col=col,bbox_yx=box,centre_latlon=[round(lat,5),round(lon,5)],
            district_cells=plain.size,district_land_cells=int(dry.sum()),dry_plain_cells=int(plain.sum()),ordinary_cells=int(ordinary.sum()),
            excluded_plain_cells=int((plain&~ordinary).sum()),exclusions=counts,overlaps=detail,search=search[key],neighbours=neighbors,
            native_classes=by_class,features=dict(rough_regions={'LP-'+t['rough_regions'][str(v)].rsplit('LP-',1)[-1]:cnt for v,cnt in tb['rough_region_ids']},
                ranges={range_info[v]['atlas_id']:cnt for v,cnt in tb['range_ids']},islands={str(islands_by_id[v].get('name') or islands_by_id[v].get('id') or v):cnt for v,cnt in tb['island_bodies']},
                named_water={('Carrand','Wuran','Osul','Saral')[v-1]:cnt for v,cnt in tb['named_water_cells']},
                lake_country_cells=tb['lake_country_cells'],fine_fjord_cells=tb['fine_fjord_cells'],
                fine_rift_cells=tb['fine_rift_cells'],seabed_fjord_overlap_cells=int((dry&((bits&(FJORD|UPLIFT))==(FJORD|UPLIFT))).sum()),
                mapped_rivers=sorted({e['system_id'] for e in guide_meta['edges'] if 'system_id' in e}),
                built_outlets={name:int(mask.sum()) for name,mask in built.items() if mask.any()},basin_sources=tb['routed_origin_labels']),
            historical_label=tb['plain_proposal'],proposal=proposal,decision_status='pending_individual_review',
            prior_fall_m_per_km=oldrows[key]['fall_m_per_km'],coastal_context=oldrows[key]['coastal'])
        assert sum(counts.values())+record['ordinary_cells']==record['dry_plain_cells'] and dry.sum()==tb['dry_binding_cells']
        result.append(record)
    totals={k:sum(r[k] for r in result) for k in ('district_land_cells','dry_plain_cells','ordinary_cells','excluded_plain_cells')}
    totals.update(blocks=len(result),districts=len({r['district'] for r in result}),fully_governed=sum(r['ordinary_cells']==0 for r in result),
                  mixed=sum(r['ordinary_cells']>0 and r['excluded_plain_cells']>0 for r in result),approved=0)
    dest=args.out/'BLOCK_MASKS.npz'
    np.savez_compressed(dest,cells=np.stack(masks),block_yx=np.asarray(sorted(blocks),dtype=np.int16))
    output=dict(schema='lp-individual-level-plain-block-review-v1',units='Counts of native LP cells. Latitude and longitude in degrees.',
        registry_sha256=manifest['registry_sha256'],source_sha256=src.ids,hydrology_sources=hydro_refs,
        mask_sha256=file_identity(dest)['sha256'],exclusion_order=list(ORDER),unlocated_registry_rows=unlocated,totals=totals,blocks=result,
        interpretation=dict(district_cells='Area of the native decision block owned by this district, including water.',
            exclusions='Disjoint first matching control in exclusion_order among currently dry class-12 land. Existing nonplain native classes and water are listed separately.',
            overlaps='Every applicable exact or operational control on class-12 cells, before resolving intersections.',
            search='Counts within the full block of current river, cargo or basin registry search locations. These search counts never subtract plain.',
            mountain_interior='LP R124 mountain share of at least 35% on the existing local 30 km square-window guard. The three local pixel radii used by the hill-valley constructor retain marginal cells for the mountain builder.',
            detailed_terrain='Exact native detailed fjord and rift outlines govern. D107 painted uplift and orange high plains remain separate substrate controls.',
            waterways='Includes the ink-line river guides and the tested P7/P9/P11/P12/P14 outlet surfaces. At the divergent lake, retain the tested channel and divide. Wider searchable valleys keep their drainage obligations. Fine meanders and seasonal hydraulics follow during construction.',
            decisions='D114 requested individual review of 225 IDs. The geographic inventory contains no approvals.'))
    (args.out/'BLOCK_REVIEW.json').write_text(json.dumps(output,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')


def main(worker):
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try: worker(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise


if __name__=='__main__':
    main(run)
