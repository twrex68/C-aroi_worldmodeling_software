"""Reopen the immutable reviewed inputs after restoring a checkout, without copying prior owner state."""
import argparse,os,tempfile
from pathlib import Path
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.evidence.la33.location import EV,POLICY,WHOLE,write
from world_model.obligations import declared

KEY='plain-interior-reviewed-inputs-v2'
FILES=('la33/survey_r1/out/CONTACTS.json','la33/corridors_r1/out/COURSES.json','la33/fixtures_r8/out/FIXTURES.json',
       'la33/polish_r5/out/POLISH.json','ln33/survey_r1/out/CONTACTS.json','ln33/corridors_r1/out/COURSES.json',
       'ln33/fixtures_r4/out/FIXTURES.json','le34/survey_r1/out/CONTACTS.json','le34/survey_r1/out/COURSES.json',
       'la33/survey_r1_source.py','ln33/survey_r1_source.py','le34/survey_r1_source.py')

def reopen(store,target):
    manifest=load_json(store/'releases'/(KEY+'.json'))
    assert manifest['summary']['registry']=='2c85fc83f635f2602fe44d0b21826661360014f47afedd576e98c36d1461d20e'
    for rel in FILES:
        item=target/rel;external='restart/whole-LP/reviewed-inputs-v2/'+rel
        identity=manifest['files'][external]
        if item.is_file():
            assert file_identity(item)==identity,rel
        else:
            src=store/external
            assert file_identity(src)==identity,external
            item.parent.mkdir(exist_ok=True,parents=True)
            with item.open('xb') as w:w.write(src.read_bytes())
            assert file_identity(item)==identity,rel
    return manifest

def main(work,out,restore):
    policy=load_json(POLICY);store=Path(policy['destination'])
    if restore:
        reopen(store,EV);directory=EV/restore
        ctl=directory/'CONTROL.json'
        if not ctl.exists():
            assert not list(directory.glob('*_owner.*')),'Reconcile the prior owner history before recreating its control'
            data=dict(round=restore,authority='D-116, D-117 and D-126. Resume only checked immutable native plain batches.',attempts_started=0,layouts_started=0,jobs=[])
            import json
            with ctl.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2)
        return
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    files={'restart/whole-LP/reviewed-inputs-v2/'+r:(EV/r,file_identity(EV/r)) for r in FILES}
    receipt=publish(store,KEY,files,dict(registry=declared.record()['registry_sha256'],inputs=len(files)),policy,work)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        folder=Path(tmp);reopen(store,folder);reopen(store,folder)
        assert all(file_identity(folder/r)==file_identity(EV/r) for r in FILES)
    write(out/'RESTORE.json',dict(status='CHECKED',input_count=len(FILES),manifest=receipt['manifest'],sha256=receipt['sha256'],
           fresh_tree=True,repeat_reopen=True,identities={r:file_identity(EV/r) for r in FILES}))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('work','out'):parser.add_argument('--'+name,type=Path)
    parser.add_argument('--restore',choices=('la33','ln33','le34','lc34','lw34','ls34'));a,_=parser.parse_known_args()
    main(a.work,a.out,a.restore)
