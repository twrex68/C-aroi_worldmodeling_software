"""Finish package QA after retaining v1's inline-equation false positive."""
from pathlib import Path
import datetime,hashlib,json,re
BASE=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,ensure_ascii=False)
def main():
    assert not (BASE/'ARTIFACT_MANIFEST.json').exists()
    snap=json.loads((BASE/'sources/SOURCE_SNAPSHOT.json').read_text(encoding='utf-8'))
    altered=[r['captured_path'] for r in snap['files'] if sha(BASE/r['captured_path'])!=r['sha256']]
    links=[];missing=[]
    for p in sorted(BASE.glob('*.md')):
        s=p.read_text(encoding='utf-8')
        s=re.sub(r'`[^`]*`','',s)
        for target in re.findall(r'\]\(([^\n)]+)\)',s):
            if target.startswith(('http:','https:')):continue
            target=target.strip('<>');exists=(p.parent/target.split('#')[0]).resolve().exists()
            links.append({'from':p.name,'target':target,'exists':exists})
            if not exists:missing.append({'from':p.name,'target':target})
    req=json.loads((BASE/'REQUIREMENTS.json').read_text(encoding='utf-8'))
    f=req['fjord_author_requirements'];o=req['fjord_operational_interpretations']
    constants=(f['eligible_selected_fraction']==.4 and f['mouth_bed_relative_to_sea_level_m']==-100
      and f['apply_to_all_branches_of_selected_complex'] is True and f['bed_rise_m']==5
      and f['distance_per_bed_rise_km']==[8,15]
      and o['derived_uninterrupted_100m_rise_distance_km']==[160,300])
    active=(BASE/'HANDOFF_PLAN.md').read_text(encoding='utf-8')
    no_old_profile='3t² - 2t³' not in active and '5, 10 and 20 km' not in active
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    result={'utc':now,'status':'PASS' if not missing and not altered and constants and no_old_profile else 'FAIL',
            'scope':'Document links, captured-source integrity, JSON and key fjord contract consistency; not physical model validation',
            'corrects':'v1 scanner treated an inline-code equation as a link; original failed result is retained',
            'links':links,'missing_links':missing,'source_files':len(snap['files']),'changed_captured_sources':altered,
            'fjord_constants_consistent':constants,'superseded_short_ramp_absent_from_active_plan':no_old_profile}
    put(BASE/'PACKAGE_CHECK_v2.json',result)
    assert result['status']=='PASS',result
    files=[]
    for p in sorted(BASE.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:files.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)})
    put(BASE/'ARTIFACT_MANIFEST.json',{'utc':now,'scope':'This handoff package; excludes manifest itself. Historical audit unchanged.','files':files})
    print(json.dumps({'status':result['status'],'links':len(links),'sources':len(snap['files']),'files':len(files),'bytes':sum(r['bytes'] for r in files)}))
if __name__=='__main__':main()
