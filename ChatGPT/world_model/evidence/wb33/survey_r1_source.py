"""Recover actual ownership along the northeastern river and the native datum at its banks."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import BASE,NET,POLICY,dispatch,prior,write

HERE=Path(__file__).resolve().parent
EV=HERE.parent
BOX=(2267,6639,2380,7143)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    declared.require_inside('lp',BOX,root=root)
    store=Path(load_json(POLICY)['destination'])
    part=root/INPUTS['partition'][0]
    assert file_identity(part)['sha256']==INPUTS['partition'][1]
    cls=grid_window(part,'cls',BOX);lake=grid_window(part,'lake_id',BOX)
    signed,provenance=AcceptedPlains().window(BOX)
    ordinary=signed['accepted_level_plain'];assert np.all(cls[ordinary]==12)
    with np.load(prior(store,'24-74-absolute-water-001',NET)) as f:
        river=np.zeros(cls.shape,bool)
        river[tuple((f['native_yx']-BOX[:2]).T)]=True
    with np.load(prior(store,'24-74-absolute-water-001',BASE)) as f:
        oy,ox=f['native_bbox_yx'][:2]
        datum=f['regional_ground_m'][BOX[0]-oy:BOX[2]-oy,BOX[1]-ox:BOX[3]-ox]
    occupied=np.zeros(cls.shape,bool)
    old=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in old['existing']]+[r['native_bbox'] for r in old['tiles']]
    boxes.extend((load_json(EV/'ba28/plan_r2/out/FRAME.json')['box'],[2348,7123,2358,7132]))
    boxes+= [r['owner'] for r in load_json(EV/'la33/survey_r1/out/CONTACTS.json')['contacts']]
    owners=set()
    source_releases=[]
    for p in sorted((store/'releases').glob('*.json')):
        if not p.name.startswith(('coastal-plain-frontage-','coastal-plain-inland-','coastal-catchments-','inland-plain-42-19-')):
            continue
        rel=load_json(p);cat=rel['summary']['catalog']
        assert file_identity(store/cat)==rel['files'][cat]
        for unit in load_json(store/cat):
            boxes.append(unit['native_bbox'])
        source_releases.append(p.name)
    for a,b,c,d in boxes:
        y,x=max(BOX[0],a),max(BOX[1],b)
        yy,xx=min(BOX[2],c),min(BOX[3],d)
        if y<yy and x<xx:
            occupied[y-BOX[0]:yy-BOX[0],x-BOX[1]:xx-BOX[1]]=True
            owners.add((a,b,c,d))
    wet=cls<4
    nearest=ndimage.distance_transform_edt(wet,sampling=(2246,1356),return_distances=False,return_indices=True)
    # Newly exposed margins inside a source river pixel inherit the immediately
    # adjoining dry-side terrain classification. Named lakes retain their own shores.
    adjacent_owner=ordinary[tuple(nearest)]
    potential=(ordinary|(river&adjacent_owner)) & (lake==0) & ~occupied
    bypass=ndimage.maximum_filter((wet&~river).astype('u1'),size=3)>0
    eligible=potential & ~bypass
    valid_ground=ordinary & np.isfinite(datum)
    nearest=ndimage.distance_transform_edt(~valid_ground,sampling=(2246,1356),return_distances=False,return_indices=True)
    extended=datum[tuple(nearest)]
    near=ndimage.binary_dilation(river,structure=np.ones((3,3)))
    np.savez_compressed(args.out/'NATIVE.npz',box=BOX,eligible=eligible,datum_m=extended,
                        original_ground_m=datum,river=river,existing=occupied,accepted=ordinary)
    write(args.out/'SURVEY.json',dict(status='PASS',bbox=BOX,eligible_native_within_one_cell=int((eligible&near).sum()),
         reserved_existing_near_river=int((occupied&near).sum()),other_water_contact_native=int((potential&near&bypass).sum()),
         existing_boxes=sorted(owners),number_catalogues=len(source_releases),native_inputs=file_identity(args.out/'NATIVE.npz'),
         dry_binding=provenance,prior_water_release='northeastern-lake-to-existing-estuary-50m-v1',
         registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
