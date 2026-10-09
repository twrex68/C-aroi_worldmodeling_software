"""Read-only project survey. Writes only this audit package; never imports producers."""
from pathlib import Path
import csv, datetime, hashlib, json, os, shutil, sys
import numpy as np

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
RF = ROOT / 'v3_new_world/modeling/intermediates/rf1'
SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'
for d in ('evidence', 'sources', 'figures', 'prompts'):
    (OUT/d).mkdir(exist_ok=True)

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''): h.update(b)
    return h.hexdigest()

def dump(name,obj):
    (OUT/'evidence'/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')

counts={}; denied=[]; n=0
with (OUT/'evidence/project_file_inventory.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['relative_path','bytes','modified_ns'])
    for base,dirs,files in os.walk(ROOT,onerror=lambda e:denied.append(str(e))):
        dirs[:]=[d for d in dirs if d not in ('.git','node_modules','__pycache__','.python-packages') and Path(base)/d != OUT
                 and 'gis_conversion_pilot' not in d]
        for name in files:
            p=Path(base)/name
            try:
                st=p.stat(); r=p.relative_to(ROOT); w.writerow([r.as_posix(),st.st_size,st.st_mtime_ns]); n+=1
                k=r.parts[0]; counts.setdefault(k,{'files':0,'bytes':0}); counts[k]['files']+=1; counts[k]['bytes']+=st.st_size
            except OSError as e: denied.append(str(e))
dump('inventory_summary.json',dict(time=datetime.datetime.now().astimezone().isoformat(),files=n,groups=counts,unreadable=denied,
     excluded=['this audit','GIS conversion pilot','.git','node_modules','__pycache__','.python-packages'],python=sys.version))

source_names=['c1_s12_medium_chain_v1.py','c1_s12_medium_chain_v2.py','s12_medium_stage_args_v1.json',
 'l3_uplift_field_v23.py','l3_mountain_lem_v39.py','l3_mountain_lem_v40.py','l3_mountain_lem_v41.py',
 'cearoi_erosion_v4.py','cearoi_erosion_v6.py','cearoi_erosion_v7.py','l3_glacial_v5.py','l3_seam_grade_v6.py',
 'l3_plains_stage_v9.py','l3_mountain_interiors_v11.py','l3_drainage_integrity_v5.py','c1_terrain_routing_qa_v4.py',
 'c1_dem_anchors_v1.py','c1_etopo_windows_v1.py','plates_review_v2.py','plates_fjord_review_v1.py',
 'cearoi_f5_metrics_v1.py','cearoi_native_geom_v1.py','cearoi_s12_sheet_geom_v2.py','c1_tracked_run_v2.py']
sources=[SCRIPTS/x for x in source_names]
sources += [ROOT/x for x in ['AGENTS.md','ChatGPT/AGENTS.md','prompts/CEAROI_MASTER_PROMPT_physical.md',
 'CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_S12_HANDOFF_2026-09-26b.md','CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md',
 'CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md','CEAROI_S12_MEDIUM_PREFLIGHT_2026-10-03.md']]
sources += list(ROOT.glob('AUTHOR_RULINGS_2026-10-02_R1*.md'))
source_index=[]
for p in sources:
    if p.exists():
        dest=OUT/'sources'/p.relative_to(ROOT); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
        source_index.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
dump('source_snapshot_index.json',source_index)

args=read(SCRIPTS/'s12_medium_stage_args_v1.json')
dump('recorded_stage_arguments.json',args)
tags={'ela_tarem':'20261001_c2','lp':'20261001_c2','arisca_ulthwain':'20261001_c2','alturasia':'20261001_c2',
 'kal_torith':'20261001_c2','karas_guran':'20261001_r2','kethara':'20261001_r2','kal_ushar':'20261001_c1',
 'maris':'20261001_c1','sironia':'20260929_r1','polnaria':'20260929_v1','farhold_group':'20261001_v2'}
rows=[]; reports={}
for slug,tag in tags.items():
    gen=RF/f'drainage_integrity_{tag}_{slug}'; p=gen/f'{slug}_elev_integrity.npy'
    row=dict(slug=slug,tag=tag,path=p.relative_to(ROOT).as_posix(),exists=p.exists())
    if p.exists():
        z=np.load(p,mmap_mode='r'); sample=np.asarray(z[::32,::32]); row.update(shape=list(z.shape),dtype=str(z.dtype),
            sample_stride=32,sample_percentiles=np.nanpercentile(sample,[0,1,50,95,99,100]).tolist())
    rows.append(row)
    for q in gen.glob('*.json'):
        reports[q.relative_to(ROOT).as_posix()]=read(q)
for gen in RF.glob('*_20261003_m[12]_ela_tarem'):
    for q in gen.glob('*.json'):
        reports[q.relative_to(ROOT).as_posix()]=read(q)
dump('baseline_candidates.json',rows); dump('candidate_and_pilot_reports.json',reports)

et=RF/'etopo2022_windows_20260924_v1'
dump('etopo_manifest.json',read(et/'manifest.json'))
refs=[]
for p in et.glob('*.npz'):
    with np.load(p) as a:
        refs.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),arrays={k:dict(shape=list(a[k].shape),dtype=str(a[k].dtype)) for k in a.files}))
dump('etopo_array_inventory.json',refs)
print(json.dumps(dict(files=n,source_snapshots=len(source_index),reports=len(reports),candidates=rows,etopo=refs[:1],denied=denied),indent=2))
