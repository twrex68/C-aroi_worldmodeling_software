"""Freeze exact suggested physical helper versions and capture missing bodies."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
NAMES={'cearoi_native_geom_v1','cearoi_sheet_geom_v2','cearoi_metric_v1','cearoi_noise_v1','c1_rough_country_locator_v1',
       'c1_range_types_ruled_v1','c1_rough_provinces_v1','c1_rough_regions_v1','c1_rough_regions_v2','cearoi_districts_loader_v1','cearoi_districts_loader_v2'}
ACTUALLY_READ={'0244d8b15739aea098b75fe4d8013cc70d55e3dff3195ef5bd4b15e981abc7d5',
               'd5573341fb19eac8d1b865986b9101b8c52c044b41dd9675e0f70ec74f5dc7a8'}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    policy=json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    with shared.open(encoding='utf-8-sig',newline='') as f:
        reviewed={r['sha256'] for r in csv.DictReader(f) if r['semantic_review'] in policy['full_body_aliases']}
    source=BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl'
    rows=[json.loads(v) for v in source.read_text(encoding='utf-8').splitlines()]
    selected=[]
    mainroot=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
    for r in rows:
        names=sorted({Path(v.split(':',1)[1]).stem for v in r['aliases']} & NAMES)
        if not names:continue
        row=dict(sha256=r['sha256'],names=names,aliases=r['aliases'],imports=r.get('imports',[]),
            reviewed=r['sha256'] in reviewed,functions=r.get('functions',[]),path=r.get('path'),
            body_state='PREVIOUS_EXACT_BODY_REVIEW' if r['sha256'] in reviewed else 'MISSING_BODY_REVIEW',
            import_binding='CANDIDATE_ALIASES_ONLY_NOT_RUNTIME_PROOF')
        selected.append(row)
    missing=[r for r in selected if not r['reviewed']]
    if len(missing)>25:raise ValueError('Scope exceeds25: '+str(len(missing)))
    for index,r in enumerate(missing):
        candidates=[Path(r['path'])] if r['path'] else []
        for alias in r['aliases']:
            root,rel=alias.split(':',1)
            candidates.append((mainroot if root=='PROJECT' else Path('F:/LP-terrain'))/rel)
        errors=[]
        for path in dict.fromkeys(candidates):
            try:raw=path.read_bytes()
            except OSError as exc:
                errors.append(dict(path=str(path),error=type(exc).__name__));continue
            if hashlib.sha256(raw).hexdigest()!=r['sha256']:
                errors.append(dict(path=str(path),error='FROZEN_SHA_MISMATCH'));continue
            target=a.out/('CEAROI_PHYS_LOG_physical-helper-%02d_v1.txt'%index)
            text=raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n')
            target.write_text(text,encoding='utf-8')
            r.update(captured_path=str(target),actual_source_path=str(path),bytes=len(raw),lines=len(text.splitlines()))
            break
        else:r['capture_error']=errors
        r['source_alias_attempt_errors']=errors
    result=dict(schema='physical-helper-source-scope-v1',identities=selected,missing_count=len(missing),
        prior_reviewed_count=len(selected)-len(missing),missing_bytes=sum(r.get('bytes',0) for r in missing),
        shared=dict(path=str(shared),sha256=hashlib.sha256(shared.read_bytes()).hexdigest()),
        body_reading_claim='CAPTURE_ONLY_NO_NEW_SEMANTIC_CLOSURE',world_cells_read=0,target_imports=0)
    (a.out/'CEAROI_PHYS_LOG_physical-helper-scope_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    coverage=[dict(path=r['actual_source_path'],sha256=r['sha256'],bytes=r['bytes'],lines=r['lines'],
        semantic_review='COMPLETE_SOURCE_BODY_READ',coverage_basis='Complete literal source body read; no target import, payload or run-currentness inference',
        execution_currentness='NOT_ESTABLISHED_BY_SOURCE',capture_path=r['captured_path']) for r in missing if r['sha256'] in ACTUALLY_READ and 'captured_path' in r]
    (a.out/'CEAROI_PHYS_LOG_physical-helper-coverage_v1.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(selected=len(selected),missing=len(missing),bytes=result['missing_bytes'],names=[r['names'] for r in missing])),flush=True)


if __name__=='__main__':dispatch(main)
