"""Locate the signed central double canyon and the LP districts touching its banks."""
import csv
import os
import sys
from pathlib import Path

import numpy as np
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_waterway import load_course
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
WHOLE = [0,0,7572,8192]
BASE = 'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'
MANIFEST = 'ChatGPT/world_model/profiles/carrand_saral_terrain_v17.json'


def controls(data):
    course = load_course(data)
    oldtools = data/'ChatGPT/model_update_review_20261009/tools'
    sys.path.insert(0,str(oldtools))
    from saral_width_revision_reader_v1 import SaralWidthRevision
    from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
    manifest = EV.parents[2]/MANIFEST
    record = load_json(manifest)
    for key in ('width_consumer','bank_consumer','valley_grade_reader','reader'):
        row=record[key]
        assert file_identity(data/row['path'])['sha256']==row['sha256']
    prior = SaralSystemTerrain(manifest)
    model = prior.saral
    return course, model, prior


def main(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    course, model, prior = controls(data)
    store = Path(load_json(POLICY)['destination'])
    log = load_json(store/BASE)
    with (store/log['land_coverage_table']).open(encoding='utf-8') as f:
        old_counts = {row['block']:int(row['distinct_50m_dry_samples']) for row in csv.DictReader(f)}
    amend=load_json(EV.parent/'profiles/saral_bank_amendment_v1.json')['amendment']
    chain=course.chainage_m/1000
    use=(chain>=755)&(chain<=950)
    p=course.native_yx[use]
    box=np.r_[np.floor(p.min(axis=0)-24).astype(int),np.ceil(p.max(axis=0)+24).astype(int)]
    top,left,bot,right=map(int,box)
    declared.require_inside('lp',box.tolist(),root=data)
    y,x=np.mgrid[top:bot,left:right]
    flat=np.column_stack((y.ravel(),x.ravel()))
    z={}; fields=[]
    for start in range(0,len(flat),2048):
        sample=flat[start:start+2048]
        val=prior.sample_native(*sample.T)
        v=model.sample_native(*sample.T)
        if not fields:fields=list(val)
        i=v['segment'];fraction=v['fraction']
        sta=chain[i]+fraction*(chain[i+1]-chain[i])
        selected=(sta>=755)&(sta<=950)&(v['distance_km']<=24)
        for key,values in {**val,'sta':sta,'dist':v['distance_km'],'selected':selected,'p':sample,
                           'centre_water_m':v['centre_water_m']}.items():
            z.setdefault(key,[]).append(values)
    joined={k:np.concatenate(a) for k,a in z.items()}
    selected=joined['selected']
    points=joined['p'][selected].astype(int)
    blocks=sorted({f'{y//96}/{x//96}' for y,x in points})
    classes=grid_window(data/INPUTS['partition'][0],'cls',box.tolist())
    feature=joined['feature_id'][selected];kinds=joined['kind'][selected]
    bsummary={}
    for k in ('bank_target_m','minimum_land_m','valley_grade_target_m','regional_land_m','bank_fit_m','regional_support_m','solid_m'):
        if k not in joined:continue
        q=joined[k][selected];q=q[np.isfinite(q)]
        bsummary[k]=[len(q),*np.round(np.percentile(q,[0,50,100]),3).tolist()] if len(q) else []
    bank_fields=list(model.banks)
    ids=np.flatnonzero(use)
    station=ids[len(ids)//2]
    vec={k:np.round(np.asarray(model.banks[k][station],dtype=float),3).tolist() for k in ['left_distance_from_shore_km',
                  'right_distance_from_shore_km','left_height_above_water_m','right_height_above_water_m']}
    row=dict(status='PASS',registry=declared.record()['registry_sha256'],amendment=amend,
             bbox=box.tolist(),blocks={k:old_counts.get(k,0) for k in blocks},native_selected=len(points),
             source_fields=fields,legacy_counts=bsummary,source_kind_counts=dict(zip(map(str,np.unique(kinds)),map(int,np.unique(kinds,return_counts=True)[1]))),
             source_feature_counts=dict(zip(map(str,np.unique(feature)),map(int,np.unique(feature,return_counts=True)[1]))),
             partition_counts=dict(zip(map(str,np.unique(classes.ravel()[selected])),map(int,np.unique(classes.ravel()[selected],return_counts=True)[1]))),
             middle_position=course.native_yx[station].tolist(),middle_station_km=float(chain[station]),middle_shape=vec,
             selected_width_km=np.percentile(course.width_m[use]/1000,[0,50,100]).tolist(),
             bank_keys=bank_fields,old_manifest=file_identity(EV.parents[2]/MANIFEST))
    write(args.out/'SURVEY.json',row)
    np.savez_compressed(args.out/'SUPPORT.npz',**{k:a.reshape(y.shape) for k,a in joined.items() if k!='p'},bbox=box)


if __name__=='__main__':
    dispatch(main)
