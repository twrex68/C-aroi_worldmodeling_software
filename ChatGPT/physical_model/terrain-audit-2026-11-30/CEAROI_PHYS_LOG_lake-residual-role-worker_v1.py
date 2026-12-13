"""Quantify residual source operators without claiming unseen body semantics."""
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
NUMERIC={'numpy','scipy','numba','rasterio','osgeo','landlab'}
GRAPHICS={'PIL','matplotlib','cv2'}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=BASE/'lakeclosure_r9/out/CEAROI_PHYS_LOG_lake-wrapper-residual_v1.json'
    residual=json.loads(source.read_text(encoding='utf-8'))['residual']
    rows=[]
    for row in residual:
        p=Path(row['path']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256']
        rec=dict(path=str(p),sha256=row['sha256'],bytes=len(raw),semantic_state='PENDING_BODY_REVIEW',
            role_evidence='Static syntax facets only; imports and filenames do not establish actual numerical use or execution')
        if p.suffix!='.py':
            rec['facet']='POWERSHELL_BODY_PENDING';rows.append(rec);continue
        tree=ast.parse(raw.decode('utf-8-sig'));imports=set();calls=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):imports.update(x.name for x in n.names)
            elif isinstance(n,ast.ImportFrom):imports.add(n.module or '')
            elif isinstance(n,ast.Call):calls.append(dict(line=n.lineno,call=ast.unparse(n.func)))
        direct_exec=[x for x in calls if x['call'] in {'exec','eval','compile'}]
        process=[x for x in calls if x['call'].startswith(('subprocess.','os.system','os.popen'))]
        numeric=sorted(m for m in imports if m.split('.')[0] in NUMERIC)
        graphics=sorted(m for m in imports if m.split('.')[0] in GRAPHICS)
        rec.update(imports=sorted(imports),calls=calls,direct_dynamic_code=direct_exec,process_calls=process,
            numeric_library_imports=numeric,graphics_library_imports=graphics,
            facet='DYNAMIC_CODE_BODY_PENDING' if direct_exec else 'NUMERIC_LIBRARY_BODY_PENDING' if numeric else
                'GRAPHICS_LIBRARY_BODY_PENDING' if graphics else 'PROCESS_BODY_PENDING' if process else 'DELEGATED_OR_METADATA_BODY_PENDING')
        rows.append(rec)
    dest=a.out/'CEAROI_PHYS_LOG_lake-residual-role-facets_v1.json'
    summary=dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),files=len(rows),
        facets=dict(Counter(r['facet'] for r in rows)),bytes=sum(r['bytes'] for r in rows),
        direct_dynamic_files=sum(bool(r.get('direct_dynamic_code')) for r in rows),
        process_files=sum(bool(r.get('process_calls')) for r in rows),
        numeric_import_files=sum(bool(r.get('numeric_library_imports')) for r in rows),
        graphics_import_files=sum(bool(r.get('graphics_library_imports')) for r in rows),
        world_cells_read=0,target_executions=0,semantic_completion=False)
    dest.write_text(json.dumps(dict(summary=summary,records=rows),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    cohorts={'process_dynamic':[],'conversation_numeric':[],'root_numeric':[],'lineage_verifiers':[],'metadata_candidates':[],'remaining':[]}
    groups={}
    for row in rows:
        family=re.sub(r'_v\d+$','',Path(row['path']).stem)
        groups.setdefault(family,[]).append(row)
    for family,items in groups.items():
        if any(r['facet']=='DYNAMIC_CODE_BODY_PENDING' for r in items):
            cohorts['process_dynamic'].extend(items)
        elif all(r['facet']=='DELEGATED_OR_METADATA_BODY_PENDING' for r in items):
            cohorts['metadata_candidates'].extend(items)
        elif any(r['facet']=='NUMERIC_LIBRARY_BODY_PENDING' for r in items):
            if 'fit_region' in family or re.search(r'verify_carrand_(native195|northern|floor)_recovery',family):
                cohorts['lineage_verifiers'].extend(items)
            elif len(cohorts['conversation_numeric'])<100:
                cohorts['conversation_numeric'].extend(items)
            elif not family.startswith('verify_') and len(cohorts['root_numeric'])<100:
                cohorts['root_numeric'].extend(items)
            else:cohorts['remaining'].extend(items)
        else:cohorts['remaining'].extend(items)
    assert sum(map(len,cohorts.values()))==len(rows)
    for key,items in cohorts.items():
        (a.out/('CEAROI_PHYS_LOG_lake-cohort_'+key+'_v1.json')).write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    summary['cohorts']={k:len(v) for k,v in cohorts.items()}
    print(json.dumps(summary),flush=True)


if __name__=='__main__':dispatch(main)
