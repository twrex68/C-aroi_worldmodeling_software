"""Locate two-ended lateral connections from a retained R13 trough rim to a drawn shore."""
import argparse
import os
import sys
import traceback
from pathlib import Path
import json

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from world_model.lp_production_store import publish

HERE=Path(__file__).resolve().parent
POLICY=HERE.parent/'rg28/EXTERNAL_RETENTION.json'
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
sys.path.insert(0,str(HERE.parent/'fr28'))
from locate import NATIVE, signed, water_image


def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def dispatch(fn):
    p=argparse.ArgumentParser()
    for key in ('root','out','work'):
        p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=True)
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        fn(a)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise


def inputs():
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,4750,1950,8120],root=data)
    store=Path(load_json(POLICY)['destination'])
    with np.load(data/NATIVE) as src:
        cls=src['cls']
        lakes=src['lake_id']
    art=store/'restart/fjords/r13-shoreline-sources/REVISED.png'
    reg=load_json(store/'restart/fjords/r13-shoreline-sources/REGISTRATION.json')
    assert file_identity(art)['sha256']==reg['revised']['sha256']
    return store,cls,lakes,signed(water_image(art)[0]),reg


def source_grid(store,cls,lakes,image,reg,body):
    import importlib.util
    path=HERE.parent/'of28/build.py'
    spec=importlib.util.spec_from_file_location('of28_b19',path)
    orig=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orig)
    manifest=load_json(store/f'releases/r13-revised-shore-and-trough-{body}.json')
    for rel,expected in manifest['files'].items():
        assert file_identity(store/rel)==expected
    d=load_json(store/manifest['summary']['products']['restart'])
    with np.load(store/d['products']['shelf']) as g:
        s={k:g[k] for k in g.files}
    with np.load(store/d['products']['mouth']) as g:
        mouth={k:g[k] for k in g.files}
    face=np.asarray(d['face_native_yx'])
    mat=np.asarray(d['native_to_along_across_m'])
    transverse=np.arange(s['across_m'][0],s['across_m'][-1]+1,50)
    along=np.arange(s['along_m'][0],s['along_m'][-1]+1,50)
    ll,aa=np.meshgrid(along,transverse)
    pos=np.stack((ll,aa),axis=-1)@np.linalg.inv(mat)+face
    iy,ix=np.floor(pos+.5).astype(np.int32).transpose(2,0,1)
    origin=np.floor(face-[130,200]).astype(int)
    y0,x0=origin
    local=(y0,x0,signed(cls[y0:y0+261,x0:x0+401]<=1))
    bounds=np.asarray(d['circled_region_native_yxyx'])
    y,x=pos.transpose(2,0,1)
    wet=orig.coastline(y,x,cls,local,image,reg['revised'],bounds)
    np.testing.assert_array_equal(wet[::5,::5],s['wet'])
    assert not np.any(wet&(lakes[iy,ix]!=0))
    shore=ndimage.distance_transform_edt(np.pad(wet,3,constant_values=True))[3:-3,3:-3]*50.-25.
    np.testing.assert_allclose(s['shore_distance_m'],shore[::5,::5],rtol=0,atol=.002)
    # The full D-120 rectangle is protected in the current fjord atlas. Leave
    # a full native cell inside it around any new patch, including subcell edges.
    protected=(y>=bounds[0]+1)&(y<=bounds[2]-1)&(x>=bounds[1]+1)&(x<=bounds[3]-1)
    return s,mouth,d,wet,shore,protected


def find_sections(s,d,wet,protected,minimum_along=0):
    trough=s['has_valley_bed']
    width=d['engineering']['valley_reference_width_m']
    shoulder_span=.6*width/2.
    eligible=[]
    census={'outside_longitudinal_extent':0, 'open_chart_boundary':0,'more_than_source_shoulder_span':0,
            'unprotected_footprint':0,'within_one_old_sample':0,'bounded':0,'no_trough':0}
    for j,along in enumerate(s['along_m']):
        if along<minimum_along:
            census['outside_longitudinal_extent']+=1
            continue
        water=wet[:,j*5]
        old=np.flatnonzero(trough[:,j])
        if not len(old):
            census['no_trough']+=1
            continue
        for sign,first in ((-1,int(old[0])),(1,int(old[-1]))):
            anchor=first*5
            rr=np.arange(anchor,len(water) if sign>0 else -1,sign)
            dry=np.flatnonzero(~water[rr])
            if not len(dry):
                census['open_chart_boundary']+=1
                continue
            coast=int(rr[dry[0]])
            stop_m=(abs(coast-anchor)-.5)*50.
            interiors=rr[1:dry[0]]
            coarse=interiors[interiors%5==0]//5
            if not len(coarse):
                census['within_one_old_sample']+=1
                continue
            if stop_m>shoulder_span:
                census['more_than_source_shoulder_span']+=1
                continue
            if not protected[rr[:dry[0]+1],j*5].all():
                census['unprotected_footprint']+=1
                continue
            assert not trough[coarse,j].any() and np.isfinite(s['bed_m'][first,j])
            item=dict(column=j,along_m=int(along),sign=sign,rim_row=first,first_dry_row_50m=coast,
                      shore_distance_from_rim_m=stop_m,new_rows=coarse.tolist())
            eligible.append(item)
            census['bounded']+=1
    return eligible,census


def main(args):
    store,cls,lakes,image,reg=inputs()
    rows=[]
    for body in (1,2):
        s,m,d,wet,shore,protected=source_grid(store,cls,lakes,image,reg,body)
        listed,census=find_sections(s,d,wet,protected)
        rows.append(dict(body=body,census=census,sections=listed,eligible_positions=sum(len(v['new_rows']) for v in listed),
                         source_offshore_extent_m=int(s['along_m'][-1]),source_width_m=d['engineering']['valley_reference_width_m'],
                         dry_land_boundary_on_registered_wet_mask=True))
    save(args.out/'SURVEY.json',dict(registry=declared.record()['registry_sha256'],surveys=rows))


if __name__=='__main__':
    dispatch(main)
