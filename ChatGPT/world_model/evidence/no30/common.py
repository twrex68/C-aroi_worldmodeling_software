"""Source identities, chart registration and tracked output for the north mouth of R13."""
import argparse,os,json,sys,traceback,importlib.util
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent;EV=HERE.parent
POLICY=EV/'rg28/EXTERNAL_RETENTION.json'
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
AREA=[0,4750,1950,8120]
ALONG=np.arange(22000.,53501.,250.)
ACROSS=np.arange(-8000.,31001.,250.)
def save(p,obj):p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,file);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def cli(fn):
    p=argparse.ArgumentParser()
    for n in ('root','work','out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:fn(a.work,a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
def inputs():
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',AREA,root=data)
    store=Path(load_json(POLICY)['destination']);tf=NativeTransform.from_json(data/FRAME)
    inner=load_json(store/'releases/r13-revised-shore-and-trough-1.json')
    upper=load_json(store/'releases/r13-b19-shore-flanks-v1.json')
    options=load_json(store/'releases/r13-outer-water-options-v1.json')
    for doc in (inner,upper,options):
        for p,i in doc['files'].items():assert file_identity(store/p)==i
    meta=load_json(store/inner['summary']['products']['restart'])
    opts=load_json(store/options['summary']['index'])
    flanks=load_json(store/upper['summary']['index'])['mouths']['1']
    with np.load(store/meta['products']['shelf']) as z:
        src={k:z[k] for k in z.files}
    with np.load(store/flanks['product']) as z:
        fbed=z['bed_m'];sh=np.where(np.isfinite(fbed),fbed,src['bed_m'])
    assert not np.any(np.isfinite(fbed)&np.isfinite(src['bed_m'])) and src['along_m'][-1]==22500
    return data,store,tf,meta,src,sh,opts,flanks
def yx(meta,along,across):
    return np.stack(np.broadcast_arrays(along,across),axis=-1)@np.linalg.inv(meta['native_to_along_across_m'])+np.array(meta['face_native_yx'])
