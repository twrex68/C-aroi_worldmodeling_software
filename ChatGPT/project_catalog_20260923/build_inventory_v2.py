"""Read-only project inventory; writes only to a NEW output directory.

Stdlib only. No model imports/solves and no moves/deletes. Excludes runtime internals
explicitly; records traversal errors. Categories are navigation hints, not authority.
Prior work: c1_s10_preservation_manifest_v1.py (S10 only), reference image inventories
(image subsets only). This supplies the requested whole-project metadata inventory.
"""
import argparse, ast, csv, hashlib, json, os
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RF = 'v3_new_world/modeling/intermediates/rf1/'
EXCLUDED = {'.git', '.python-packages', 'node_modules', '.venv', 'venv'}

def category(s):
    p=Path(s); n=p.name.lower(); top=p.parts[0].lower()
    if '__pycache__' in p.parts: return 'runtime cache'
    if top in ('_archive-legacy','backups'): return 'existing archive or backup'
    if n.startswith('author_rulings') or n.startswith('author_') or top=='canon_final': return 'author canon and decisions'
    if top=='prompts' or n=='agents.md' or top=='guidelines': return 'prompts and instructions'
    if 'folio' in n or 'goals' in n or 'scope' in n or 'outline' in n: return 'objectives and folios'
    if top in ('reference','references'): return 'references'
    if top in ('novel','ttrpg','wiki-notes'): return 'other authoring tracks'
    if p.suffix.lower() in ('.py','.ps1','.sh','.js','.html','.css','.toml','.yaml','.yml'): return 'scripts models code and configuration'
    if p.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.tif','.tiff','.svg','.pdf'): return 'image references and outputs'
    if p.suffix.lower() in ('.npz','.npy','.csv','.tsv','.json','.geojson','.xlsx','.xls'): return 'data and machine records'
    if any(x in n for x in ('audit','log','record','handoff','state','manifest','validation','report')): return 'audits logs and state'
    if 'derivation' in p.parts: return 'derivations'
    if p.suffix.lower() in ('.md','.txt','.docx'): return 'notes plans and documentation'
    return 'other'

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''): h.update(b)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--output',required=True); args=ap.parse_args()
    out=ROOT/args.output
    out.mkdir(parents=True,exist_ok=False)
    rows=[]; errors=[]; skipped=[]; dirs=[]
    for base, ds, fs in os.walk(ROOT,onerror=lambda e:errors.append(str(e))):
        bp=Path(base); rel=bp.relative_to(ROOT).as_posix()
        ds.sort(); fs.sort(); dirs.append(rel)
        for d in ds[:]:
            dp=bp/d
            if d in EXCLUDED or dp==out or dp.is_symlink():
                ds.remove(d); skipped.append(dp.relative_to(ROOT).as_posix())
        for n in fs:
            p=bp/n
            try:
                native=Path('\\\\?\\'+str(p)) if os.name=='nt' else p
                st=native.stat(); s=p.relative_to(ROOT).as_posix()
                rows.append(dict(path=s,bytes=st.st_size,modified_utc=datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),category=category(s),extension=p.suffix.lower()))
            except OSError as e: errors.append(str(e))
    def write_csv(name,data,fields):
        with (out/name).open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)
    write_csv('files.csv',rows,['path','bytes','modified_utc','category','extension'])
    groups=defaultdict(lambda:[0,0])
    for r in rows:
        parts=r['path'].split('/')
        for i in range(1,len(parts)):
            k='/'.join(parts[:i]); groups[k][0]+=1; groups[k][1]+=r['bytes']
    fr=[dict(path=k,files=v[0],bytes=v[1]) for k,v in sorted(groups.items())]
    write_csv('folders.csv',fr,['path','files','bytes'])
    docs=[]; scripts=[]
    for r in rows:
        p=ROOT/r['path']
        if p.suffix.lower() in ('.md','.txt') and r['bytes']<2_000_000:
            try:
                t=p.read_text(encoding='utf-8-sig',errors='replace')
                hs=[x.strip() for x in t.splitlines() if x.startswith('#')]
                docs.append({**r,'title':hs[0] if hs else '', 'headings':' | '.join(hs)})
            except OSError as e: errors.append(str(e))
        if p.suffix=='.py':
            try:
                t=p.read_text(encoding='utf-8-sig'); tree=ast.parse(t)
                imports=[]; literals=[]
                for node in ast.walk(tree):
                    if isinstance(node,ast.Import): imports.extend(a.name for a in node.names)
                    if isinstance(node,ast.ImportFrom) and node.module: imports.append(node.module)
                    if isinstance(node,ast.Constant) and isinstance(node.value,str) and len(node.value)<500:
                        v=node.value
                        if any(x in v for x in ('rf1','202609','cearoi_model','C:\\Users','C:/Users','.npz','.npy','FREEZE_')): literals.append(v)
                scripts.append(dict(path=r['path'],lines=len(t.splitlines()),docstring=ast.get_docstring(tree),imports=sorted(set(imports)),path_literals=sorted(set(literals))))
            except (OSError,SyntaxError,UnicodeError) as e: errors.append(f'AST {p}: {e}')
    write_csv('documents.csv',sorted(docs,key=lambda r:r['modified_utc'],reverse=True),['path','bytes','modified_utc','category','extension','title','headings'])
    (out/'scripts.json').write_text(json.dumps(scripts,indent=2,ensure_ascii=False),encoding='utf-8')
    summary=dict(captured_utc=datetime.now(timezone.utc).isoformat(),root=str(ROOT),files=len(rows),bytes=sum(r['bytes'] for r in rows),empty_directories=[d for d in dirs if d not in groups and d!='.'],excluded=skipped,errors=errors,categories=dict(Counter(r['category'] for r in rows)),top_folders=[r for r in fr if '/' not in r['path']],largest_files=sorted(rows,key=lambda r:r['bytes'],reverse=True)[:25])
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    # Verify existing preservation records without importing their producer or rewriting them.
    checks=[]; cache={}
    sources=[('S10','v3_new_world/modeling/logs/S10_PRESERVATION_MANIFEST_2026-09-22.json'),('climate',RF+'climate_stage_freeze_20260922_v15.json'),('terrain',RF+'detail_stage_freeze_20260921_v7.json')]
    for label,s in sources:
        doc=json.loads((ROOT/s).read_text(encoding='utf-8-sig'))
        entries=doc.get('entries')
        if entries is None: entries=[dict(path=k,sha256=v) for vals in doc['files'].values() for k,v in vals.items()]
        for e in entries:
            k=e['path'].replace('\\','/'); p=ROOT/k
            try:
                actual=cache.get(k)
                if actual is None: actual=cache[k]=digest(p)
                checks.append(dict(source=label,path=k,result='match' if actual==e['sha256'] else 'CHANGED',expected=e['sha256'],actual=actual))
            except OSError as er: checks.append(dict(source=label,path=k,result='MISSING_OR_UNREADABLE',error=str(er)))
    (out/'preservation_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps({k:summary[k] for k in ('files','bytes','categories','top_folders','excluded','errors')},indent=2))
    print('Hash checks:',dict(Counter((r['source'],r['result']) for r in checks)))

if __name__=='__main__': main()
