"""Read source text only: exact AST/constant deltas and package evidence."""
import ast
import configparser
import csv
import hashlib
import json
import re
import tomllib
from collections import Counter,defaultdict
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
STATE_PATH=Path(__file__).with_name('CEAROI_PHYS_LOG_source-review-states_v1.json')
STATE_POLICY=json.loads(STATE_PATH.read_text(encoding='utf-8'))
FULL=set(STATE_POLICY['full_body_aliases'])
NUMERIC={'numpy','scipy','numba','rasterio','osgeo','landlab','sympy','xarray'}


def sha(raw):return hashlib.sha256(raw).hexdigest()


def digest_ast(node):return sha(ast.dump(node,include_attributes=False).encode('utf-8'))


class TypedConstants(ast.NodeTransformer):
    def visit_Constant(self,node):
        return ast.copy_location(ast.Constant(value='AUDIT_LITERAL_TYPE:'+type(node.value).__name__),node)


def literals(tree):
    result=[]
    for n in ast.walk(tree):
        if not isinstance(n,ast.Constant):continue
        v=n.value;rec=dict(line=n.lineno,column=n.col_offset,type=type(v).__name__)
        if isinstance(v,str):
            rec.update(chars=len(v),value_sha256=sha(v.encode('utf-8')))
            sensitive=bool(re.search(r'X-Amz-|aws_secret|api[_-]?key|password|security.token',v,re.I))
            if len(v)<=512 and not sensitive:rec['value']=v
            else:rec['value_withheld']='long string or possible credential material; exact original source remains at pinned identity'
        elif isinstance(v,(int,float,bool)) or v is None:rec['value']=v
        else:rec['value_repr']=repr(v)
        result.append(rec)
    return result


def resolve_alias(alias,roots):
    root,rel=alias.split(':',1)
    return roots[root]/rel


def source_bytes(aliases,roots,expected):
    failures=[]
    order=sorted(aliases,key=lambda s:('obligations-registry' not in s,'code_store' in s,'source_snapshot' in s,len(s)))
    for alias in order:
        p=resolve_alias(alias,roots)
        try:
            raw=p.read_bytes()
            if sha(raw)!=expected:failures.append(dict(path=str(p),state='CURRENT_BYTES_DIFFER'));continue
            return p,raw,failures
        except OSError as exc:failures.append(dict(path=str(p),state=type(exc).__name__))
    return None,None,failures


def package_metadata(path):
    raw=path.read_bytes();text=raw.decode('utf-8-sig');name=path.name
    rec=dict(path=str(path),sha256=sha(raw),bytes=len(raw),reading='STATIC_METADATA_ONLY_NO_TARGET_EXECUTION')
    if name=='pyproject.toml':
        d=tomllib.loads(text);p=d.get('project',{});poetry=d.get('tool',{}).get('poetry',{})
        rec.update(name=p.get('name',poetry.get('name')),version=p.get('version',poetry.get('version')),build_backend=d.get('build-system',{}).get('build-backend'))
    elif name=='setup.cfg':
        c=configparser.ConfigParser(interpolation=None);c.read_string(text)
        rec.update(name=c.get('metadata','name',fallback=None),version=c.get('metadata','version',fallback=None))
    elif name in ('METADATA','PKG-INFO'):
        fields={}
        for line in text.splitlines():
            if not line:break
            k,sep,v=line.partition(':')
            if sep and k in ('Name','Version','License'):fields[k]=v.strip()
        rec.update(name=fields.get('Name'),version=fields.get('Version'),license=fields.get('License'))
    elif name=='setup.py':
        tree=ast.parse(text);found=[]
        for n in ast.walk(tree):
            if not isinstance(n,ast.Call):continue
            call=ast.unparse(n.func)
            if call not in ('setup','setuptools.setup'):continue
            row={}
            for k in n.keywords:
                if k.arg in ('name','version'):
                    try:row[k.arg]=ast.literal_eval(k.value)
                    except (ValueError,TypeError):row[k.arg+'_unresolved_expression']=ast.unparse(k.value)
            found.append(row)
        rec['setup_calls']=found
        if len(found)==1:rec.update({k:v for k,v in found[0].items() if k in ('name','version')})
    rec['recognized_package_name']=bool(isinstance(rec.get('name'),str) and rec['name'].strip())
    rec['manifest_interpretation']='PACKAGE_METADATA_WITH_EXPLICIT_NAME' if rec['recognized_package_name'] else 'NAMED_CANDIDATE_ONLY_NO_PACKAGE_NAME_ESTABLISHED'
    return rec


def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(16_777_216)
    inv=BASE/'combined_r1/out';summary=json.loads((inv/'CEAROI_PHYS_LOG_inventory-summary_v1.json').read_text(encoding='utf-8'))
    roots={r['name']:Path(r['path']) for r in summary['roots']}
    shared=Path(__file__).with_name('CEAROI_PHYS_LOG_code-coverage-map_v1.csv')
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    reviewed={r['sha256'] for r in team if r['semantic_review'] in FULL}
    local=BASE/'lakeclosure_r17/out/CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl'
    for line in local.read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['state']=='DIRECT_BODY_REVIEW':reviewed.add(r['sha256'])
    packages=[];package_errors=[];installed_records=[]
    with (inv/'CEAROI_PHYS_LOG_file-inventory_v1.csv').open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            p=roots[row['root']]/row['path'];name=p.name
            if name=='RECORD' and '.dist-info' in p.as_posix():installed_records.append(p)
            if name not in ('pyproject.toml','setup.cfg','setup.py','METADATA','PKG-INFO'):continue
            if name in ('METADATA','PKG-INFO') and not any(s.endswith(('.dist-info','.egg-info')) for s in p.parts):continue
            try:packages.append(package_metadata(p))
            except (OSError,UnicodeError,ValueError,SyntaxError,configparser.Error) as exc:package_errors.append(dict(path=str(p),error=type(exc).__name__))
    installed={}
    for p in installed_records:
        try:
            with p.open(encoding='utf-8',newline='') as f:
                for row in csv.reader(f):
                    if row and row[0].endswith(('.py','.ps1')):installed[str((p.parent.parent/row[0]).resolve()).lower()]=str(p)
        except (OSError,UnicodeError,csv.Error) as exc:package_errors.append(dict(path=str(p),error=type(exc).__name__))
    with (inv/'CEAROI_PHYS_LOG_source-groups_v1.csv').open(encoding='utf-8-sig',newline='') as f:groups=list(csv.DictReader(f))
    records=[];literal_by_sha={};ast_groups=defaultdict(list);typed_groups=defaultdict(list);fn_groups=defaultdict(list)
    for pos,g in enumerate(groups,1):
        h=g['sha256'];aliases=json.loads(g['all_locations']);p,raw,errors=source_bytes(aliases,roots,h)
        r=dict(sha256=h,aliases=aliases,source_alias_attempt_errors=errors,source_body_review='EXACT_HASH_FULL_BODY_READ' if h in reviewed else 'NOT_ESTABLISHED',
            context_and_runtime='NOT_INFERRED_FROM_EQUIVALENCE',world_cells_read=0)
        if p is None:r['source_state']='PINNED_BYTES_UNAVAILABLE';records.append(r);continue
        r.update(path=str(p),bytes=len(raw),source_state='PINNED_SOURCE_BYTES_READ_FOR_AST_ONLY')
        r['installed_distribution_records']=sorted({installed[str(resolve_alias(s,roots).resolve()).lower()] for s in aliases if str(resolve_alias(s,roots).resolve()).lower() in installed})
        owners=[]
        for m in packages:
            if not m.get('recognized_package_name'):continue
            parent=Path(m['path']).parent
            if any(resolve_alias(s,roots).is_relative_to(parent) for s in aliases):owners.append(m)
        r['package_manifest_evidence']=sorted(owners,key=lambda x:len(Path(x['path']).parts),reverse=True)[:5]
        r['ownership_status']='INSTALLED_DISTRIBUTION_RECORD_MEMBERSHIP' if r['installed_distribution_records'] else 'PROJECT_PACKAGE_MANIFEST_CONTAINMENT' if owners else 'PROJECT_OR_FSTORE_PATH_ONLY_OWNER_UNRESOLVED'
        if p.suffix.lower()!='.py':r['parse_state']='NON_PYTHON_BODY_REQUIRES_DIRECT_OR_LANGUAGE_SPECIFIC_REVIEW';records.append(r);continue
        try:tree=ast.parse(raw.decode('utf-8-sig'))
        except (UnicodeError,SyntaxError,ValueError) as exc:r.update(parse_state=type(exc).__name__,parse_error_line=getattr(exc,'lineno',None));records.append(r);continue
        r.update(parse_state='AST_PARSED_NOT_SEMANTIC_REVIEW',ast_sha256=digest_ast(tree))
        literal_by_sha[h]=literals(tree)
        imports=set();calls=[];functions=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):imports.update(x.name for x in n.names)
            elif isinstance(n,ast.ImportFrom):imports.add(n.module or '')
            elif isinstance(n,ast.Call):calls.append(ast.unparse(n.func))
            elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                fh=digest_ast(n);functions.append(dict(name=n.name,line=n.lineno,end=n.end_lineno,ast_sha256=fh));fn_groups[fh].append(dict(source=h,name=n.name,line=n.lineno,reviewed=h in reviewed))
        r.update(imports=sorted(imports),numeric_import_facets=sorted(x for x in imports if x.split('.')[0] in NUMERIC),
            dynamic_calls=[x for x in calls if x in ('exec','eval','compile','importlib.import_module','__import__')],functions=functions,
            literal_count=len(literal_by_sha[h]),literal_values_sha256=sha(json.dumps(literal_by_sha[h],sort_keys=True,ensure_ascii=False).encode('utf-8')))
        typed=TypedConstants().visit(tree);r['typed_literal_ast_sha256']=digest_ast(typed)
        ast_groups[r['ast_sha256']].append(h);typed_groups[r['typed_literal_ast_sha256']].append(h);records.append(r)
        if pos%500==0:print(json.dumps(dict(source_records=pos,total=len(groups))),flush=True)
    by_sha={r['sha256']:r for r in records}
    with (a.out/'CEAROI_PHYS_LOG_broader-literal-deltas_v1.jsonl').open('w',encoding='utf-8') as f:
        for sig,members in typed_groups.items():
            baseline=min(members,key=lambda h:(h not in reviewed,len(by_sha[h]['path']),by_sha[h]['path']))
            base=literal_by_sha[baseline]
            for h in members:
                row=by_sha[h];row['typed_literal_baseline']=dict(sha256=baseline,path=by_sha[baseline]['path'],full_body_reviewed=baseline in reviewed)
                old=literal_by_sha[h];assert len(old)==len(base)
                changes=[dict(index=i,before=b,after=v) for i,(b,v) in enumerate(zip(base,old)) if {k:x for k,x in b.items() if k not in ('line','column')}!={k:x for k,x in v.items() if k not in ('line','column')}]
                row['literal_delta_count']=len(changes)
                if changes:f.write(json.dumps(dict(sha256=h,baseline_sha256=baseline,changes=changes,scientific_equivalence='NOT_ESTABLISHED_BY_TYPED_LITERAL_TEMPLATE'),ensure_ascii=False)+'\n')
    for r in records:
        matches=ast_groups.get(r.get('ast_sha256'),[]);closed=[h for h in matches if h in reviewed]
        r['exact_ast_reviewed_baselines']=closed
        r['syntax_relation']='EXACT_AST_MATCH_REVIEWED_BASELINE_CONTEXT_STILL_SEPARATE' if closed and r['sha256'] not in reviewed else 'DIRECT_REVIEWED_BYTES' if r['sha256'] in reviewed else 'NO_EXACT_REVIEWED_MODULE_AST_BASELINE'
    for filename,rows in (('broader-source-equivalence',records),('broader-function-groups',[dict(ast_sha256=h,members=v,reviewed_body_member=any(x['reviewed'] for x in v)) for h,v in fn_groups.items()]),('broader-package-evidence',packages)):
        with (a.out/('CEAROI_PHYS_LOG_'+filename+'_v1.jsonl')).open('w',encoding='utf-8') as f:
            for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    result=dict(inventory_unique_identities=len(groups),source_records=len(records),complete_enumerated_identity_processing=len(records)==len(groups),
        source_states=dict(Counter(r['source_state'] for r in records)),parse_states=dict(Counter(r.get('parse_state','NOT_PARSED') for r in records)),
        syntax_relations=dict(Counter(r['syntax_relation'] for r in records)),ownership_states=dict(Counter(r.get('ownership_status','UNAVAILABLE') for r in records)),
        exact_module_ast_groups=len(ast_groups),typed_literal_ast_groups=len(typed_groups),exact_function_ast_groups=len(fn_groups),
        package_manifests=len(packages),installed_record_files=len(installed_records),package_errors=package_errors,
        shared_map_sha256=sha(shared.read_bytes()),fully_read_identity_hashes=len(reviewed),world_cells_read=0,target_imports=0,target_executions=0,
        all_code_semantic_review_complete=False,limitation='AST equality preserves code syntax only. Typed-literal equivalence is an assignment aid, not physical equivalence; numeric/string changes, imported/global context, source introspection, registration, execution and acceptance remain separate.',
        inventory_exclusions=summary['exclusions'])
    (a.out/'CEAROI_PHYS_LOG_broader-equivalence-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('inventory_exclusions','package_errors')}),flush=True)


if __name__=='__main__':dispatch(main)
