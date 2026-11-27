"""Publish the exact source maps beside the reusable shoreline registration and verify the installed bytes."""
import argparse
import os
from pathlib import Path
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from build import HERE,FR,POLICY,save

def main(work,out):
    declared.require_inside('lp',[0,4750,1950,8120],root=Path(os.environ['CEAROI_ROOT']))
    work.mkdir(exist_ok=True,parents=True)
    prefix='restart/fjords/r13-shoreline-sources/'
    paths=[FR/'CIRCLED.png',FR/'REVISED.png',FR/'RULING.md',FR/'locate_r1/out/REGISTRATION.json']
    reg=load_json(paths[-1])
    files={prefix+p.name:(p,file_identity(p)) for p in paths}
    for p,name in zip(paths,['circled','revised']):
        assert files[prefix+p.name][1]['sha256']==reg[name]['sha256']
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    rec=publish(store,'r13-shoreline-source-art',files,dict(authority=['D-118','D-119','D-120'],
        revised=prefix+'REVISED.png',locator=prefix+'CIRCLED.png',registration=prefix+'REGISTRATION.json'),policy,work)
    for path,(_,ident) in files.items():
        assert file_identity(store/path)==ident
    save(out/'SOURCE.json',dict(status='PASS',manifest=rec['manifest'],sha256=rec['sha256'],source_files=list(files)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['out','work']:p.add_argument('--'+k,type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    main(args.work,args.out)
