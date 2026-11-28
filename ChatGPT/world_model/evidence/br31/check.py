"""Reopen the old and current exports and check lookup inside and outside the reviewed fork."""
import argparse
import csv
import json
import os
from pathlib import Path
import traceback
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry,parse_place
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]


def check(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    reg=load_json(HERE/'bind_r1/out/REGISTERED.json')
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    active=ROOT/'ChatGPT/world_model/obligations'
    old=load_json(EV/'ra30/check_r1/out/ACTIVE.json')
    oldfile=store/old['registry']
    assert file_identity(oldfile)['sha256']==old['registry_sha256']
    doc=load_json(active/'REGISTRY.json')
    oldrows=load_json(oldfile)['obligations']
    rows=doc['obligations']
    assert len(oldrows)==426 and len(rows)==427 and rows[:-1]==oldrows
    with (active/'REGISTRY.csv').open(encoding='utf-8',newline='') as fp:
        current_table=list(csv.DictReader(fp))
    with oldfile.with_suffix('.csv').open(encoding='utf-8',newline='') as fp:
        old_table=list(csv.DictReader(fp))
    projection_receipt=load_json(HERE/'projection_r1/out/PROJECTION.json')
    old_keys=tuple(old_table[0])
    assert tuple(current_table[0])==(*old_keys,'author_verbatim')
    assert [{k:r[k] for k in old_keys} for r in current_table[:-1]]==old_table
    assert [r['author_verbatim'] for r in current_table]==[r['author_verbatim'] or '' for r in rows]
    row,projection=rows[-1],current_table[-1]
    quote=(ROOT/row['source_file']).read_text(encoding='utf-8').splitlines()[row['source_line']-1]
    assert quote=='> '+row['author_verbatim'] and row['author_verbatim']==projection['author_verbatim']==reg['author_verbatim']
    assert projection['obligation_id']==row['obligation_id']==reg['id']
    live=Registry(str(data),str(active/'REGISTRY.json'))
    results={}
    centre='74.3993N 73.1864E'
    centre_spec,centre_how=parse_place(live,centre)
    probes=[(centre,centre_spec,centre_how,True),
            ('586,4512',dict(bbox=[586,4512,587,4513]),'single native cell north of the reviewed extent',False),
            ('598,4558',dict(bbox=[598,4558,599,4559]),'single native cell southeast of the reviewed extent',False)]
    for point,spec,how,expected in probes:
        hits=live.check(spec)['hits']
        selected=[r for r in hits if r['obligation_id']==row['obligation_id']]
        assert bool(selected)==expected,(point,len(selected))
        results[point]=dict(matches=len(selected),registration=how)
        if expected:
            assert selected[0]['author_verbatim']==row['author_verbatim'] and selected[0]['flag']=='rule'
            assert all(any(h['source_id']==sid for h in hits) for sid in ['R94-1','R25-4','D-122','D-123'])
    manifest=load_json(HERE/'BINDING_INPUTS.json')
    digest=file_identity(active/'REGISTRY.json')['sha256']
    assert reg['registry_sha256']==manifest['registry_sha256']==declared.record()['registry_sha256']==digest
    assert all(file_identity(ROOT/path)['sha256']==sha for path,sha in manifest['files'].items())
    assert file_identity(active/'REGISTRY.csv')['sha256']==projection_receipt['csv_sha256']
    tag=digest[:16];prefix='restart/whole-LP/'
    jf=prefix+'registry-'+tag+'.json'
    cf=prefix+'registry-'+tag+'.csv'
    outputs={jf:active/'REGISTRY.json',cf:active/'REGISTRY.csv',prefix+'f3-fork-ruling-'+tag+'.md':HERE/'RULING.md',
             prefix+'bindings-'+tag+'.json':HERE/'BINDING_INPUTS.json',prefix+'carry-over-'+tag+'.json':HERE/'CARRY_OVER_LP.json'}
    record=dict(registry=jf,csv=cf,registry_sha256=digest,prior_registry=old['registry'],registry_rows=len(rows),new_decision='D-124',
                ruling=reg['id'],scope_native_yxyx=row['locator']['yxyx'],scope='FV30 second fork panel only',lookup=results,
                csv_sha256=projection_receipt['csv_sha256'],verbatim_rows=projection_receipt['nonempty_verbatim'])
    files={name:(path,file_identity(path)) for name,path in outputs.items()}
    receipt=publish(store,'lp-active-rulings-'+tag,files,record,policy,work)
    assert all(file_identity(store/name)==identity for name,(_,identity) in files.items())
    assert load_json(store/jf)==doc
    assert (store/cf).read_bytes()==(active/'REGISTRY.csv').read_bytes()
    (out/'ACTIVE.json').write_text(json.dumps(dict(status='PASS',release=receipt,**record),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    a.work.mkdir(exist_ok=True,parents=True)
    try:check(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
