"""Measure the eight remaining D09 locations against their signed native neighbours."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage

import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_plain_blends import EXPECTED_CODES, PlainBlends
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
PC = HERE.parent/'pc27'
sys.path.insert(0,str(PC))
from current_inputs import BOX, REGISTRY, digest, read, verify_inputs
from block_sources import BP, RF, Sources, islands, lake_controls, load_geography
from build_blends import field

TABLE_SHA = 'e92cd0ad8cdbb4be1a82516ba164be1c9ca4b02ef24e4b404ee834b09e018001'
STEEP_SHA = '5680b3c13bb8778b976f27ad4cb58c79236587918e2f5fbf56021b013f204cdb'
EXPECTED = {(16,25):4944,(19,58):1819,(19,59):2801,(19,63):1235,
            (22,53):1812,(35,55):3081,(35,65):4744,(43,32):1155}
CONTEXT = ['Water','Other land','Partition valley','Partition range, lone peak or hill',
           'Other plain','Proposed rolling plain','Proposed lowland plain','Proposed level interior',
           'Proposed wet coastal plain','Proposed mountain plain','D-110 adjoining plain',
           'Other reviewed steep plain','Ruled rough country','Mapped range','Uplifted seabed',
           'Orange high plain','Detailed rift floor','Detailed fjord country','Lake-country or interior raise',
           'Island','Current review ground']
PLAIN = {i:n for i,n in enumerate(['other or unassigned plain',*list(EXPECTED_CODES.values())[:5],
                                   'other reviewed steep plain'],0)}
PARTITION = ['ocean','fjord','lake','channel','range','lone peak','hill','authored pass','valley',
             'pass corridor','rift','margin','plain']
DIRECTIONS = {'north':(-1,0),'east':(0,1),'south':(1,0),'west':(0,-1)}
LAKES = {1:'Carrand',2:'Wuran',3:'Osul',4:'Saral'}
BITS = {1:'uplifted seabed',2:'orange high plain',4:'detailed rift floor',8:'detailed fjord country'}


def checked(path, sha):
    if digest(path)!=sha:
        raise ValueError('Changed source '+str(path))
    return read(path)


def outline_points(labels, transform, names):
    """Index native edge cell centres by feature, including positive-label shared faces."""
    edge=np.zeros(labels.shape,bool)
    step=labels[:-1]!=labels[1:]
    edge[:-1]|=step
    edge[1:]|=step
    step=labels[:,:-1]!=labels[:,1:]
    edge[:,:-1]|=step
    edge[:,1:]|=step
    edge[[0,-1],:]=True
    edge[:,[0,-1]]=True
    y,x=np.nonzero(edge & (labels!=0))
    ids=labels[y,x]
    lat,lon=transform.latlon(y,x)
    points={}
    for key,name in names.items():
        m=ids==key
        if m.any():
            selection=(lat[m],lon[m],y[m],x[m])
            if name in points:
                selection=tuple(np.concatenate((a,b)) for a,b in zip(points[name],selection,strict=True))
            points[name]=selection
    return points


def nearest_edges(centroid, landmarks):
    a,b=centroid
    result=[]
    for name,(lat,lon,y,x) in landmarks.items():
        distances=metric.gc_km(a,b,lat,lon)
        i=int(np.argmin(distances))
        phi,phi0=np.radians([lat[i],a])
        dl=np.radians(metric.wrap_dlon(lon[i]-b))
        bearing=np.degrees(np.arctan2(np.sin(dl)*np.cos(phi),
                           np.cos(phi0)*np.sin(phi)-np.sin(phi0)*np.cos(phi)*np.cos(dl)))%360
        direction=['N','NE','E','SE','S','SW','W','NW'][int((bearing+22.5)//45)%8]
        result.append(dict(feature=name,distance_km=round(float(distances[i]),2),
                           direction_from_patch=direction,native_edge_yx=[int(y[i]),int(x[i])]))
    return sorted(result,key=lambda item:item['distance_km'])


def named_controls(src, table, rules, ground):
    transform=NativeTransform.from_json(src.file(RF+'c1/refit_drymatched_20260918/lp/candidate_transform.json'))
    rough=field(src,table,RF+'uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id')
    ranges=field(src,table,RF+'ranges_20260918_v3/lp_ranges.npz','range_id')
    named,raised,country=lake_controls(src,rules)
    island,island_table=islands(src,ground['dry'])
    rough_labels={int(k):'LP-'+oid.rsplit('-',1)[1] for k,oid in table['rough_regions'].items()}
    range_labels={int(k):v['atlas_id'] for k,v in table['ranges'].items()}
    selectors=[(rough,rough_labels),(ranges,range_labels),(named,{k:v+' shore' for k,v in LAKES.items()}),
               (ground['rift'],{1:'Detailed rift floor'}),(ground['fjord'],{1:'Detailed fjord country'}),
               (island,{i:v['name'] for i,v in island_table.items() if v['name']})]
    landmarks={}
    for raster,names in selectors:
        points=outline_points(raster,transform,names)
        for name,locations in points.items():
            # Some geographic names cover several island bodies.
            if name in landmarks:
                locations=tuple(np.concatenate((a,b)) for a,b in zip(landmarks[name],locations,strict=True))
            landmarks[name]=locations
    return dict(transform=transform,rough=rough,ranges=ranges,named=named,raised=raised,country=country,
                island=island,landmarks=landmarks,rough_names=rough_labels,range_names=range_labels)


def adjacent_faces(mask):
    # Native padding ensures every review face has a represented neighbour, including at block seams.
    assert not (mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any())
    y,x=np.nonzero(mask)
    outside={}
    for name,(dy,dx) in DIRECTIONS.items():
        yy,xx=y+dy,x+dx
        exposed=~mask[yy,xx]
        outside[name]=(yy[exposed],xx[exposed])
    return outside


def counts(array, ix, names=None):
    keys,frequency=np.unique(array[ix],return_counts=True)
    return {(names[int(k)] if names is not None else str(k)):int(n) for k,n in zip(keys,frequency,strict=True)}


def flat_faces(faces):
    return tuple(np.concatenate([ix[axis] for ix in faces.values()]) for axis in (0,1))


def patch(block, screened, table_rows, ground, controls, atlas, blends, out):
    by,bx=block
    y,x=by*BP,bx*BP
    pad=24
    top,left=y-pad,x-pad
    bottom,right=y+BP+pad,x+BP+pad
    box=[top,left,bottom,right]
    win=np.s_[top:bottom,left:right]
    rows=np.arange(top,bottom)[:,None]
    cols=np.arange(left,right)[None,:]
    classes=ground['classes'][win]
    named=controls['named'][win]
    dry=ground['dry'][win] & (named==0)
    geo=atlas.bind(rows,cols,land=dry,rift_floor=ground['rift'][win],fjord_district=ground['fjord'][win])['bound_bits']
    island=controls['island'][win]
    rough=controls['rough'][win]
    ranges=controls['ranges'][win]
    country=controls['country'][win]
    raised=controls['raised'][win]
    specific=(geo!=0) | (rough!=0) | (ranges!=0) | (island!=0) | country | raised
    core=(rows>=y)&(rows<y+BP)&(cols>=x)&(cols<x+BP)
    plain=(classes==12)&dry&ground['ledger_land'][win]
    eligible=plain&~specific
    remaining=core&eligible
    assert int((core&plain).sum())==screened['original_eligible_plain_cells']
    assert int(remaining.sum())==screened['remaining_plain_cells']==EXPECTED[block]
    proposal=np.zeros(core.shape,np.uint8)
    for ny in range(by-1,by+2):
        for nx in range(bx-1,bx+2):
            row=table_rows.get((ny,nx),{})
            label=row.get('plain_proposal')
            code=next((i for i in range(1,6) if PLAIN[i]==label),0)
            if (ny,nx) in EXPECTED:
                assert row['class']=='D09' and label=='steeper than the A1 bank (no category)'
                code=6
            area=(rows//BP==ny)&(cols//BP==nx)
            proposal[area&eligible]=code
    current=blends.window(box,dry,geo)
    accepted=current['adjoining_plain_blend']
    assert not (accepted&~eligible).any() and not (remaining&accepted).any()
    context=np.ones(core.shape,np.uint8)
    context[classes==8]=2
    context[np.isin(classes,[4,5,6])]=3
    context[plain]=4
    context[(proposal>=1)&(proposal<=5)]=4+proposal[(proposal>=1)&(proposal<=5)]
    context[proposal==6]=11
    context[accepted]=10
    context[rough!=0]=12
    context[ranges!=0]=13
    context[(geo&1)!=0]=14
    context[(geo&2)!=0]=15
    context[(geo&4)!=0]=16
    context[(geo&8)!=0]=17
    context[country|raised]=18
    context[island!=0]=19
    context[~dry]=0
    context[remaining]=20
    yy,xx=np.nonzero(remaining)
    transform=controls['transform']
    lat,lon=transform.latlon(yy+top,xx+left)
    area=transform.cell_area_km2(lat)
    cy,cx=np.average(yy+top,weights=area),np.average(xx+left,weights=area)
    centroid=[float(v) for v in transform.latlon(cy,cx)]
    faces=adjacent_faces(remaining)
    all_faces=flat_faces(faces)
    partition=counts(classes,all_faces,PARTITION)
    face_counts=counts(context,all_faces,CONTEXT)
    face_details={}
    for i,label in controls['rough_names'].items():
        n=int((rough[all_faces]==i).sum())
        if n:
            face_details[label]=n
    for i,label in controls['range_names'].items():
        n=int((ranges[all_faces]==i).sum())
        if n:
            face_details[label]=n
    for bit,label in BITS.items():
        n=int(((geo[all_faces]&bit)!=0).sum())
        if n:
            face_details[label]=n
    for mask,label in ((island>0,'island'), (country,'named lake country'), (raised,'interior raise'),(~dry,'water')):
        n=int(mask[all_faces].sum())
        if n:
            face_details[label]=n
    assert sum(face_counts.values())==sum(partition.values())==len(all_faces[0])
    ay,ax=all_faces
    groups=Counter()
    for py,px in zip(ay,ax,strict=True):
        k=((top+py)//BP,(left+px)//BP)
        if context[py,px] in range(4,12):
            groups[(int(k[0]),int(k[1]),table_rows.get(k,{}).get('instance'),CONTEXT[context[py,px]])]+=1
    # D-110 weights distinguish accepted geographic use from the proposed form within it.
    weights=current['adjoining_plain_weights'][all_faces]
    contributions={EXPECTED_CODES[str(i+1)]:int(value) for i,value in enumerate(weights.sum(axis=0)) if value}
    components,number=ndimage.label(remaining)
    sizes=np.bincount(components.ravel())[1:]
    component_details=[]
    for label in np.argsort(-sizes)[:8]+1:
        component=components==label
        component_faces=flat_faces(adjacent_faces(component))
        k=np.flatnonzero(component)[0]
        yy0,xx0=map(int,np.unravel_index(k,component.shape))
        component_details.append(dict(cells=int(sizes[label-1]),first_native_yx=[top+yy0,left+xx0],
                                 face_counts=counts(context,component_faces,CONTEXT)))
    file=out/f'b{by}_{bx}.npz'
    np.savez_compressed(file,bbox=np.array(box,np.int32),core=core,remaining=remaining,context=context,
                        rough_id=rough,range_id=ranges,partition_class=classes,geology_bits=geo,
                        plain_code=proposal,named_lake=named,dry=dry,eligible=eligible,
                        lake_country=country,raised=raised,island_id=island,ledger_land=ground['ledger_land'][win],
                        adjoining_plain_weights=current['adjoining_plain_weights'])
    landmarks=nearest_edges(centroid,controls['landmarks'])
    loc=dict(block=list(block),instance=screened['instance'],cells=int(remaining.sum()),file=file.name,
        file_sha256=digest(file),bbox=box,area_km2=round(float(np.sum(area)),1),
        centroid_latlon=[round(v,6) for v in centroid],centroid_native_yx=[round(cy,3),round(cx,3)],
        native_cell_km_yx=[round(float(v),4) for v in transform.step_km(centroid[0])],
        components=int(number),component_sizes=sorted(map(int,sizes),reverse=True),largest_components=component_details,
        boundary_faces=len(ay),exclusive_face_counts=face_counts,partition_face_counts=partition,
        overlapping_feature_faces=face_details,directional_faces={k:counts(context,ix,CONTEXT) for k,ix in faces.items()},
        plain_neighbour_blocks=[dict(block=[y,x],instance=owner,relationship=kind,faces=count)
                                for (y,x,owner,kind),count in sorted(groups.items())],
        adjoining_form_face_weight_units=contributions,
        nearest_mapped_edges=landmarks[:4],nearest_four_lake_shore=next(i for i in landmarks if i['feature'] in {v+' shore' for v in LAKES.values()}),
        nearby_24_cell_context=counts(context,~core,CONTEXT),historical=screened)
    return loc


def run(args):
    native=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=native)
    manifest=verify_inputs()
    table=checked(PC/'current_r1/out/BLOCK_BINDINGS.json',TABLE_SHA)
    screen=checked(PC/'steep_r1/out/STEEP_REVIEW.json',STEEP_SHA)
    assert screen['table_sha256']==TABLE_SHA and screen['remaining_plain_cells']==21591
    screened={(v['block_y'],v['block_x']):v for v in screen['blocks'] if v['remaining_plain_cells']}
    assert {k:v['remaining_plain_cells'] for k,v in screened.items()}==EXPECTED
    sources=Sources(args.root,native)
    rules={r['obligation_id']:r for r in read(REGISTRY)['obligations']}
    rows={(r[0],r[1]):dict(zip(table['columns'],r,strict=True)) for r in table['rows']}
    ground=load_geography(sources)
    controls=named_controls(sources,table,rules,ground)
    atlas=LPGeologyMap.load()
    blend_src=atlas.controls['adjoining_plain_blends']
    blends=PlainBlends.load(args.root,blend_src)
    locations=[patch(k,screened[k],rows,ground,controls,atlas,blends,args.out) for k in sorted(screened)]
    for rel,sha in sources.ids.items():
        assert sha==table['source_sha256'][rel],rel
    return dict(table_sha256=TABLE_SHA,screen_sha256=STEEP_SHA,registry_sha256=manifest['registry_sha256'],
        native_sources=sources.ids,map_sources=atlas.provenance,adjoining_plain_control=blend_src,
        remaining_cells=sum(p['cells'] for p in locations),locations=locations,
        context_legend=dict(enumerate(CONTEXT)),plain_code_legend=PLAIN,partition_classes=dict(enumerate(PARTITION)),
        rough_controls={label:rules[table['rough_regions'][str(i)]]['decision'] for i,label in controls['rough_names'].items()},
        range_controls=table['ranges'],measurement='Undirected cardinal faces to the exterior of each individual reviewed footprint. Each face has one display class, and all underlying feature memberships and partition classes are reported separately. Distances are from the native-area-weighted patch centroid to the closest native edge cell centre of the indexed rough regions, mapped ranges, named islands, detailed fjord/rift and four signed lake footprints, in great-circle km on Cëaroi. Historical block grades and heights do not set new levels or prove a relief operator.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        result=run(args)
        (args.out/'LOCATIONS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
