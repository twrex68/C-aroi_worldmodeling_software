"""Construct the remaining qualified island charts, preserving measured plateau extents and caps."""
import hashlib
import os
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'is35'
sys.path.insert(0,str(SOURCE))
import build as initial
from topography import build,fill_and_route,ease

def surface(native,guide,sy,sx,hy,hx,contract):
    z,code,flow,dry,core,bump,cliff,peaks=build(native,guide,sy,sx,hy,hx,contract)
    # Spread the shoulder through the local relief so narrow, multiple-block
    # islands can retain their ruled cap area while their drainages reach the sea.
    inside=ndimage.distance_transform_edt(core,sampling=(hy,hx)).astype('float32')
    outside=ndimage.distance_transform_edt(~core,sampling=(hy,hx)).astype('float32')
    shore=ndimage.distance_transform_edt(dry,sampling=(hy,hx)).astype('float32')
    cover=float(contract['plateau_cover_target'])
    height=float(contract['plateau_top_proposed_m'])
    cap=float(contract['plateau_class_m'])
    original=z-bump
    strength=float(np.clip((.49-cover)/.14,.20,1.))
    influence=ease((inside-outside+2100.)/2350.)*ease(shore/1350.)*strength
    # Lift a deeply incised shoulder smoothly, leaving active upper valleys and
    # their relief. This compression retains height order within the plateau.
    lift=np.logaddexp(0.,(.835*height-original)/max(8.,.025*height))*(.025*height)
    base=original+influence*.88*lift
    at=.86*cap
    over=np.maximum(0.,base-at)
    base=np.minimum(base,at)+(cap-at)*(1.-np.exp(-over/(cap-at)))
    terrain=np.where(dry,np.maximum(.02,base+bump),0).astype('float32')
    terrain,code,flow=fill_and_route(terrain,dry,hy,hx)
    return terrain,code,flow,dry,core,bump,cliff,peaks

def key():
    files=[Path(__file__),*(SOURCE/n for n in ('build.py','gis.py','topography.py','erosion.py'))]
    return hashlib.sha256(''.join(file_identity(f)['sha256'] for f in files).encode()).hexdigest()[:10]

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    signed=load_json(SOURCE/'catalogue_r1/out/ISLANDS.json')
    assert signed['status']=='PASS' and signed['registry']==declared.record()['registry_sha256']
    skip={r['island'] for r in signed['selected']}
    worklist=[r for r in initial.selected() if r['island']['gazetteer_id'] not in skip]
    tag=key();built=[];start=time.monotonic()
    for row in worklist:
        receipt=initial.basename(tag,row)+'.json'
        if (store/'releases'/receipt).exists():
            mf=load_json(store/'releases'/receipt)
            assert all(file_identity(store/p)==v for p,v in mf['files'].items())
            continue
        if built and (len(built)>=3 or time.monotonic()-start>155):break
        with TemporaryDirectory(dir=args.work) as tmp:
            pub=initial.make(row,store,policy,tr,Path(tmp),tag,surface_builder=surface,constructor_file=Path(__file__))
        built.append(dict(island=row['island']['gazetteer_id'],manifest=pub['manifest'],sha256=pub['sha256']))
    write(args.out/'BUILT.json',dict(status='BUILT',variant=tag,eligible=len(worklist),built=built,
        remaining=sum(not (store/'releases'/(initial.basename(tag,r)+'.json')).is_file() for r in worklist)))

if __name__=='__main__':dispatch(main)
