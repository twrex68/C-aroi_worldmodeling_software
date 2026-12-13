"""Repair islands that failed the signed plateau-block count on the complete geographic grid."""
from pathlib import Path
import hashlib
import os
import sys
from tempfile import TemporaryDirectory
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent;EV=HERE.parent
sys.path.insert(0,str(EV/'is35'))
import build as initial
from world_model.evidence.iv35.repair import isolated
from world_model.evidence.iv35.breach import graded
rock=isolated('signed_plateau_groups',HERE/'surface.py');rock.fill_and_route=graded
cap=isolated('signed_plateau_envelope',EV/'ir35/construct.py')
cap.build=rock.build;cap.fill_and_route=graded

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    sites={r['island']['gazetteer_id']:r for r in initial.selected()}
    files=[Path(__file__),HERE/'surface.py',HERE/'provinces.py',EV/'iv35/breach.py',EV/'ir35/construct.py',*(EV/'is35'/n for n in ('build.py','erosion.py','gis.py','topography.py'))]
    tag=hashlib.sha256(''.join(file_identity(p)['sha256'] for p in files).encode()).hexdigest()[:10]
    worklist=[s for f in sorted((EV/'ir35').glob('check_r*/out/CHECK.json')) for s in load_json(f)['sites'] if 'major plateau blocks' in s['holds']]
    done={s['island'] for f in HERE.glob('check_r*/out/CHECK.json') for s in load_json(f)['sites']}
    todo=[s for s in worklist if s['island'] not in done];built=[]
    for old in todo[:1]:
        code=old['island'];row=sites[code];name=initial.basename(tag,row)+'.json';path=store/'releases'/name
        if not path.exists():
            with TemporaryDirectory(dir=args.work) as temp:
                initial.make(row,store,policy,tr,Path(temp),tag,surface_builder=cap.surface,constructor_file=HERE/'provinces.py')
        built.append(dict(island=code,manifest=name,identity=file_identity(path),previous=old['manifest']))
    write(args.out/'BUILT.json',dict(status='BUILT',variant=tag,sites=built,remaining=len(todo)-len(built)))
if __name__=='__main__':dispatch(main)
