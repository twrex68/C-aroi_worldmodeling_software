"""Bind the approved LP detail benchmark and retain all earlier individual rulings."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import traceback
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.ra30.build import dump,replace

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]
ACTIVE=ROOT/'ChatGPT/world_model/obligations'
IDENTIFIER='OBL-D126-LP-TERRAIN-DETAIL-STANDARD'
PRIOR_DIGEST='0c897737cce2addb43623a531231e08df754699366ae614f1eebb990ab84ecc4'


def bind(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    source=HERE/'RULING.md'
    rel=source.relative_to(ROOT).as_posix()
    quotes=[(i,s[2:]) for i,s in enumerate(source.read_text(encoding='utf-8').splitlines(),1) if s.startswith('> ')]
    assert len(quotes)==1
    line,quote=quotes[0]
    reg=ACTIVE/'REGISTRY.json'
    table=ACTIVE/'REGISTRY.csv'
    before=reg.read_bytes()
    before_csv=table.read_bytes()
    assert hashlib.sha256(before).hexdigest()==declared.record()['registry_sha256']==PRIOR_DIGEST
    doc=json.loads(before)
    rows=doc['obligations']
    assert len(rows)==428 and all(r['source_id']!='D-126' for r in rows)
    loc=dict(type='bbox',yxyx=[0,0,7572,8192],note='Whole LP sheet. The approved physical sample is the FV32 fork.')
    evidence=[EV/'fv32/REPORT.md',EV/'fv32/build_r3/out/BUILD.json',EV/'fv32/check_r3/out/CHECK.json',
              EV/'fv32/map_r3/out/MAP.json',EV/'fv32/export_r1/out/PUBLISHED.json']
    sample=load_json(evidence[-1])
    assert file_identity(Path(sample['terrain']))==load_json(evidence[1])['candidate_identity']
    row=dict(obligation_id=IDENTIFIER,source_id='D-126',date='2026-11-27',sheets=['lp'],source_file=rel,
             source_line=line,author_verbatim=quote,status='CURRENT',amended_by=None,carrier='STANDING_RULE',
             named_artifacts=[rel,*[p.relative_to(ROOT).as_posix() for p in evidence]],
             place='Lishan and Palantine, with accepted detail reference at the LP-F3 531/o1605 fork',
             decision='Use the approved 50 m FV32 v5 fork as the standard of local detail and realism for the remaining LP terrain, applying the appropriate physical form in each district.',
             values=['approved reference 14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34'],
             locator=loc,status_reason='Supersedes the local-only scope of the fork trial. D-125 keeps its assessment of the earlier v4 panel. Specific geographic rulings continue to apply.',
             carrier_evidence='The actual installed elevation raster and matched map identify the accepted sample.',
             cited_in_governing=['D-126','D-125','D-124','D-122','D-118','D-116','D-117'])
    rows.append(row)
    doc['meta']['counts']=dict(status=Counter(r['status'] for r in rows),carrier=Counter(r['carrier'] for r in rows if r['carrier']),
        with_machine_locator=sum(bool(r['locator']) for r in rows),current_by_sheet=Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets']))
    newline='\r\n' if b'\r\n' in before else '\n'
    blob=((json.dumps(doc,ensure_ascii=False,indent=1)+'\n').replace('\n',newline)).encode()
    fields=next(csv.reader(io.StringIO(before_csv.decode())))
    tail=io.StringIO(newline='')
    writer=csv.DictWriter(tail,fieldnames=fields,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in before_csv else '\n')
    writer.writerow(dict(row,sheets='lp',values='; '.join(row['values']),has_locator=True))
    assert before_csv.endswith(b'\n')
    projection=before_csv+tail.getvalue().encode()
    assert len(list(csv.DictReader(io.StringIO(projection.decode()))))==len(rows)
    assert json.loads(blob)['obligations'][:-1]==json.loads(before)['obligations']
    digest=hashlib.sha256(blob).hexdigest()
    prior=EV/'br32'
    carry=load_json(prior/'CARRY_OVER_LP.json')
    manifest=load_json(prior/'BINDING_INPUTS.json')
    assert manifest['registry_sha256']==PRIOR_DIGEST
    dump(HERE/'CARRY_OVER_LP.json',dict(carry,registry_sha256=digest,prior_inventory_sha256=file_identity(prior/'CARRY_OVER_LP.json')['sha256'],
          additional_author_controls=[*carry.get('additional_author_controls',[]),IDENTIFIER]))
    files={p.relative_to(ROOT).as_posix():file_identity(p)['sha256'] for p in (source,HERE/'CARRY_OVER_LP.json',*evidence)}
    dump(HERE/'BINDING_INPUTS.json',dict(manifest,registry_sha256=digest,prior_manifest_sha256=file_identity(prior/'BINDING_INPUTS.json')['sha256'],
         files={**manifest['files'],**files},lp_terrain_detail_standard=rel))
    previous=load_json(prior/'OBLIGATIONS_READBACK.json')
    dump(HERE/'OBLIGATIONS_READBACK.json',dict(previous,binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],
         scope=previous['scope']+" D-126 adopts the FV32 v5 relief as the detail and realism standard across LP. All individual controls carry forward."))
    assert reg.read_bytes()==before and table.read_bytes()==before_csv
    replace(reg,blob)
    try:replace(table,projection)
    except Exception:
        replace(reg,before)
        raise
    assert reg.read_bytes()==blob and table.read_bytes()==projection
    dump(out/'REGISTERED.json',dict(status='PASS',id=IDENTIFIER,registry_sha256=digest,csv_sha256=file_identity(table)['sha256'],
         prior_rows=428,rows=len(rows),locator=loc,author_verbatim=quote))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:bind(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
