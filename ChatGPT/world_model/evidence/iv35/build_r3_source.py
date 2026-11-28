"""Reconstruct qualified island bedrock with a drainage solver that can cut a shallow saddle."""
import hashlib
import importlib.util
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
S=EV/'is35';I=EV/'ir35'
sys.path.insert(0,str(S));sys.path.insert(0,str(I))
import build as original
from world_model.evidence.iv35.through_valley import graded

def isolated(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

# Each constructor keeps its own namespace and uses its original signed landform
# equations. Only the explicitly supplied island spill solver is replaced.
land=isolated('iv35_geologic_surface',S/'topography.py')
land.fill_and_route=graded
plateau=isolated('iv35_plateau_limit',I/'construct.py')
plateau.build=land.build
plateau.fill_and_route=graded
def key():
    paths=[HERE/'through_valley.py',Path(__file__),I/'construct.py',*(S/x for x in ('topography.py','erosion.py','build.py','gis.py'))]
    return hashlib.sha256(''.join(file_identity(p)['sha256'] for p in paths).encode()).hexdigest()[:10]

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    sites={r['island']['gazetteer_id']:r for r in original.selected()}
    ordered=load_json(HERE/'SITES.json')['sites']
    baseline={s['island']:s for s in load_json(S/'catalogue_r1/out/ISLANDS.json')['selected']}
    for report in I.glob('check_r*/out/CHECK.json'):
        for s in load_json(report)['sites']:baseline[s['island']]=s
    tag=key();built=[];remaining=0;started=time.monotonic()
    reports=[load_json(f) for f in HERE.glob('check_r*/out/CHECK.json')]
    tested={r['manifest'] for report in reports if report['variant']==tag for r in report['sites']}
    for code in ordered:
        row=sites[code];old=baseline[code]
        filename=original.basename(tag,row)+'.json'
        path=store/'releases'/filename
        if not path.exists():
            if len(built)>=2 or (built and time.monotonic()-started>145):
                remaining+=1;continue
            with TemporaryDirectory(dir=args.work) as temp:
                original.make(row,store,policy,tr,Path(temp),tag,surface_builder=plateau.surface,constructor_file=HERE/'through_valley.py')
        if filename not in tested:
            built.append(dict(island=code,manifest=filename,identity=file_identity(path),previous=old['manifest']))
    write(args.out/'BUILT.json',dict(status='BUILT',variant=tag,sites=built,remaining=remaining))
if __name__=='__main__':dispatch(main)
