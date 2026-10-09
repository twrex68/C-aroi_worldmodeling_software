"""Read-only inventory of the eleven F67 candidates; saves compact, sourced metadata.
No terrain arrays are loaded. Parent directory and source paths are recorded.
"""
from pathlib import Path
import json, hashlib, datetime

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / 'evidence'
RF = ROOT/'v3_new_world/modeling/intermediates/rf1'
CAND = {'ela_tarem':'r1','lp':'r1','kethara':'r1','karas_guran':'v1','kal_ushar':'v1','arisca_ulthwain':'r1','sironia':'r1','kal_torith':'r1','polnaria':'v1','alturasia':'v1','maris':'v1'}
stages = {'C':'uplift_field','D':'mountain_lem','seam':'seam_grade','E':'glacial','F':'heights_v17','integrity':'drainage_integrity','QA':'routing_qa','plates':'plates_v17','review':'plates_review','fjord_review':'plates_fjord_review'}
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
records=[]
for slug,suffix in CAND.items():
    tag='20260929_'+suffix
    d=RF/f'mountain_lem_{tag}_{slug}'
    dr=read(d/'report.json')
    rec={'slug':slug,'tag':tag,'driver':dr['producer'],'source':str((d/'report.json').relative_to(ROOT)),
         'stageD':{k:dr[k] for k in ['field','partition','window','step_km','params','domain_px','groups','tiles','steps','seconds','gates','hill_at_cap_share'] if k in dr}, 'stages':{}}
    rec['stageD']['summary_keys']=list(dr)
    for key in ['tile_ledger','small_cell_case_v31','hill_headroom_v32','iso_inverse_v33','family_scores','range_mean_m']:
        if key in dr: rec['stageD'][key]=dr[key]
    for stage,prefix in stages.items():
        sd = (RF/dr['field']) if stage=='C' else RF/f'{prefix}_{tag}_{slug}'
        pr=sd/'PROVENANCE.json'
        if not pr.exists(): continue
        p=read(pr); r=p['run']
        rec['stages'][stage]={'generation':sd.name,'provenance':str(pr.relative_to(ROOT)), 'sha256':hashlib.sha256(pr.read_bytes()).hexdigest(),
                              'producer':r['command'][0],'seconds':r.get('seconds'),'command':r['command'],'return_code':r.get('return_code'),'written':p.get('written')}
        if stage in ['F','integrity','QA','E','seam']:
            fn={'F':f'{slug}_heights_v17.json','integrity':'integrity.json','QA':'routing_qa.json','E':'report.json','seam':'seam_grade_report.json'}[stage]
            jp=sd/fn
            if jp.exists():
                obj=read(jp); rec['stages'][stage]['report_source']=str(jp.relative_to(ROOT)); rec['stages'][stage]['report_keys']=list(obj)
                # Preserve small reports in evidence so later reasoning can be reconstructed.
                rec['stages'][stage]['report']=obj
    records.append(rec)
OUT.mkdir(parents=True,exist_ok=True)
output={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'producer':str(Path(__file__).relative_to(ROOT)),'root':str(ROOT),'basis':'F67 candidate table; direct provenance and JSON reports; no arrays read','candidates':records}
path=OUT/'pipeline_metadata_v1.json'
if path.exists(): raise SystemExit('Refusing overwrite: '+str(path))
path.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
for r in records:
    s=r['stages']; print(r['slug'],r['driver'],round(s['D']['seconds']/60,1), 'min D', 'downstream',round(sum(v['seconds'] or 0 for k,v in s.items() if k not in ['C','D'])/60,1),'min', 'gates', r['stageD']['gates'])
print(path)
