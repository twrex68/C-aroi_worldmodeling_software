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
    scenarios=[];best=None
    for name,allowed in [
        ('ordinary', (cls==12)&(geology==0)&(named_range==0)&(rough==0)),
        ('ordinary_and_foothills',np.isin(cls,[4,6,12])&(geology==0)&(rough==0)),
        ('ordinary_and_mountain',np.isin(cls,[4,5,6,12])&(geology==0)&(rough==0)),
        ('all_unpainted_classes',(geology==0)),
        ('including_high_plain',(geology==0)|(geology==HIGH_PLAINS)),
        ('including_uplifted_sea_bed',(geology==0)|(geology==HIGH_PLAINS)|(geology==UPLIFT))]:
        valid=(open_ground&allowed)|patch;lab,_=ndimage.label(valid)
        ident=np.unique(lab[patch]);assert len(ident)==1 and ident[0]>0
        domain=lab==ident[0];edge=ndimage.binary_dilation(domain)&~domain
        touching={k:int(np.sum(edge&v)) for k,v in waters.items()}
        blockers={str(int(k)):int(v) for k,v in zip(*np.unique(geology[edge],return_counts=True))}
        scenarios.append(dict(access=name,connected_native=int(domain.sum()),water_contacts=touching,
            edge_geology=blockers,edge_held_terrain=int((edge&used).sum()),edge_river=int((edge&river_guard).sum()),
            edge_registered_level_plain=int((edge&needs_level).sum()),edge_named_catchment=int((edge&protected).sum()),
            edge_classes={str(int(k)):int(v) for k,v in zip(*np.unique(cls[edge],return_counts=True))}))
        if best is None and any(touching.values()):
            stage_name=next(k for k in ('marine','carrand','osul','wuran','saral') if touching[k])
            sea=waters[stage_name];clearance=ndimage.distance_transform_edt(domain,sampling=native_pitch)
            cost=1.+1.5*np.exp(-clearance/5.)+np.where(np.isin(cls,[4,6]),1.9,0.)+np.where(cls==5,8.,0.)+np.where(geology==0,0.,1.8)
            line=course(domain,sea,patch,cost,*native_pitch);y,x=np.unravel_index(line,domain.shape)
            native=np.column_stack((y,x))+BOX[:2];path=args.out/'ROUTE.npz'
            np.savez_compressed(path,native_yx=native,classes=cls[y,x],geology=geology[y,x],range_id=named_range[y,x])
            best=dict(access=name,water=stage_name,route=file_identity(path),end_native=native[-1].tolist(),steps=len(line),
                      classes={str(int(k)):int(v) for k,v in zip(*np.unique(cls[y,x],return_counts=True))},
                      geo={str(int(k)):int(v) for k,v in zip(*np.unique(geology[y,x],return_counts=True))})
    write(args.out/'SURVEY.json',dict(status='PASS',signed_native=len(candidates),bounds=[*candidates.min(axis=0).tolist(),*(candidates.max(axis=0)+1).tolist()],
        source=file_identity(site),signed_mean_plain_m=[float(sourcebase.min()),float(sourcebase.max())],
        signed_class={str(int(k)):int(v) for k,v in zip(*np.unique(source_types,return_counts=True))},
        signed_geology={str(int(k)):int(v) for k,v in zip(*np.unique(geology[patch],return_counts=True))},
        source_stamp_153_m=[float(np.nanmin(summits)),float(np.nanmax(summits))],
        bounded_native_search=BOX.tolist(),scenarios=scenarios,first_routed_contact=best,registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
