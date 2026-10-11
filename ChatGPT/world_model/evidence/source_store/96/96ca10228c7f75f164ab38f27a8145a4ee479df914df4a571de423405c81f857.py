"""Fresh class-12 plain eligibility over the complete Carrand source area.

This evaluates feature ownership, not heights. Class-7 pass release cannot
change class-12 eligibility and remains outside this product's authority.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_area_ownership_v3.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items()};checks=[];area=docs['components'];box=area['bbox'];raw=families.payload(area)
    c=raw['cls'];lk=raw['lake_id'];prot=raw['source_protect'];shape=c.shape;free=~prot&~np.isin(c,(0,1,2,3,4,5))&(lk==0)
    checks.append(dict(check='same_native_membership_extent',passed=docs['membership']['bbox']==box and docs['holes']['bbox']==box))
    args=docs['args']['sheets']['lp']['stageC']['args'];checks.append(dict(check='actual_source_flags',passed=all(s in args for s in ['--lone-uplands','--island-uplands','--island-contract','--island-contract-lake-islands','--island-contract-keep-fjord']) and '--canyons' not in args))
    kind=np.zeros(shape,np.uint8);fj=(raw['fjord_district']>0)&free&np.isin(c,(6,8,9,11,12));kind[fj]=1;del fj
    p=ROOT/docs['membership']['payload']['path']
    if file_identity(p)['sha256']!=docs['membership']['payload']['sha256']:raise ValueError('Membership payload changed')
    with np.load(p,allow_pickle=False) as f:ac=f['accepted_cluster']
    lc=ac&free&np.isin(c,(6,8,9,12))&(kind==0);kind[lc]=2;del lc,ac
    # Every relevant non-mainland body is complete inside this area. Contract
    # lake islands are excluded from the seeded legacy/plain-kept pool.
    inv={r['body']:r for r in docs['inventory']['islands'] if r['sheet']=='lp'};islands=[];contract=[]
    for r in area['components']['inventory_land']['records']:
        bb=r['bbox']
        if not (bb[0]<box[1] and bb[1]>box[0] and bb[2]<box[3] and bb[3]>box[2]) or r['label']==8:continue
        if r['px']<3:continue
        if not (box[0]+3<=bb[0] and bb[1]<=box[1]-3 and box[2]+3<=bb[2] and bb[3]<=box[3]-3):raise ValueError('Partial island needs full support')
        q=inv.get(r['label']);match=q is not None and q['px']==r['px'] and q['bbox_yxyx']==[bb[0],bb[2],bb[1],bb[3]] and np.linalg.norm(np.array(r['centroid_yx'])-q['centroid_yx'])<=1
        if not match:raise ValueError('Island needs inventory fallback matching')
        sl=(slice(bb[0]-box[0]-3,bb[1]-box[0]+3),slice(bb[2]-box[2]-3,bb[3]-box[2]+3));mask=raw['inventory_land_label'][sl]==r['label'];ring=ndi.binary_dilation(mask,np.ones((3,3),bool),2)&~mask&(raw['inventory_land_label'][sl]==0)
        lake=((lk[sl][ring]>0)|(c[sl][ring]==2));share=float(lake.mean()) if lake.size else 0.
        if q['eligible'] and not share>.5:raise ValueError('Relevant contract island may enter seeded plain-kept selection')
        if q['eligible']:contract.append((r,sl,mask))
        islands.append(dict(body=r['label'],cells=r['px'],eligible=bool(q['eligible']),ring_lake_share=share,exact_inventory_match=bool(match)))
    eligible_ids={r['label'] for r,sl,m in contract};legacy_rows=[]
    for r in area['components']['legacy_land']['records']:
        bb=r['bbox']
        if r['label']==8 or r['px']<12 or not (bb[0]<box[1] and bb[1]>box[0] and bb[2]<box[3] and bb[3]>box[2]):continue
        sl=(slice(bb[0]-box[0],bb[1]-box[0]),slice(bb[2]-box[2],bb[3]-box[2]));mask=raw['legacy_land_label'][sl]==r['label'];ids=np.unique(raw['inventory_land_label'][sl][mask]);ids=ids[ids>0]
        skipped=all(int(i) in eligible_ids for i in ids) and len(ids)>0
        checks.append(dict(check='legacy_body_'+str(r['label'])+'_contract_owns',passed=skipped));legacy_rows.append(dict(body=r['label'],inventory_bodies=ids.tolist(),skipped=skipped))
    if not all(ch['passed'] for ch in checks):raise ValueError('Island applicability proof failed')
    # Regions can replace type 0 or 2. A threshold union is sufficient for
    # classification, since competing regions all produce type 2.
    regional=np.zeros(shape,bool)
    for k in cfg['region_inputs']:
        r=docs[k];bb=r['region']['native_bbox'];lo=[max(box[0],bb[0]),min(box[1],bb[1]),max(box[2],bb[2]),min(box[3],bb[3])]
        if lo[0]>=lo[1] or lo[2]>=lo[3]:continue
        p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Region payload changed')
        values=reader.member_crops(p,'m',[[lo[0]-bb[0],lo[1]-bb[0],lo[2]-bb[2],lo[3]-bb[2]]])[0]
        regional[lo[0]-box[0]:lo[1]-box[0],lo[2]-box[2]:lo[3]-box[2]]|=values>.01
    regional &= free&np.isin(c,(6,8,9,12))&np.isin(kind,(0,2));kind[regional]=2
    for r,sl,mask in contract:
        cells=mask&free[sl]&np.isin(c[sl],(6,8,9,11,12))&~regional[sl]&(kind[sl]!=1)
        if int(cells.sum())>=3:kind[sl][cells]=3
        next(x for x in islands if x['body']==r['label'])['new_contract_cells']=int(cells.sum()) if int(cells.sum())>=3 else 0
    del free,regional
    p=ROOT/docs['holes']['payload']['path']
    if file_identity(p)['sha256']!=docs['holes']['payload']['sha256']:raise ValueError('Hole payload changed')
    with np.load(p,allow_pickle=False) as f:hole=f['hole_enclosed']
    extra=((c==11)|hole)&~prot&(lk==0);extra|=kind>0;feature=extra|np.isin(c,(4,5,6));plain=(c==12)&(lk==0)&~feature
    # Protection remains in the raw payload. The accepted carry raises a
    # protected class-12 datum too; it does not turn an authored feature plain.
    for win in docs['pilot']['windows']:
        b=win['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]));old=families.payload(win)
        expected=old['lem_extra_before_final_blend']|np.isin(c[sl],(4,5,6));checks.append(dict(check=win['id']+'_fresh_pilot_ownership_exact',passed=np.array_equal(kind[sl],old['upl_type_before_final_blend']) and np.array_equal(feature[sl],expected)))
    path=report.with_name('CARRAND_AREA_OWNERSHIP_v3.npz')
    with path.open('xb') as f:np.savez_compressed(f,upl_type_before_pass_cols=kind,generated_feature_except_pass_cols=feature,class12_plain_candidate=plain,native_bbox=np.asarray(box,np.int32))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_AREA_OWNERSHIP_v3.json');write_new_json(out,dict(inputs=cfg['inputs'],bbox=box,checks=checks,islands=islands,legacy_islands=legacy_rows,
        class12_generated_feature_cells=int(((c==12)&feature).sum()),class12_plain_candidate_cells=int(plain.sum()),upland_cells=int((kind>0).sum()),payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),
        class12_feature_ownership_complete=True,pass_cols_complete=False,accepted_water_and_outlet_patch_applied=False,fresh_plain_calibration_complete=False,fresh_stage_c_complete=False,
        scope='Fresh class-12 feature/plain eligibility on the whole Carrand area, before accepted individual wet masks/outlet patch. Class-7 pass release is intentionally excluded and cannot change this class-12 decision. Region identities/heights remain in their separate complete products.'))
    write_new_json(report,dict(passed=all(ch['passed'] for ch in checks),checks=checks,ownership=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),Path(reader.__file__))))
