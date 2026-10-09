"""Catalog evidence from metadata/static source inspection; never imports model code."""
import ast, csv, hashlib, io, json, os, struct, zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE=Path(__file__).resolve().parent
OUT=BASE/'analysis_v2'
RF='v3_new_world/modeling/intermediates/rf1/'
SCRIPTS='v3_new_world/modeling/scripts/'

def read(s): return json.loads((ROOT/s).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
def csvout(name,rows,fields):
    with (OUT/name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=False)
    rows=list(csv.DictReader((BASE/'evidence_v2/files.csv').open(encoding='utf-8-sig')))
    rows=[r for r in rows if not r['path'].startswith('ChatGPT/project_catalog_20260923/')]
    for r in rows:r['bytes']=int(r['bytes'])
    freeze=read(RF+'climate_stage_freeze_20260922_v15.json')
    terrain=read(RF+'detail_stage_freeze_20260921_v7.json')
    direct={e['path'].replace('\\','/'):e for e in freeze['entries']}
    frozen={p.replace('\\','/'):g for g,es in terrain['files'].items() for p in es}
    gen_protected={str(Path(p).parent).replace('\\','/') for p in direct if p.startswith(RF)}
    protected_extra=['heights_v15_20260921_v1','heights_v14_20260921_v2','heights_v14_20260920_v1','heights_v13_20260920_v3','heights_v13_20260920_v4','heights_v13_20260921_v5','heights_v12_20260919_v4','c1','polnaria_20260918_v4','polnaria_20260918_v5','polnaria_world_20260919_v3','partition_20260920_v3','partition_20260920_v4','districts_20260920_v7','districts_20260920_v8','districts_20260920_v9','districts_20260920_v10','opstruct_20260920_v1','drainage_graph_20260920_v1','drainage_graph_20260921_v2','authored_drainage_v2','glacial_overlay_20260920_v1','marine_proofs_20260921_v1','detail_cases_20260920_v1','detail_round2_20260920_v1']
    protected_extra += ['l4_thermal_core_20260922_v3_sth','l4_air2d_20260922_v3_r69_w4','l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065']
    gen_protected.update(RF+g for g in protected_extra)
    for r in rows:
        p=r['path'];g='/'.join(p.split('/')[:5]) if p.startswith(RF) and len(p.split('/'))>5 else ''
        if p in direct: status='CURRENT_FREEZE_ENTRY';reason=direct[p]['name']+'; climate freeze v15'
        elif p in frozen:status='TERRAIN_FREEZE_MEMBER';reason=frozen[p]+'; detail freeze v7 (two code hashes changed)'
        elif g in gen_protected:status='KEEP_AVAILABLE_SUPPORT';reason='current generation bundle or conservative ancestry/review safeguard'
        elif p.startswith(('_archive-legacy/','backups/','reference/data-archive/')):status='EXISTING_ARCHIVE';reason='historical preservation; folder name is not deletion permission'
        elif '__pycache__' in p.split('/'):status='RUNTIME_CACHE_REVIEW';reason='not primary source; no deletion authorized'
        else:status='INDEXED_NOT_ADJUDICATED';reason='use curated index and archive proposal; absence from a freeze does not prove redundancy'
        r.update(status=status,status_basis=reason)
    csvout('project_files.csv',rows,['path','bytes','modified_utc','category','extension','status','status_basis'])
    # Local static imports. Ambiguous matches retained rather than guessed away.
    ss=read('ChatGPT/project_catalog_20260923/evidence_v2/scripts.json')
    ss=[s for s in ss if not s['path'].startswith('ChatGPT/project_catalog_20260923/')]
    mods=defaultdict(list)
    for s in ss:mods[Path(s['path']).stem].append(s['path'])
    graph=defaultdict(set);edges=[]
    for s in ss:
        for m in s['imports']:
            candidates=mods.get(m.split('.')[0],[])
            siblings=[p for p in candidates if Path(p).parent==Path(s['path']).parent]
            for dest in (siblings or candidates):
                graph[s['path']].add(dest);edges.append(dict(source=s['path'],import_name=m,target=dest,resolution='sibling' if siblings else 'name_candidate'))
    csvout('local_imports.csv',edges,['source','import_name','target','resolution'])
    seeds=[SCRIPTS+n for n in ['c1_world_stitch_v1.py','c1_physics_mask_v1.py','c1_bathymetry_stageb_v7.py','c1_bathymetry_gates_v4.py','c1_l5_winds_v6.py','c1_l4_ocean_repointed_v7.py','c1_l4_thermal_core_v3.py','c1_l4_ocean_ebm_couple_v3.py','c1_l4_air2d_v4.py','c1_l6_precip_v8.py','c1_l7_koppen_v3.py','c1_climate_stage_freeze_v5.py','l3_sil_craters_v1.py','cearoi_districts_loader_v1.py']]
    seeds += [SCRIPTS+n for n in ['l3_heights_v13_v1.py','l3_detail_sheets_v1.py','l3_lp_repilot_v1.py','c1_polnaria_to_world_v3.py','c1_final_rechecks_v1.py','cearoi_channels_v1.py','c1_koppen_plate_v1.py']]
    seeds += [p for p in frozen if p.endswith('.py')]
    closure=set();todo=list(seeds)
    while todo:
        s=todo.pop()
        if s in closure:continue
        closure.add(s);todo.extend(graph[s])
    dump('selected_code_closure.json',dict(method='AST import names only; not a full dynamic, data, subprocess or history dependency graph',seeds=sorted(set(seeds)),paths=sorted(closure),details=[s for s in ss if s['path'] in closure]))
    # Each direct RF generation remains separately locatable, including earlier experiments.
    gens=defaultdict(list)
    for r in rows:
        tail=r['path'][len(RF):] if r['path'].startswith(RF) else ''
        if '/' in tail:gens[tail.split('/')[0]].append(r)
    sm=read('v3_new_world/modeling/logs/S10_PRESERVATION_MANIFEST_2026-09-22.json')
    st_by_gen=defaultdict(set)
    for e in sm['entries']:
        if e.get('category')=='data' and e['path'].startswith(RF):st_by_gen[e['path'][len(RF):].split('/')[0]].add(e.get('status',''))
    gg=[]
    for g,es in sorted(gens.items()):
        marker=ROOT/RF/g/'SUPERSEDED.txt'
        status='KEEP_AVAILABLE_SUPPORT' if RF+g in gen_protected else '; '.join(sorted(st_by_gen[g])) or ('SUPERSEDED_MARKER' if marker.exists() else 'REVIEW_REQUIRED')
        gg.append(dict(path=RF+g,files=len(es),bytes=sum(e['bytes'] for e in es),status=status,report_exists=(ROOT/RF/g/'report.json').exists(),marker=marker.read_text(encoding='utf-8',errors='replace')[:700] if marker.exists() else ''))
    csvout('generations.csv',gg,['path','files','bytes','status','report_exists','marker'])
    # Exact byte-duplicate text/code only, not image or array deduplication.
    buckets=defaultdict(list)
    for r in rows:
        if r['extension'] in ('.md','.txt','.py','.ps1','.sh') and 0<r['bytes']<2_000_000:buckets[r['bytes']].append(r['path'])
    dups=[]
    for size,paths in buckets.items():
        if len(paths)<2:continue
        hs=defaultdict(list)
        for p in paths:hs[sha(ROOT/p)].append(p)
        for h,ps in hs.items():
            if len(ps)>1:dups.append(dict(sha256=h,bytes_each=size,paths=ps,redundant_bytes=size*(len(ps)-1)))
    dump('exact_text_code_duplicates.json',dups)
    archives=[]
    for r in rows:
        if r['extension']=='.zip':
            with zipfile.ZipFile(ROOT/r['path']) as z:
                archives.append(dict(path=r['path'],members=[dict(name=i.filename,bytes=i.file_size,crc=i.CRC) for i in z.infolist()]))
    dump('backup_members.json',archives)
    # Read NPZ headers only, matching schema stored in v15; no array computations.
    schemas=[]
    for e in freeze['entries']:
        if not e['path'].endswith('.npz'):continue
        with zipfile.ZipFile(ROOT/e['path']) as z:
            actual={}
            for n in z.namelist():
                with z.open(n) as f:
                    magic=f.read(6);version=tuple(f.read(2));num=2 if version==(1,0) else 4
                    length=int.from_bytes(f.read(num),'little');head=ast.literal_eval(f.read(length).decode('latin1').strip())
                    actual[n[:-4]]=dict(shape=list(head['shape']),descr=head['descr'],fortran_order=head['fortran_order'])
        schemas.append(dict(name=e['name'],path=e['path'],expected=e.get('schema'),actual=actual,shape_match=all(k in actual and actual[k]['shape']==v['shape'] for k,v in e.get('schema',{}).items())))
    dump('current_array_headers.json',schemas)
    # External image tree linked by maps/README; metadata only, separate from project totals.
    pic=Path('C:/Users/Zakalwe/Pictures/Cëaroi');external=[];errors=[]
    for base,ds,fs in os.walk(pic,onerror=lambda e:errors.append(str(e))):
        for n in sorted(fs):
            p=Path(base)/n
            try:
                st=Path('\\\\?\\'+str(p)).stat() if os.name=='nt' else p.stat()
                external.append(dict(path=p.as_posix(),bytes=st.st_size))
            except OSError as e:errors.append(str(e))
    csvout('external_image_library.csv',external,['path','bytes'])
    totals=dict(project_files=len(rows),project_bytes=sum(r['bytes'] for r in rows),python_scripts=len(ss),selected_static_code_closure=len(closure),generations=len(gg),exact_duplicate_groups=len(dups),exact_text_code_redundant_bytes=sum(d['redundant_bytes'] for d in dups),external_files=len(external),external_bytes=sum(r['bytes'] for r in external),external_errors=errors,shape_checks={s['name']:s['shape_match'] for s in schemas})
    dump('summary.json',totals);print(json.dumps(totals,indent=2))

if __name__=='__main__':main()
