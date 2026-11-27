"""Read the final projection against exact original paragraph offsets and previous geographic controls."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
from world_model.obligations import declared
from register import FR,HERE,REG,ROOT,digest,read,save

def run(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    old=subprocess.check_output(['git','show','418aad2ac:'+REG.relative_to(ROOT).as_posix()],cwd=ROOT)
    assert hashlib.sha256(old).hexdigest()==read(FR/'BINDING_INPUTS.json')['registry_sha256']
    rows={r['obligation_id']:r for r in read(REG)['obligations']}
    changed=[]
    for before in json.loads(old)['obligations']:
        r=rows[before['obligation_id']]
        if r!=before:
            assert all(r[k]==v for k,v in before.items() if k not in ('source_file','source_line'))
            assert r['source_file'].endswith('/fx28/VERIFIED_PASSAGES.md')
            parts=r['author_quote_sources']
            assert ' '.join(p['text'] for p in parts)==r['author_verbatim']
            for p in parts:
                line=(ROOT/p['source_file']).read_text(encoding='utf-8-sig').splitlines()[p['source_line']-1]
                assert line[p['column']-1:].startswith(p['text'])
            line=(ROOT/r['source_file']).read_text(encoding='utf-8').splitlines()[r['source_line']-1]
            assert line=='> '+r['author_verbatim']
            changed.append(r['obligation_id'])
    assert len(changed)==5 and len(rows)==422
    with REG.with_suffix('.csv').open(newline='',encoding='utf-8') as f:
        records=list(csv.DictReader(f))
    assert len(records)==len(rows)
    for r in records:
        q=rows[r['obligation_id']]
        projected=dict(q,sheets=' '.join(q['sheets']),values='; '.join(map(str,q['values'])),has_locator=bool(q['locator']))
        assert all(v==('' if projected[k] is None else str(projected[k])) for k,v in r.items())
    manifest=read(HERE/'BINDING_INPUTS.json')
    for path,h in manifest['files'].items():assert digest(ROOT/path)==h,path
    assert digest(REG)==manifest['registry_sha256']==declared.record()['registry_sha256']
    for job,decl in [('locate_r1','OBLIGATIONS.json'),('register_r1','SOFTWARE_ONLY.json'),('check_r1','OBLIGATIONS_READBACK.json')]:
        receipt=read(FR/(job+'_owner.obligations.json'))
        assert receipt['allowed'] and receipt['declaration']==read(FR/decl)
    save(out/'CHECK.json',dict(status='PASS',registry_sha256=digest(REG),csv_sha256=digest(REG.with_suffix('.csv')),
        changed_source_references=changed,all_decisions_and_author_words_exact=True,original_gate_receipts_reproduced=3))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
