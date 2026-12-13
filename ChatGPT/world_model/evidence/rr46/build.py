"""Restore the exact earlier R151 ruling without altering prior obligations or terrain."""
from collections import Counter
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from world_model.evidence.ra30.build import replace
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.obligations.epoch import LEGACY,IDENTIFIER,QUOTE,qualify_restoration
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]
ACTIVE=ROOT/'ChatGPT/world_model/obligations'

def dump(file,data):
    payload=(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    if file.exists():assert file.read_bytes()==payload
    else:file.write_bytes(payload)

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    source=ROOT/'AUTHOR_RULINGS_2026-10-28_R151.md'
    assert source.read_text(encoding='utf-8').splitlines()[24]=='> '+QUOTE
    prior_binding=EV/'br33/BINDING_INPUTS.json'
    bound=load_json(prior_binding)
    assert bound['registry_sha256']==LEGACY and bound['files'][source.name]==file_identity(source)['sha256']
    registry=ACTIVE/'REGISTRY.json';table=ACTIVE/'REGISTRY.csv'
    before=registry.read_bytes();before_csv=table.read_bytes()
    assert hashlib.sha256(before).hexdigest()==declared.record()['registry_sha256']==LEGACY
    old=json.loads(before);doc=json.loads(before)
    assert len(doc['obligations'])==429
    row=dict(obligation_id=IDENTIFIER,source_id='R151',date='2026-10-29',sheets=['lp'],
        source_file=source.name,source_line=25,place='LP original cores and ridges on raised beds',
        decision='Preserve the original source cores and ridges, raise them with their locally raised beds, then carve by erosion and glaciation. Carry the same bed rise to effective starting heights and local height constraints; record source and effective fields separately. R135 retains the 8,424 m planetary cap. The local instruction does not freeze a pre-raise summit limit or authorize erasing the modeled relief to recover an old absolute summit height.',
        values=['source and effective heights recorded separately','same local bed rise applies to original cores, ridges and their local height constraints','erosion and glaciation carve the raised relief','R135 planetary cap remains 8424 m'],
        author_verbatim=QUOTE,status='CURRENT',status_reason='Restores the explicit existing 29 October clarification already included in the bound R151 author file; adds no new author decision or terrain acceptance.',
        amended_by=None,carrier='STANDING_RULE',carrier_evidence='Exact author quote at R151 line25, source SHA already bound in BR33; previous rows and geometry stay unchanged.',
        locator=dict(type='bbox',yxyx=[0,0,7572,8192]),named_artifacts=[source.name],
        cited_in_governing=['R151','R135'],author_quote_sources=[dict(source_file=source.name,source_line=25,column=3,text=QUOTE)])
    doc['obligations'].append(row)
    rows=doc['obligations']
    doc['meta']['counts']=dict(status=Counter(r['status'] for r in rows),carrier=Counter(r['carrier'] for r in rows if r['carrier']),
        with_machine_locator=sum(bool(r['locator']) for r in rows),current_by_sheet=Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets']))
    qualify_restoration(old,doc)
    newline='\r\n' if b'\r\n' in before else '\n'
    after=((json.dumps(doc,ensure_ascii=False,indent=1)+'\n').replace('\n',newline)).encode()
    digest=hashlib.sha256(after).hexdigest()
    fields=next(csv.reader(io.StringIO(before_csv.decode())))
    tail=io.StringIO(newline='')
    writer=csv.DictWriter(tail,fieldnames=fields,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in before_csv else '\n')
    writer.writerow(dict(row,sheets='lp',values='; '.join(row['values']),has_locator=True))
    assert before_csv.endswith(b'\n')
    projection=before_csv+tail.getvalue().encode()
    assert len(list(csv.DictReader(io.StringIO(projection.decode()))))==430
    policy=load_json(POLICY);store=Path(policy['destination']);prefix=f'restart/registry/r151-base-rise-{digest[:12]}/'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder);files={}
        for name,payload in [('REGISTRY-before.json',before),('REGISTRY-before.csv',before_csv),
                             ('REGISTRY-after.json',after),('REGISTRY-after.csv',projection)]:
            file=temp/name;file.write_bytes(payload);files[prefix+name]=(file,file_identity(file))
        receipt=publish(store,'registry-r151-base-rise-'+digest[:12],files,
            dict(scope='Restore an already-bound author rule; no changed geography, terrain bytes or author acceptance',
                previous_registry_sha256=LEGACY,current_registry_sha256=digest,restored=IDENTIFIER),policy,temp)
    bridge=dict(previous_registry_sha256=LEGACY,current_registry_sha256=digest,restored=IDENTIFIER,
        prior_registry=dict(file=prefix+'REGISTRY-before.json',identity=dict(sha256=LEGACY,bytes=len(before))),
        current_registry=dict(file=prefix+'REGISTRY-after.json',identity=dict(sha256=digest,bytes=len(after))),
        author_source=file_identity(source),prior_binding=dict(file=prior_binding.relative_to(ROOT).as_posix(),identity=file_identity(prior_binding)),
        geography_changed=False,terrain_bytes_changed=False,author_acceptance=False,publication=receipt)
    dump(HERE/'EPOCH_BRIDGE.json',bridge)
    carry=load_json(EV/'br33/CARRY_OVER_LP.json')
    dump(HERE/'CARRY_OVER_LP.json',dict(carry,registry_sha256=digest,
        prior_inventory_sha256=file_identity(EV/'br33/CARRY_OVER_LP.json')['sha256'],
        additional_author_controls=[*carry.get('additional_author_controls',[]),IDENTIFIER]))
    files=dict(bound['files'])
    for file in [HERE/'CARRY_OVER_LP.json',HERE/'EPOCH_BRIDGE.json']:
        files[file.relative_to(ROOT).as_posix()]=file_identity(file)['sha256']
    dump(HERE/'BINDING_INPUTS.json',dict(bound,registry_sha256=digest,files=files,
        prior_manifest_sha256=file_identity(prior_binding)['sha256'],
        r151_base_rise_restoration=(HERE/'EPOCH_BRIDGE.json').relative_to(ROOT).as_posix()))
    readback=load_json(EV/'br33/OBLIGATIONS_READBACK.json')
    dump(HERE/'OBLIGATIONS_READBACK.json',dict(readback,
        binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],
        scope=readback['scope']+' Restore existing R151 bed-rise semantics; every prior obligation and geometric carrier is unchanged.'))
    assert registry.read_bytes()==before and table.read_bytes()==before_csv
    replace(registry,after)
    try:replace(table,projection)
    except Exception:
        replace(registry,before)
        raise
    assert registry.read_bytes()==after and table.read_bytes()==projection
    write(args.out/'REGISTERED.json',dict(status='PASS',registry_sha256=digest,previous_registry_sha256=LEGACY,
        restored=IDENTIFIER,prior_rows=429,rows=430,source=file_identity(source),publication=receipt,
        binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],terrain_bytes_changed=False))
if __name__=='__main__':dispatch(main)
