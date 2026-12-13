"""Add the author's fjord shape assessment and two offshore continuations without changing any older ruling."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]
ACTIVE=ROOT/'ChatGPT/world_model/obligations'
BEFORE='9f3f0b94d6fa9c800dbda2da28f54d583c46989c2f6c56fa52fbe9b5dc28e885'
def dump(file,data):
    blob=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    if file.exists():assert file.read_bytes()==blob,file
    else:file.write_bytes(blob)
def replace(file,blob):
    with tempfile.NamedTemporaryFile(dir=file.parent,delete=False) as fp:
        temp=Path(fp.name);fp.write(blob);fp.flush();os.fsync(fp.fileno())
    try:os.replace(temp,file)
    finally:temp.unlink(missing_ok=True)
def main(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    source=HERE/'RULING.md'
    rel=source.relative_to(ROOT).as_posix()
    lines=source.read_text(encoding='utf8').splitlines()
    quotes=[(i+1,s[2:]) for i,s in enumerate(lines) if s.startswith('> ')]
    j=ACTIVE/'REGISTRY.json';t=ACTIVE/'REGISTRY.csv'
    before=j.read_bytes();before_csv=t.read_bytes()
    assert hashlib.sha256(before).hexdigest()==BEFORE
    doc=json.loads(before);rows=doc['obligations'];prior=len(rows)
    assert prior==423
    rowmap={r['obligation_id']:r for r in rows}
    regional=dict(type='bbox',yxyx=[0,0,7572,8192],note='LP-wide lookup scope for the two named northern marine outlets. The physical obligation applies only along their offshore continuations; the regional shelf break has not yet been fixed.')
    controls=[('D-122','LP-FJORD-VISUAL-QUALITY',0,'The five marked northern LP fjord plates and their side branches',
               'Treat the existing fjord terrain as an early rough build. Refine the blocky edges and unnatural side-branch forms against glacial examples and obtain a new visual judgment.',
               ['about 5% of the intended visual quality','author review pending for final branch morphology'],rowmap['OBL-D118-LP-FJORD-NETWORK']['locator'],
               'Supersedes any inference of final visual acceptance from previous numerical tests. The previously authored planforms and topology still govern.'),
              ('D-123','R13-NORTH-SHELF-BLEND',1,'Northern redrawn R13 passage and its seaward trough',
               'Gradually blend the northern glacial trough into the surrounding shelf seabed beyond its constructed inner valley.',
               ['northern trough fades within the shelf','existing 22.5 km inner reach'],regional,
               'Adds the seaward limit to D-119 for the northern mouth. The inner trough, D-120 revised banks and signed sill survive.'),
              ('D-123','R13-SOUTHEAST-SHELF-EDGE',1,'Southeastern redrawn R13 passage and its seaward trough',
               'Continue the southeastern submerged glacial trough as a deep, distinct valley to the actual outer edge of the shelf.',
               ['southeastern trough remains deep to the shelf break','existing 24 km inner reach'],regional,
               'Adds the seaward extent to D-119 for the southeastern mouth. The inner trough, D-120 revised banks and signed sill survive.')]
    ids=[]
    for sid,name,q,place,decision,values,locator,why in controls:
        identifier='OBL-'+sid.replace('-','')+'-'+name
        assert identifier not in rowmap
        ln,quote=quotes[q]
        rows.append(dict(obligation_id=identifier,source_id=sid,date='2026-11-27',sheets=['lp'],
                         source_file=rel,source_line=ln,author_verbatim=quote,status='CURRENT',amended_by=None,
                         carrier='STANDING_RULE',named_artifacts=[rel,'ChatGPT/world_model/evidence/nc29/REPORT.md','ChatGPT/world_model/evidence/sj30/REPORT.md'],
                         place=place,decision=decision,values=values,locator=locator,status_reason=why,
                         carrier_evidence='Registered author direction. Final aesthetic acceptance and the regional shelf edge remain subject to terrain construction and review.',
                         cited_in_governing=[sid,'D-118','D-119','D-120','D-121']))
        ids.append(identifier)
    doc['meta']['counts']=dict(status=Counter(r['status'] for r in rows),carrier=Counter(r['carrier'] for r in rows if r['carrier']),
        with_machine_locator=sum(bool(r['locator']) for r in rows),current_by_sheet=Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets']))
    eol='\r\n' if b'\r\n' in before else '\n'
    new=((json.dumps(doc,indent=1,ensure_ascii=False)+'\n').replace('\n',eol)).encode()
    fields=next(csv.reader(io.StringIO(before_csv.decode('utf8'))));projection=io.StringIO(newline='')
    writer=csv.DictWriter(projection,fieldnames=fields,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in before_csv else '\n')
    writer.writeheader()
    for row in rows:writer.writerow(dict(row,sheets=' '.join(row['sheets']),values='; '.join(map(str,row['values'])),has_locator=bool(row['locator'])))
    csv_blob=projection.getvalue().encode()
    assert new!=before and list(csv.DictReader(io.StringIO(csv_blob.decode())))[:prior]==list(csv.DictReader(io.StringIO(before_csv.decode())))
    assert json.loads(new)['obligations'][:prior]==json.loads(before)['obligations']
    sha=hashlib.sha256(new).hexdigest()
    old=EV/'rv29'
    manifest=load_json(old/'BINDING_INPUTS.json')
    carry=load_json(old/'CARRY_OVER_LP.json')
    dump(HERE/'CARRY_OVER_LP.json',dict(carry,registry_sha256=sha,prior_inventory_sha256=file_identity(old/'CARRY_OVER_LP.json')['sha256'],additional_author_controls=ids))
    local_files={f.relative_to(ROOT).as_posix():file_identity(f)['sha256'] for f in (source,HERE/'CARRY_OVER_LP.json',EV/'sj30/REPORT.md',EV/'nc29/REPORT.md')}
    dump(HERE/'BINDING_INPUTS.json',dict(manifest,registry_sha256=sha,prior_manifest_sha256=file_identity(old/'BINDING_INPUTS.json')['sha256'],
        files={**manifest['files'],**local_files},fjord_obligations=[*manifest['fjord_obligations'],*ids],current_fjord_visual_and_shelf_rules=rel))
    decl=load_json(old/'OBLIGATIONS_READBACK.json')
    dump(HERE/'OBLIGATIONS_READBACK.json',dict(decl,binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],
         scope=decl['scope']+' D-122 requires further natural fjord morphology and appearance review. D-123 fades the northern offshore trough within the shelf and carries the southeastern trough deep to the shelf break.'))
    assert j.read_bytes()==before and t.read_bytes()==before_csv
    replace(j,new)
    try:replace(t,csv_blob)
    except Exception:
        replace(j,before);raise
    assert j.read_bytes()==new and t.read_bytes()==csv_blob
    dump(out/'REGISTERED.json',dict(status='PASS',registry_sha256=sha,csv_sha256=file_identity(t)['sha256'],prior_rows=prior,current_rows=len(rows),ids=ids,verbatim=[s for _,s in quotes]))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
