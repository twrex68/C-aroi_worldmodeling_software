"""Serialize the D-121 candidate exclusively under the evidence output directory."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PRIOR=HERE.parent/'fx28'
ACTIVE=ROOT/'ChatGPT/world_model/obligations'

KEY='OBL-D121-LP-F4-795-DRY-GLACIAL-VALLEY'
def read(path):return json.loads(path.read_bytes())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def local(path):return path.relative_to(ROOT).as_posix()
def save(path,value):
    blob=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if path.exists() and path.read_bytes()!=blob:raise ValueError(f'Differing immutable output: {path}')
    if not path.exists():path.write_bytes(blob)

def project(doc,out,source_json,source_csv):
    if not out.resolve().is_relative_to(HERE.resolve()) or out.resolve().is_relative_to(ACTIVE.resolve()):
        raise ValueError('Candidate files belong in this evidence round')
    rows=doc['obligations']
    doc['meta']['counts']=dict(status=Counter(r['status'] for r in rows),
        carrier=Counter(r['carrier'] for r in rows if r['carrier']),with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets']))
    json_eol='\r\n' if b'\r\n' in source_json.read_bytes() else '\n'
    csv_eol='\r\n' if b'\r\n' in source_csv.read_bytes() else '\n'
    with source_csv.open(newline='',encoding='utf8') as stream:fields=next(csv.reader(stream))
    projection=io.StringIO(newline='')
    writer=csv.DictWriter(projection,fieldnames=fields,extrasaction='ignore',lineterminator=csv_eol)
    writer.writeheader()
    for r in rows:writer.writerow(dict(r,sheets=' '.join(r['sheets']),values='; '.join(map(str,r['values'])),has_locator=bool(r['locator'])))
    (out/'REGISTRY.json').write_bytes(((json.dumps(doc,indent=1,ensure_ascii=False)+'\n').replace('\n',json_eol)).encode())
    (out/'REGISTRY.csv').write_bytes(projection.getvalue().encode())

def make(out):
    prior=read(PRIOR/'BINDING_INPUTS.json')
    json_path=ACTIVE/'REGISTRY.json';tab=ACTIVE/'REGISTRY.csv'
    assert digest(json_path)==prior['registry_sha256']
    source=HERE/'RULING.md';link=HERE/'PRODUCTION_BINDING.json'
    footprint=HERE/'locate_r1/out/FOOTPRINT.json';f=read(footprint)
    site=HERE.parent/'fm29/passage_r1/out/PASSAGE.json'
    base=HERE.parent/'fp29/build_r1/out/BUILD.json'
    reply='Keep my revised bank. Let the short inlet end there and continue inland as a dry glacial valley.'
    lines=source.read_text(encoding='utf8').splitlines();line=lines.index('> '+reply)+1
    physical=HERE.parent/'fd29/inlet_r1/out/BUILD.json'
    override=HERE.parent/'fd29/inlet_r1/out/OVERRIDE.json'
    paths=[source,footprint,link,site,base,physical,override]
    doc=read(json_path)
    assert len(doc['obligations'])==422 and all(r['obligation_id']!=KEY for r in doc['obligations'])
    row=dict(obligation_id=KEY,source_id='D-121',date='2026-11-27',sheets=['lp'],source_file=local(source),source_line=line,
        author_verbatim=reply,status='CURRENT',amended_by=None,carrier='STANDING_RULE',
        named_artifacts=[local(k) for k in paths],place='Northern LP-F4, LP_trunk_795 and its tributary family on the west bank southwest of the revised upper R13 opening',
        decision='Keep the revised bank and short marine inlet. Continue the inland glacial valley and its tributaries as dry terrain draining to the inlet. The local current-day terrain and water override the generic submerged family profiles.',
        values=['LP_trunk_795','76 linked family paths','D-120 revised shoreline'],locator=f['locator'],
        status_reason='Current site-specific author ruling on the existing revised coast, within the recorded glacial-valley family.',
        carrier_evidence='Named current terrain and water override, with native screening footprint and finer geographic shore evidence, are bound by the rv29 production manifest.',
        cited_in_governing=['D-121','D-120','D-119','R136-2'])
    doc['obligations'].append(row)
    project(doc,out,json_path,tab)
    checked=read(out/'REGISTRY.json')
    assert checked['obligations'][:-1]==read(json_path)['obligations'] and checked['obligations'][-1]==row
    with (out/'REGISTRY.csv').open(encoding='utf8',newline='') as stream:
        csv_rows=list(csv.DictReader(stream))
    assert len(csv_rows)==423 and csv_rows[-1]['obligation_id']==KEY
    before=read(PRIOR/'CARRY_OVER_LP.json')
    sha=digest(out/'REGISTRY.json')
    save(HERE/'CARRY_OVER_LP.json',dict(before,registry_sha256=sha,prior_inventory_sha256=digest(PRIOR/'CARRY_OVER_LP.json')))
    paths.append(HERE/'CARRY_OVER_LP.json')
    all_files={**prior['files'],**{local(k):digest(k) for k in paths}}
    manifest=HERE/'BINDING_INPUTS.json'
    save(manifest,dict(prior,registry_sha256=sha,prior_manifest_sha256=digest(PRIOR/'BINDING_INPUTS.json'),
        files=all_files,fjord_obligations=[*prior['fjord_obligations'],KEY],current_f4_valley_binding=local(link)))
    decl=read(PRIOR/'OBLIGATIONS_READBACK.json')
    save(HERE/'OBLIGATIONS_READBACK.json',dict(decl,binding_inputs_sha256=digest(manifest),scope=decl['scope']+' D-121 controls the LP-F4 795 family: preserve the revised bank; the short inlet ends and the glacial valley continues inland on dry land.'))
    save(out/'CANDIDATE.json',dict(status='PREPARED',source_registry_sha256=prior['registry_sha256'],source_csv_sha256=digest(tab),
         registry_sha256=sha,csv_sha256=digest(out/'REGISTRY.csv'),registry_rows=423,previous_rows_unchanged=422,obligation_id=KEY,
         binding_inputs_sha256=digest(manifest),declaration_sha256=digest(HERE/'OBLIGATIONS_READBACK.json'),bounds=f['bounds_yxyx'],native_cells=f['native_cells'],
         retained_override=read(link)['restart']))
    assert digest(json_path)==prior['registry_sha256']
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True);make(a.out)
