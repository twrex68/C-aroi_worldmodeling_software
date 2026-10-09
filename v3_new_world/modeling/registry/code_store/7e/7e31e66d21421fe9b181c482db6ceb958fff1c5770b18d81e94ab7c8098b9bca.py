"""Capture consulted sources and verify/hash this planning package. No physical work."""
from pathlib import Path
import datetime,hashlib,json,re

BASE=Path(__file__).resolve().parents[1]
ROOT=Path(__file__).resolve().parents[4]
FILES=[
 'prompts/CEAROI_MASTER_PROMPT_physical.md','AGENTS.md','ChatGPT/AGENTS.md',
 'CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_S12_HANDOFF_2026-09-26b.md',
 'AUTHOR_RULINGS_2026-10-01_R107.md','AUTHOR_RULINGS_2026-10-01_R108.md',
 'AUTHOR_RULINGS_2026-09-25_R95_R97.md','AUTHOR_DECISION_QUEUE.md',
 'CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md',
 'CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md',
 'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md',
]
FILES += ['v3_new_world/modeling/scripts/'+n for n in [
 'c1_s12_rollout_v5.sh','l3_mountain_lem_v33.py','l3_mountain_lem_v34.py',
 'l3_uplift_field_v21.py','l3_seam_grade_v4.py','l3_glacial_v3.py',
 'l3_plains_stage_v7.py','l3_drainage_integrity_v4.py',
 'cearoi_erosion_v4.py','cearoi_erosion_v6.py','cearoi_s12_sheet_geom_v2.py',
 'l3_sea_cliff_collapse_v1.py','c1_sea_cliff_check_v2.py',
 'plates_fjord_review_v1.py','plates_review_v2.py','plates_sheet_build_v4.py']]

def digest(data):return hashlib.sha256(data).hexdigest()
def write_json(p,data):
    with p.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2,ensure_ascii=False)

def main():
    assert not (BASE/'ARTIFACT_MANIFEST.json').exists()
    missing_sources=[x for x in FILES if not (ROOT/x).is_file()]
    assert not missing_sources,missing_sources
    sources=BASE/'sources';sources.mkdir(exist_ok=False)
    rows=[]
    for i,rel in enumerate(FILES,1):
        p=ROOT/rel;before=p.stat();data=p.read_bytes();after=p.stat()
        q=sources/f'{i:02d}_{p.name}';q.write_bytes(data)
        rows.append({'project_path':rel,'captured_path':str(q.relative_to(BASE)).replace('\\','/'),
                     'sha256':digest(data),'bytes':len(data),'mtime_ns':after.st_mtime_ns,
                     'unchanged_during_read':before.st_mtime_ns==after.st_mtime_ns and before.st_size==after.st_size})
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
    write_json(sources/'SOURCE_SNAPSHOT.json',{'utc':utc,'scope':'Source evidence only; refresh live selected inputs before physical work','files':rows})
    missing=[];links=[]
    for p in sorted(BASE.glob('*.md')):
        s=p.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^\n)]+)\)',s):
            if target.startswith(('http:','https:')):continue
            target=target.strip('<>');dest=(p.parent/target.split('#')[0]).resolve()
            links.append({'from':p.name,'target':target,'exists':dest.exists()})
            if not dest.exists():missing.append({'from':p.name,'target':target})
    req=json.loads((BASE/'REQUIREMENTS.json').read_text(encoding='utf-8'))
    f=req['fjord_author_requirements'];o=req['fjord_operational_interpretations']
    constants_ok=(f['eligible_selected_fraction']==.4 and f['mouth_bed_relative_to_sea_level_m']==-100
      and f['apply_to_all_branches_of_selected_complex'] is True and f['bed_rise_m']==5
      and f['distance_per_bed_rise_km']==[8,15]
      and o['derived_uninterrupted_100m_rise_distance_km']==[160,300])
    active=(BASE/'HANDOFF_PLAN.md').read_text(encoding='utf-8')
    superseded_formula_absent='3t² - 2t³' not in active and '5, 10 and 20 km' not in active
    result={'utc':utc,'status':'PASS' if not missing and constants_ok and superseded_formula_absent else 'FAIL',
            'scope':'Document links, JSON syntax, key contract constants and superseded-profile removal; no physical implementation testing',
            'source_files':len(rows),'sources_stable_during_read':all(r['unchanged_during_read'] for r in rows),
            'active_markdown_links':links,'missing_links':missing,
            'fjord_constants_consistent':constants_ok,'superseded_short_ramp_removed_from_active_plan':superseded_formula_absent}
    write_json(BASE/'PACKAGE_CHECK.json',result)
    assert result['status']=='PASS',result
    files=[]
    for p in sorted(BASE.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            data=p.read_bytes();files.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'bytes':len(data),'sha256':digest(data)})
    write_json(BASE/'ARTIFACT_MANIFEST.json',{'utc':utc,'scope':'This handoff only; original audit manifest retained unchanged; excludes this manifest itself','files':files})
    print(json.dumps({'status':result['status'],'sources':len(rows),'links':len(links),'files':len(files),
                      'bytes':sum(x['bytes'] for x in files),'sources_stable':result['sources_stable_during_read']}))

if __name__=='__main__':main()
