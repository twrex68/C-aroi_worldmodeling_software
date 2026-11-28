"""Locate the signed 22/53 hills and physically test the class crossings to actual native water."""
import csv,os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hd35.survey import leaves,course
from world_model.evidence.ro28.region import RANGES,ROUGH
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_district_window import INPUTS,rift_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_mega_rivers import REFERENCE,native_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import LPGeologyMap,checked_sha,UPLIFT,HIGH_PLAINS,FJORD,RIFT
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
BOX=np.array([1220,4310,3020,5950])
def paint(m,box):
    y,x,b,c=np.asarray(box)-np.tile(BOX[:2],2)
    lo=np.maximum([y,x],0);end=np.minimum([b,c],m.shape)
    if (end>lo).all():m[lo[0]:end[0],lo[1]:end[1]]=True

def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);sl=np.s_[BOX[0]:BOX[2],BOX[1]:BOX[3]]
    site=EV/'hm33/survey_r1/out/22-53.npz'
    assert file_identity(site)['sha256']=='1e75a24cd4e45658c8f2ffafd8e79dbcef429d680b96d3fce1a93620d07403f0'
    with np.load(site) as f:
        candidates=np.argwhere(f['patch'])+f['bbox'][:2];sourcebox=f['bbox']
        sourcebase=f['base'][f['patch']];summits=f['source_summit_m'][f['stamp_id']==153];source_types=f['classes'][f['patch']]
        assert not np.any((f['protected_basin']|f['previous'])&f['patch'])
    declared.require_inside('lp',BOX.tolist(),root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    partition=root/INPUTS['partition'][0];checked_sha(partition,INPUTS['partition'][1])
    with np.load(partition) as f:source=f['cls'];lakes=f['lake_id'][sl].copy();water_source=(source<=1)&(f['lake_id']==0);cls=source[sl].copy()
    gl,_=ndimage.label(water_source);ocean=(gl[sl]==np.bincount(gl.ravel())[1:].argmax()+1)
    del source,water_source,gl
    with np.load(root/RANGES) as f:named_range=f['range_id'][sl].copy()
    with np.load(root/ROUGH) as f:rough=f['region_id'][sl].copy()
    yy,xx=np.ogrid[BOX[0]:BOX[2],BOX[1]:BOX[3]]
    geology=LPGeologyMap.load().sample(yy,xx)
    floorpath=root/INPUTS['rift_floor'][0];checked_sha(floorpath,INPUTS['rift_floor'][1])
    rift=rift_window(floorpath,BOX.tolist());level,_=AcceptedPlains().window(BOX.tolist())
    needs_level=level['accepted_level_plain'].astype(bool)
    patch=np.zeros(cls.shape,bool);patch[tuple((candidates-BOX[:2]).T)]=True
    # Existing dry land is excluded at full block scale to cover fractional historical chart edges.
    used=np.zeros_like(patch)
    old=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/old['land_coverage_table']).open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f):
            if int(row['distinct_50m_dry_samples']):
                a,b=map(int,row['block'].split('/'));paint(used,[96*a,96*b,96*(a+1),96*(b+1)])
    for release,col in [('le34/regional_r1/out/EASTERN.json','dry_samples_by_block'),('ec35/verify_r5/out/VERIFIED.json','complete'),
                          ('hh35/verify_r5/out/CHECK.json','contributing_dry_by_block'),('hd35/verify_r2/out/CHECK.json','contributing_dry_by_block'),
                          ('nr34/maskcheck_r1/out/CHECK.json','physical_blocks'),('wr35/verify_r4/out/CHECK.json','blocks'),('mr35/verify_r3/out/CHECK.json','blocks')]:
        report=load_json(EV/release)
        item=report.get(col,{})
        if col=='complete':item={v['block'] for v in item.values()}
        for block in item:
            a,b=map(int,block.split('/'));paint(used,[96*a,96*b,96*(a+1),96*(b+1)])
    assert not np.any(used&patch),'A previous block intersects the signed area; compare actual occupied footprints'
    protected=np.zeros_like(used);sources={}
    for row in load_json(EV.parent/'obligations/REGISTRY.json')['obligations']:
        if row['status']!='CURRENT' or not row['obligation_id'].startswith(('OBL-R127-1-P','OBL-R127-1-L','OBL-R128-1-L')):continue
        for loc in leaves(row['locator']):
            if loc['type']=='bbox':paint(protected,loc['yxyx'])
            if loc['type']=='npz_label':sources.setdefault((loc['path'],loc['key']),set()).update(loc['values'])
    for (name,key),labels in sources.items():
        with np.load(root/name) as f:protected|=np.isin(f[key][sl],list(labels))
    mega=native_window(HERE.parents[3],REFERENCE,BOX.tolist())[0]['mega_river_guide']!=0
    river_guard=ndimage.binary_dilation(mega,iterations=4)
    open_ground=(cls>=4)&(lakes==0)&~used&~rift&~protected&~river_guard&~needs_level
    finite_water=ocean&(geology!=FJORD)
    named=load_json(EV/'bn26/probe_r2/out/GEOMETRY.json')['source_records']
    waters={'marine':finite_water}
    for name in ['carrand','osul','wuran','saral']:
        row=named[name];checked_sha(root/row['path'],row['sha256'])
        with np.load(root/row['path']) as f:q=np.column_stack((f['cell_y'],f['cell_x']))+row['origin_yx']-BOX[:2]
        valid=((q>=0)&(q<cls.shape)).all(axis=1);lake=np.zeros_like(patch);lake[tuple(q[valid].T)]=True
        waters[name]=lake
    native_pitch=tr.mean_step_km(float(tr.latlon(*candidates.mean(axis=0))[0]))
    historical=load_json(HERE/'origins_r1/out/ORIGINS.json')['historical_sink_counts']
    assert len(historical)==1 and historical[0]['starts']==len(candidates)
    terminal=historical[0]['yx'];Y,X=np.indices(cls.shape)
    dy=Y+BOX[0]-terminal[0];dx=X+BOX[1]-terminal[1]
    water=ocean&(np.hypot(dy*native_pitch[0],dx*native_pitch[1])<=65.)
    assert water.any()
    land=(cls>=4)&(lakes==0)&~rift
    environments=((geology==0)|(geology==FJORD))
    obstacle=used|river_guard|protected|needs_level
    scenarios=[];best=None
    for name,trial,diagnostic in [
       ('ordinary and unpainted slopes',land&np.isin(cls,[4,5,6,12])&(geology==0)&~obstacle,False),
       ('ordinary and mapped fjord ground',land&np.isin(cls,[4,6,12])&environments&~obstacle,False),
       ('mountains and fjord country',land&environments&~obstacle,False),
       ('potential contact at a previously constructed parcel',land&environments&~(river_guard|protected|needs_level),True),
       ('potential contact at a graded river',land&environments&~(used|protected|needs_level),True),
       ('potential contact at a registered level plain',land&environments&~(used|river_guard|protected),True),
       ('potential contact at a signed basin',land&environments&~(used|river_guard|needs_level),True),
       ('entire class and basin audit',land,True)]:
        valid=trial|patch;labels,_=ndimage.label(valid)
        owned=labels[tuple((candidates-BOX[:2]).T)]
        assert owned.min()>0 and np.ptp(owned)==0
        domain=labels==owned[0];edge=ndimage.binary_dilation(domain)&~domain
        report=dict(access=name,diagnostic=diagnostic,possible_terminal_native=int((water&edge).sum()),component=int(domain.sum()),
               edge_megariver=int(np.sum(river_guard&edge)),edge_held=int(np.sum(used&edge)),edge_protected_basin=int(np.sum(protected&edge)))
        if (water&edge).any() and (best is None or (name=='entire class and basin audit' and best['diagnostic'])):
            clear=ndimage.distance_transform_edt(domain,sampling=native_pitch)
            cost=(1.+2.7*np.exp(-clear/10.)+3.2*np.isin(cls,[4,6])+20.*(cls==5)+
                4.5*(named_range!=0)+1.5*(geology==FJORD)+2.*~np.isin(cls,[4,5,6,12]))
            line=course(domain,water,patch,cost,*native_pitch);ys,xs=np.unravel_index(line,domain.shape)
            cohort=(ys,xs);path=np.column_stack((ys,xs))+BOX[:2]
            report['path_box']=[*path.min(axis=0).tolist(),*(path.max(axis=0)+1).tolist()]
            report['source_class_counts']={str(int(k)):int(v) for k,v in zip(*np.unique(cls[cohort],return_counts=True))}
            report['geology_counts']={str(int(k)):int(v) for k,v in zip(*np.unique(geology[cohort],return_counts=True))}
            report['route_contacts']=dict(prior=int(used[cohort].sum()),basin=int(protected[cohort].sum()),river=int(river_guard[cohort].sum()),
                                     level=int(needs_level[cohort].sum()),named_range=int((named_range[cohort]>0).sum()),rough=int((rough[cohort]>0).sum()))
            if best is None:
                track=np.zeros_like(patch);track[ys[:-1],xs[:-1]]=True
                dist=ndimage.distance_transform_edt(~track,sampling=native_pitch)
                outskirts=ndimage.distance_transform_edt(~patch,sampling=native_pitch)
                dry=domain&((dist<4.5)|(outskirts<4.1));sea=water&ndimage.binary_dilation(dry)
                active=dry|sea
                lo=np.argwhere(active).min(axis=0)-3;hi=np.argwhere(active).max(axis=0)+4;sub=np.s_[lo[0]:hi[0],lo[1]:hi[1]]
                info=args.out/'NORTH.npz'
                np.savez_compressed(info,bbox=np.r_[lo+BOX[:2],hi+BOX[:2]],dry=dry[sub],marine=sea[sub],signed=patch[sub],
                     classes=cls[sub],lake=lakes[sub],geology=geology[sub],ranges=named_range[sub],rough=rough[sub],
                     occupied=used[sub],protected=protected[sub],river_guard=river_guard[sub],level=needs_level[sub],
                     outer_distance=outskirts[sub].astype('float32'),course=path,step_km=native_pitch)
                best=dict(access=name,diagnostic=diagnostic,route=file_identity(info),native_steps=len(line),
                     signed=int(patch.sum()),adjoining=int((dry&~patch).sum()),marine=int(sea.sum()),marine_end=path[-1].tolist(),**report['route_contacts'])
        scenarios.append(report)
    write(args.out/'NORTH.json',dict(status='PASS',checked_historical_outlet=terminal,actual_marine_centers_within_65km=int(water.sum()),
          candidates=scenarios,selected_first=best,registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
