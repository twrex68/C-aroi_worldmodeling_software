"""Extend the existing bulk projection with the verbatim texts already in the signed JSON registry."""
import argparse
import csv
import io
import os
from pathlib import Path
import traceback
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.ra30.build import dump,replace

HERE=Path(__file__).resolve().parent
ACTIVE=HERE.parents[3]/'ChatGPT/world_model/obligations'


def project(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    rec=load_json(HERE/'bind_r1/out/REGISTERED.json')
    jf=ACTIVE/'REGISTRY.json'
    tf=ACTIVE/'REGISTRY.csv'
    assert file_identity(jf)['sha256']==declared.record()['registry_sha256']==rec['registry_sha256']
    before=tf.read_bytes()
    reader=csv.DictReader(io.StringIO(before.decode(),newline=''))
    tables=list(reader)
    fields=list(reader.fieldnames)
    rows=load_json(jf)['obligations']
    assert [r['obligation_id'] for r in rows]==[r['obligation_id'] for r in tables]
    assert 'author_verbatim' not in fields and file_identity(tf)['sha256']==rec['csv_sha256']
    target=io.StringIO(newline='')
    writer=csv.DictWriter(target,fieldnames=fields+['author_verbatim'],lineterminator='\r\n' if b'\r\n' in before else '\n')
    writer.writeheader()
    for row,old in zip(rows,tables,strict=True):
        writer.writerow(dict(old,author_verbatim=row['author_verbatim']))
    migrated=target.getvalue().encode()
    readback=list(csv.DictReader(io.StringIO(migrated.decode(),newline='')))
    assert len(readback)==len(rows)==427
    for old,new,src in zip(tables,readback,rows,strict=True):
        assert {f:new[f] for f in fields}==old
        assert new['author_verbatim']==(src['author_verbatim'] or '')
    assert tf.read_bytes()==before
    replace(tf,migrated)
    assert tf.read_bytes()==migrated
    dump(out/'PROJECTION.json',dict(status='PASS',rows=len(rows),prior_columns=fields,added_column='author_verbatim',
         nonempty_verbatim=sum(bool(r['author_verbatim']) for r in rows),
         previous_csv_sha256=rec['csv_sha256'],csv_sha256=file_identity(tf)['sha256'],
         registry_sha256=rec['registry_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:project(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
