"""Read the live ruling pair and export the exact registry and carry-over for all downstream producers."""
import argparse
import csv
import json
import os
from pathlib import Path
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from build import HERE,EV,ROOT,ACTIVE

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    reg=load_json(HERE/'bind_r1/out/REGISTERED.json')
    assert reg['registry_sha256']==declared.record()['registry_sha256']
    rules=load_json(ACTIVE/'REGISTRY.json')
    with (ACTIVE/'REGISTRY.csv').open(encoding='utf-8',newline='') as f:
        csvrows=list(csv.DictReader(f))
    assert len(csvrows)==len(rules['obligations'])==426
    for row,projection,expected in zip(rules['obligations'][-3:],csvrows[-3:],[reg['verbatim'][0],reg['verbatim'][1],reg['verbatim'][1]],strict=True):
        assert row['obligation_id']==projection['obligation_id'] and row['author_verbatim']==expected
        assert (ROOT/row['source_file']).read_text(encoding='utf8').splitlines()[row['source_line']-1]=='> '+expected
        assert row['status']=='CURRENT' and row['locator'] and row['carrier']=='STANDING_RULE'
    manifest=load_json(HERE/'BINDING_INPUTS.json')
    assert manifest['registry_sha256']==reg['registry_sha256']
    assert all(file_identity(ROOT/k)['sha256']==v for k,v in manifest['files'].items())
    short=reg['registry_sha256'][:16]
    prefix='restart/whole-LP/'
    registry=prefix+'registry-'+short+'.json'
    files={registry:ACTIVE/'REGISTRY.json',prefix+'registry-'+short+'.csv':ACTIVE/'REGISTRY.csv',
           prefix+'fjord-rulings-'+short+'.md':HERE/'RULING.md',prefix+'bindings-'+short+'.json':HERE/'BINDING_INPUTS.json',
           prefix+'carry-over-'+short+'.json':HERE/'CARRY_OVER_LP.json'}
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json');root=Path(policy['destination'])
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    summary=dict(registry=registry,registry_sha256=reg['registry_sha256'],current_rows=426,authority=['D-122','D-123'],
                 fjord_appearance='rough construction; author rates present visual refinement about 5% of desired final',
                 north='blend within the shelf',southeast='maintain a distinct deep valley to the shelf edge')
    rec=publish(root,'lp-active-rulings-'+short,{k:(p,file_identity(p)) for k,p in files.items()},summary,policy,work)
    assert load_json(root/registry)==rules
    (out/'ACTIVE.json').write_text(json.dumps(dict(status='PASS',release=rec,**summary),indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
