"""Derive tables from pipeline_metadata_v1, inspect archive filenames and code hashes only."""
from pathlib import Path
import json, hashlib, csv
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parents[1]/'evidence'
d=json.loads((OUT/'pipeline_metadata_v1.json').read_text(encoding='utf8'))
rows=[]
for r in d['candidates']:
    ss=r['stages']; f=ss['F']['report']; i=ss['integrity']['report']; q=ss['QA']['report']
    work=ss['D']['command'][ss['D']['command'].index('--work')+1]
    workname=Path(work).parent.name
    arch=ROOT/'v3_new_world/modeling/intermediates/archive_s12_20260925'/workname/r['slug']
    tiles=list(arch.glob('tile_*.npz'))
    tl=r['stageD']['tile_ledger']
    rows.append(dict(slug=r['slug'],tag=r['tag'],driver=r['driver'],stageC=Path(ss['C']['producer']).name,
       seam=Path(ss['seam']['producer']).name,stageE=Path(ss['E']['producer']).name,stageF=Path(ss['F']['producer']).name,
       integrity=Path(ss['integrity']['producer']).name,iso_mode=r['stageD']['params']['iso_mode'],
       stageD_minutes=round(ss['D']['seconds']/60,2),downstream_minutes=round(sum(v['seconds'] or 0 for k,v in ss.items() if k not in ['C','D'])/60,2),
       plates_and_review_seconds=round(sum(ss.get(k,{}).get('seconds',0) for k in ['plates','review','fjord_review']),1),
       stageF_minutes=round(ss['F']['seconds']/60,2),stageD_green=sum(r['stageD']['gates'].values()),
       stageF_false=[k for k,v in f['gates'].items() if not v],unresolved_pct=round(100*i['after']['unresolved_share_of_land'],4),
       grid_alignment_index=q['grid_alignment']['index'],river_in_valley_share=q['agreement']['river']['in_valley_share'],
       physical_cut_max_m=i['cut']['max'],deltas=len(f['stage'].get('deltas') or []),
       super_rivers_built=sum('valley_length_km' in x for x in f['stage'].get('super_rivers_R97',{}).get('chosen',[])),
       glacial_lowering_p99_m=(ss['E']['report'].get('lowered_m') or {}).get('p99'),
       archive=str(arch.relative_to(ROOT)),archive_found=arch.exists(),archive_tiles=len(tiles),expected_tiles=r['stageD']['tiles'],
       archive_GB=round(sum(p.stat().st_size for p in tiles)/1e9,3),
       largest_tiles_by_recorded_seconds=[{k:t.get(k) for k in ['tile','bbox','tile_px','own_px','steps','seconds','resampled','iso_factor','iso_mode']} for t in sorted(tl,key=lambda t:t['seconds'],reverse=True)[:3]]))
codes=['l3_mountain_lem_v32.py','l3_mountain_lem_v33.py','l3_mountain_lem_v34.py','l3_uplift_field_v20.py','l3_uplift_field_v21.py','l3_seam_grade_v3.py','l3_seam_grade_v4.py','l3_glacial_v2.py','l3_glacial_v3.py','l3_plains_stage_v6.py','l3_plains_stage_v7.py','l3_drainage_integrity_v3.py','l3_drainage_integrity_v4.py','plates_sheet_build_v3.py','plates_review_v1.py','cearoi_erosion_v4.py','cearoi_erosion_v6.py','c1_s12_rollout_v3.sh','c1_s12_rollout_v4.sh']
hashes={}
for name in codes:
    p=ROOT/'v3_new_world/modeling/scripts'/name
    if p.exists(): hashes[str(p.relative_to(ROOT))]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
result={'method':'JSON-derived report counts and original recorded runtimes, not fresh-run benchmarks; filename/size inventory only, not tile content verification','rows':rows,'code_hashes':hashes}
p=OUT/'pipeline_compact_v1.json'
if p.exists(): raise SystemExit('Refusing overwrite')
p.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
for r in rows:
    print(r['slug'], 'archive',r['archive_tiles'],'/',r['expected_tiles'],r['archive_GB'],'GB','super',r['super_rivers_built'],'D / downstream min',r['stageD_minutes'],r['downstream_minutes'])
print('total downstream minutes',sum(x['downstream_minutes'] for x in rows))
print('total render minutes',sum(x['plates_and_review_seconds'] for x in rows)/60)
