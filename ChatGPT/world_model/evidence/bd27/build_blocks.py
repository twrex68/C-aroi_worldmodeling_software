"""Materialise the LP native-block terrain bindings without constructing heights."""
import argparse
from collections import Counter, defaultdict
import gc
import json
import os
from pathlib import Path
import traceback

import numpy as np

from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.lp_basin_routes import resolve_basin_routes
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from binding_inputs import verify_inputs
from block_sources import BBOX, BP, OBL, PLAINS, RF, SHAPE, Sources, islands, lake_controls, load_geography, read


COLUMNS = ['block_y','block_x','instance','class','land_final_cells','land_final_km2','dry_binding_cells',
           'source_geology','bound_geology','held_geology','lake_country_cells','named_water_cells','raise_cells',
           'fine_fjord_cells','fine_rift_cells','range_ids','rough_region_ids','continent_ids',
           'island_bodies','routed_origin_labels','plain_proposal','contact_roles','registry_set']


def registry_blocks(s):
    """The registry's usual bbox overlap, calculated for all 96-pixel blocks together."""
    reg = Registry(str(s.data), str(s.file(OBL+'REGISTRY.json',local=True)))
    rows = {r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    blocks = defaultdict(list)
    omitted = []
    ordered = sorted(rows)
    for idx, oid in enumerate(ordered):
        loc = rows[oid]['locator']
        if not loc:
            omitted.append(oid)
            continue
        bits = reg._packed_locator(loc)
        # 96 cells align to twelve whole bytes. Zero padding in the final byte has no hits.
        by_row = np.maximum.reduceat(bits, np.arange(0,SHAPE[0],BP), axis=0)
        coarse = np.maximum.reduceat(by_row,np.arange(0,bits.shape[1],BP//8),axis=1)
        for y,x in np.argwhere(coarse):
            blocks[int(y),int(x)].append(idx)
    return rows,ordered,omitted,blocks


def histogram(a, positive=True):
    values, counts = np.unique(a,return_counts=True)
    return [[int(k),int(n)] for k,n in zip(values,counts) if k or not positive]


def read_field(s, rel, key):
    with np.load(s.file(RF+rel),allow_pickle=False) as f:
        result=f[key]
    if result.shape!=SHAPE:
        raise ValueError('Native field alignment differs: '+rel)
    return result


def read_aux(s):
    ranges=read_field(s,'ranges_20260918_v3/lp_ranges.npz','range_id')
    rough=read_field(s,'uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id')
    continents=np.load(s.file(RF+'continent_ids_20261004_v1/lp_continent_ids.npy'),mmap_mode='r')
    basins=read_field(s,'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz','labels')
    range_rows=read(s.file(RF+'range_types_ruled_20260925_v4/range_types_ruled.json'))['ranges']
    ranges_by_id={r['range_id']:{k:r[k] for k in ('atlas_id','type','front_bearing_deg','provisional','source')}
                  for r in range_rows if r['sheet']=='lp'}
    return ranges,rough,continents,basins,ranges_by_id


def summarize(items):
    totals=Counter()
    for pairs in items:
        totals.update(dict(pairs))
    return dict(sorted(totals.items()))


def build(s):
    manifest=verify_inputs()
    rows,ids,unlocated,block_hits=registry_blocks(s)
    gc.collect()
    geo=load_geography(s)
    named,raised,lake_country=lake_controls(s,rows)
    island_labels,island_table=islands(s,geo['dry'])
    eligible=geo['dry']&(named==0)
    ranges,rough,continents,basins,range_table=read_aux(s)
    del geo['dry']
    geology=LPGeologyMap.load()
    v9=geo['v9']
    owner_table={i:r['district_instance_id'] for i,r in enumerate(v9['instances'],1)}
    denominator={r['instance']:r for r in geo['ledger']['instances']}
    proposals=read(s.file(PLAINS,local=True))
    prop={(r[0],r[1],r[2]):r[4] for r in proposals['blocks']}
    routes=resolve_basin_routes(list(rows.values()))
    source_rows={tuple(row['locator']['values']):oid for oid,row in rows.items()
                 if oid.startswith('OBL-R101-1-LP-') and row['locator']['type']=='npz_label'}
    assert len(source_rows)==8
    routed_labels=np.array(sorted(r['native_label'] for r in routes.values()))
    class_by_id={i:r['class_id'] for i,r in denominator.items()}
    nby,nbx=geo['owners'].shape
    result=[]
    sets={}
    residual=[]
    comparison=defaultdict(lambda:[0,0,0.,0])
    outsider=Counter()
    nx=np.arange(SHAPE[1])[None,:]
    for by in range((SHAPE[0]+BP-1)//BP):
        y0=by*BP
        if y0>=SHAPE[0]: break
        y1=min(y0+BP,SHAPE[0])
        yy=np.arange(y0,y1)[:,None]
        land=eligible[y0:y1]
        bound=geology.bind(yy,nx,land=land,rift_floor=geo['rift'][y0:y1],fjord_district=geo['fjord'][y0:y1])
        for bx in range((SHAPE[1]+BP-1)//BP):
            x0=bx*BP
            if x0>=SHAPE[1]: break
            x1=min(x0+BP,SHAPE[1])
            win=np.s_[y0:y1,x0:x1]
            local=np.s_[:,x0:x1]
            in_inventory=by<nby and bx<nbx
            k=int(geo['owners'][by,bx]) if in_inventory else 0
            legacy_n=int(geo['ledger_land'][win].sum())
            good=land[local]
            n=int(good.sum())
            if not (k or legacy_n or n): continue
            owned=owner_table.get(k)
            cls=class_by_id.get(owned)
            area=float(geo['areas'][by,bx]) if in_inventory else 0.
            km2=legacy_n*(area/(BP*BP)) if area>0 else None
            if k:
                group=comparison[owned]
                group[0]+=1
                group[1]+=legacy_n
                group[2]+=km2 or 0.
                group[3]+=n
            else:
                outsider['blocks']+=1
                outsider['land_final_cells']+=legacy_n
                outsider['area_known_km2']+=km2 or 0.
                outsider['dry_binding_cells']+=n
                outsider['land_final_cells_inside_v9' if in_inventory else 'land_final_cells_beyond_v9']+=legacy_n
            source,bits,held=[histogram(bound[field][local][good],positive=False) for field in ('source_bits','bound_bits','held_bits')]
            sh=lambda field: histogram(field[win][good])
            island_ids=sh(island_labels)
            basin=basins[win][good]
            basin_ids=histogram(basin[np.isin(basin,routed_labels)])
            candidates=prop.get((owned,by,bx))
            if candidates=='high plain: fjordland to confirm':
                # Revisit the same class-12 ground on which the old D09 proposal was measured.
                plain=good & (geo['classes'][win]==12) & geo['ledger_land'][win]
                island_cells=plain & (island_labels[win]>0)
                mapped=plain & ((bound['bound_bits'][local]!=0) | geo['fjord'][win] | geo['rift'][win]
                                | (rough[win]>0) | (ranges[win]>0) | lake_country[win])
                open_cells=plain & ~island_cells & ~mapped
                residual.append(dict(instance=owned,block_y=by,block_x=bx,plain_cells=int(plain.sum()),
                    island_cells=int(island_cells.sum()),ruled_context_cells=int(mapped.sum()),
                    island_and_ruled_context_cells=int((mapped&island_cells).sum()),
                    unresolved_cells=int(open_cells.sum()),unresolved_km2_v9=round(float(open_cells.sum())*area/BP**2,3)))
            if candidates in ('high plain: fjordland to confirm','highland plains (author)','fjordland (author)'):
                # D-107, the named fjord outline and the actual island footprints govern these places.
                # Preserve the historic reference in D09_BLOCKS_r2 rather than reasserting it here.
                candidates=None
            contact=[]
            if owned=='LP-E008':
                for dy,dx,face in ((0,1,'east'),(-1,0,'north'),(1,0,'south'),(0,-1,'west')):
                    y,x=by+dy,bx+dx
                    if 0<=y<nby and 0<=x<nbx and owner_table.get(int(geo['owners'][y,x]))=='LP-E024':
                        contact.append([face,'hinterland at E024 contact'])
            current=tuple(block_hits[by,bx])
            key=sets.setdefault(current,len(sets))
            result.append([by,bx,owned,cls,legacy_n,round(km2,5) if km2 is not None else None,n,
                source,bits,held,int((lake_country[win]&good).sum()),histogram(named[win]),
                int((raised[win]&good).sum()),int((geo['fjord'][win]&good).sum()),int((geo['rift'][win]&good).sum()),
                sh(ranges),sh(rough),sh(continents),island_ids,basin_ids,candidates,contact,key])
    if set(comparison)!=set(denominator):raise ValueError('Incomplete district inventory')
    for iid,(blocks,legacy_n,km2,n) in comparison.items():
        src=denominator[iid]
        if blocks!=src['blocks'] or legacy_n!=src['land_px'] or abs(km2-src['land_km2'])>.051:
            raise ValueError('District area or sample count differs from published ledger: '+iid)
    historical=geo['ledger']['totals']
    if outsider['land_final_cells_inside_v9']!=historical['land_px_outside_instanced_blocks']:
        raise ValueError('Ownerless land count differs from published ledger')
    if sum(r[4] for r in result)!=historical['sheet_land_px']:
        raise ValueError('Sheet-wide sample count differs from published ledger')
    summaries={}
    for idx,name in ((7,'source'),(8,'bound'),(9,'held')):
        summaries[name+'_cells_by_bits']=summarize(r[idx] for r in result)
    for r in result:
        if any(sum(n for _,n in r[i])!=r[6] for i in (7,8,9)):
            raise ValueError('Incomplete geology partition')
    if len({(r[0],r[1]) for r in result})!=len(result):
        raise ValueError('Repeated native block')
    return dict(schema='lp-block-terrain-bindings-v1',authority='D-107 and per-block registry rows',
        native_shape=SHAPE,block_width=BP,columns=COLUMNS,rows=result,
        totals=dict(instances=len(denominator),owned_blocks=sum(v[0] for v in comparison.values()),
                    all_listed_blocks=len(result),instanced_land_final_km2=sum(v[2] for v in comparison.values()),
                    ownerless=outsider,native_ledger_land=historical['sheet_land_px'],
                    dry_binding_cells=int(eligible.sum()),dry_cells_with_two_substrates_in_block=sum(
                        r[6] for r in result if any(v&1 for v,n in r[8]) and any(v&2 for v,n in r[8])),
                    blocks_with_uplift_and_plain=sum(any(v&1 for v,n in r[8]) and any(v&2 for v,n in r[8]) for r in result),**summaries),
        residual_high_plain_blocks=residual,
        area_caveat='Unscaled measured v9 polygon/block area, subject to the outstanding roughly 6% difference from canon. Dry-only counts after the four later lake controls use their own denominator.',
        instances={iid:dict(stable_feature_id=src['stable_feature_id'],class_id=src['class_id'],
                neighbours=[n['neighbour'] for n in src['neighbours']],water_contact=src['water_contact'],
                operator_inventory_20261123=src['operator_status'],holds_20261123=src['holds'],
                block_count=comparison[iid][0],ledger_land_cells=comparison[iid][1],dry_binding_cells=comparison[iid][3])
            for iid,src in denominator.items()},islands=island_table,ranges=range_table,
        rough_regions={k[0]:oid for k,oid in source_rows.items()},basin_controls=routes,
        registry_codes=ids,registry_sets=list(sets),unlocated=unlocated,
        unresolved_route_corridors=sorted(v['source_obligation'] for v in routes.values()
                                          if v['corridor_status']=='unresolved'),
        field_evidence={
          'instance/class':'Measured v9 owner at this 96-native-cell block. Null owner marks native land outside the inventoried instances.',
          'land_final':'Same source and area formula as the November 23 ledger, which excluded partial strips beyond the v9 block grid. Null area means v9 has no area, not zero.',
          'dry_binding_cells':'Native partition is dry (class >=4 and lake_id==0) and outside the four later approved named lake beds.',
          'geology':'D-107, ruled geography. Each [bitword,count] pair describes a disjoint group of eligible dry cells. 1=raised sea bed, 2=surrounding high plains, 4=depressed rift bed, 8=fjord surface; 9=raised bed plus fjord. Zero is also counted. Source=nearest author-map cell; bound=accepted map/fine agreement; held=R78/R122 outline disagreement for that feature. No height has been constructed.',
          'lake_country_cells':'Ruled November 25, OBL-LAKE-COUNTRY-2026-11-25: <=125 statute miles great-circle from the nearest native shoreline centre of the four registered beds. Independent of D-107 substrate.',
          'named_water_cells':'Actual bed cells, including water outside older lake masks. 1 Carrand, 2 Wuran, 3 Osul, 4 Saral. Four individual middle-family stages govern.',
          'raise_cells':'Measured dry intersection with the specific R138-1.4 native raise. Its 500 m minimum is distinct from lake-country membership.',
          'fine_fjord_cells/fine_rift_cells':'Independent measured dry cells inside the R122-1 native fjord district and the R78-2 authored floor. Retain R94/R125 profile and taper, R80 rim drainage and R15 passes at dispatch.',
          'rough_region_ids':'[native label, dry count]. rough_regions resolves each positive label to the ruled R101 kind. Additional R100/R103 controls are in the block ruling set.',
          'range_ids/contact_roles':'[range label, dry count] with ruled types and bearings in ranges. The E008 contact with E024 is hinterland. Other per-cell front/hinterland faces, margins and crest roles still require structural binding.',
          'continent_ids':'[continent label, dry count] from the R126 native split (1 Lishan, 2 Palantine).',
          'island_bodies':'[native island body, dry count] from individual 8-connected shore footprints. Size bins and special geology come from inventory/gazetteer. Islets fold into small; massive into huge. Climate band uses the proposed 23.5/55 degree framework; missing formation remains null.',
          'routed_origin_labels':'[departure basin label, dry count]. basin_controls resolves each mapped origin to the ruled legs/receivers. Null/unlisted labels lack a physical receiving route; a coast contact is not an outlet assignment.',
          'plain_proposal':'Historical measured D09 subtype proposal requiring review; applies only as a candidate outside more specific ruled features. Blank means no eligible D09 proposal retained. Elevations of the historical surface do not bind.',
          'residual_high_plain_blocks':'All 50 old purple-high-plain candidates, on their original unprotected partition class 12 and current dry land. Island and other ruled contexts may overlap; unresolved is the remainder after their union. This locates remaining surface-form work; an identified regional context alone is not a finished operator.',
          'registry_set':'Zero-based index into registry_sets, then registry_codes. These are conservative full-block lookup intersections including water. Values represent carried source requirements, not proof of resulting terrain.',
          'outside_map':'Unpainted or unavailable D-107 geography adds no map binding. Native protected controls and unresolved other S3 roles remain distinct.',
        },
        binding_inputs_sha256=declared.record()['declaration']['binding_inputs_sha256'],
        source_sha256=s.ids,map_provenance=geology.provenance)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'): p.add_argument('--'+k,required=True,type=Path)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        data=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
        declared.require_inside('lp', BBOX, root=data)
        doc=build(Sources(args.root,data))
        (args.out/'BLOCK_BINDINGS.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
