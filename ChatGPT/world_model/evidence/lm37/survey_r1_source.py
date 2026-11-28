"""Bind the 16/25 mountain ruling to its two actual source relief marks and native receivers."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.evidence.ro28.region import sphere, km, source_summits, RANGES, ROUGH
from world_model.lp_district_window import RF, INPUTS
from world_model.lp_river_meanders import TRANSFORM
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from cearoi_native_geom_v1 import NativeTransform


HERE=Path(__file__).resolve().parent
EV=HERE.parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    signed_file=EV/'xp27/patches_r1/out/PATCHES.json'
    signed=RuledTerrainPatches(load_json(signed_file))
    code,mask=signed.blocks[(16,25)]
    declared.require_inside('lp',[1536,2400,1632,2496],root=root)
    original=EV/'hm33/survey_r1/out/16-25.npz'
    index=load_json(original.with_name('SITES.json'))
    record=next(r for r in index['rows'] if r['block']=='16/25')
    assert file_identity(original)==record['sources']
    with np.load(original) as f:
        box=f['bbox'];patch=f['patch'];classes=f['classes'];lake=f['lake'];base=f['base']
        step=f['step_km'];ink=f['stamp_id'];peak=f['source_summit_m']
    np.testing.assert_array_equal(patch[40:136,40:136],mask)
    assert patch.sum()==4944
    declared.require_inside('lp',box.tolist(),root=root)
    tr=NativeTransform.from_json(root/TRANSFORM)
    ac=load_json(root/(RF+'authored_lone_classes_v1.json'))
    tiers=load_json(root/(RF+'lone_tier_thresholds_v1.json'))
    labels,n=ndimage.label(patch)
    yy,xx=np.mgrid[box[0]:box[2],box[1]:box[3]]
    stamped=[]
    for code in (106,110):
        body=(ink==code)&(classes==5)
        q=np.column_stack(np.where(body))+box[:2]
        closest=ndimage.distance_transform_edt(~body,sampling=step)
        contour=ndimage.binary_dilation(body)&~body
        stamped.append(dict(id=code,source_cells=int(body.sum()),height_controls_m=np.unique(peak[body]).tolist(),
            authored=ac['lp'].get(str(code),{}),center_yx=q.mean(axis=0).tolist(),
            center_latlon=list(map(float,tr.latlon(*q.mean(axis=0)))),
            minimum_signed_gap_km=float(closest[patch].min()),
            signed_cells_within_25km=int(np.sum(patch&(closest<25))),
            signed_native_shared_faces=int(np.sum(patch&contour)),
            native_ink_box=[*q.min(axis=0).tolist(),*(q.max(axis=0)+1).tolist()]))
    # Examine possible native routing ground around both marks. Restrict to the authored local classes.
    with np.load(root/INPUTS['partition'][0]) as f:
        cls=f['cls'];lid=f['lake_id']
    water=(cls<=1)&(lid==0)
    cc,_=ndimage.label(water)
    ocean=cc==np.argmax(np.bincount(cc.ravel())[1:])+1
    del cc,water
    patch_global=np.zeros(cls.shape,bool)
    patch_global[box[0]:box[2],box[1]:box[3]]=patch
    available=np.isin(cls,[5,6,7,12])&(lid==0)
    # Original mountain marks are geography. Their authored peak tiers require fresh land relief.
    available|=patch_global
    region,n=ndimage.label(available|ocean)
    reaches=np.unique(region[patch_global])
    marine_labels=np.unique(region[ocean])
    connected=set(reaches)-{0}
    permitted=bool(connected.issubset(set(marine_labels)))
    del region,available
    store=Path(load_json(POLICY)['destination'])
    cat=load_json(store/'restart/whole-LP/catalog-c83b7fb8984c/BUILD.json')
    import csv
    with (store/cat['land_coverage_table']).open(encoding='utf-8',newline='') as file:
        previous={r['block']:r for r in csv.DictReader(file)}
    rows=[dict(component=int(i),cells=int(np.sum(labels==i)),
        box=[*(np.argwhere(labels==i).min(axis=0)+box[:2]).tolist(),
             *(np.argwhere(labels==i).max(axis=0)+1+box[:2]).tolist()]) for i in range(1,int(labels.max())+1)]
    write(args.out/'SURVEY.json',dict(status='PASS',registry=declared.record()['registry_sha256'],
        signed_file=file_identity(signed_file),source=file_identity(original),block='16/25',box=box.tolist(),
        signed_native_cells=int(patch.sum()),form='lone mountain',components=rows,source_stamps=stamped,
        existing_local_dry_samples=int(previous['16/25']['distinct_50m_dry_samples']),
        ordinary_mountain_hill_ground_can_reach_native_ocean=permitted,
        native_source_classes=record['neighbour_class'],prior_record=record,
        control_semantics='Keep original mountain positions and specific tiers. D-111 replaces the former plain classification on all signed cells, including the75-cell pocket. Numerical summits are rebuilt above their surrounding land under R100-5.'))


if __name__=='__main__':dispatch(main)
