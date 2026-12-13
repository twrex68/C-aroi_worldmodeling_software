"""Activate only the independently checked D-121 candidate during the coordinated registry handover."""
import argparse
import msvcrt
import os
from pathlib import Path
import tempfile
from prepare import HERE,ACTIVE,digest,read,save

def replace(path,blob):
    with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.rv29-',delete=False) as t:
        tmp=Path(t.name)
        try:
            t.write(blob);t.flush();os.fsync(t.fileno())
        except BaseException:
            t.close();tmp.unlink(missing_ok=True);raise
    try:os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)

def activate(out):
    source=HERE/'prepare_r1/out';c=read(source/'CANDIDATE.json')
    independent=read(HERE/'validate_r1/out/CHECK.json')
    assert independent['status']=='PASS' and independent['registry_sha256']==c['registry_sha256']
    journal=HERE/'activation.lock'
    with journal.open('a+b') as lock:
        if not journal.stat().st_size:lock.write(b'1');lock.flush()
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        current=ACTIVE/'REGISTRY.json';projection=ACTIVE/'REGISTRY.csv'
        old=digest(current);oldcsv=digest(projection)
        for path,sha in [(source/'REGISTRY.json',c['registry_sha256']),(source/'REGISTRY.csv',c['csv_sha256'])]:
            assert digest(path)==sha
        assert old in (c['source_registry_sha256'],c['registry_sha256']) and oldcsv in (c['source_csv_sha256'],c['csv_sha256'])
        backup=projection.read_bytes()
        try:
            if oldcsv!=c['csv_sha256']:replace(projection,(source/'REGISTRY.csv').read_bytes())
            if old!=c['registry_sha256']:replace(current,(source/'REGISTRY.json').read_bytes())
        except BaseException:
            if digest(current)==old and oldcsv!=c['csv_sha256']:replace(projection,backup)
            raise
        assert digest(current)==c['registry_sha256'] and digest(projection)==c['csv_sha256']
        decl=HERE/'OBLIGATIONS.json';new=HERE/'OBLIGATIONS_READBACK.json'
        assert digest(decl) in (digest(HERE/'PREVIOUS_REGION.json'),digest(new))
        if digest(decl)!=digest(new):replace(decl,new.read_bytes())
    save(out/'ACTIVATED.json',dict(status='PASS',old_registry=old,registry_sha256=c['registry_sha256'],csv_sha256=c['csv_sha256'],
        binding_inputs_sha256=c['binding_inputs_sha256'],obligation_id=c['obligation_id']))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True);activate(a.out)
