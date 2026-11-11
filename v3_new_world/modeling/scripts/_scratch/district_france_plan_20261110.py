"""Resolve official 5 m RGE ALTI packages for the approved French footprints."""
from pathlib import Path
import json,xml.etree.ElementTree as ET,re
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_france_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
parts=[B/'district_europe_metadata_20261110/out/france_download/france_download_https/response.bin']
for n in range(2,9):
    campaign='district_quota_retry_metadata_20261110' if n in (2,7,8) else 'district_europe_followup_20261110'
    parts.append(B/campaign/f'out/france_page_{n}/france_page_{n}_https/response.bin')
ns={'a':'http://www.w3.org/2005/Atom'};catalog={}
for part in parts:
    for item in ET.fromstring(part.read_bytes()).findall('a:entry',ns):
        title=item.findtext('a:title',namespaces=ns)
        if '_5M_ASC_' in title:
            dept=re.search(r'_(D[0-9AB]+)_',title).group(1);catalog[dept]=dict(title=title,url=item.findtext('a:id',namespaces=ns),catalogue=str(part.relative_to(ROOT)))
# Departments are discovery selections. Native tile bounds, not these labels,
# control the retained window. Cross-border gaps are never silently filled.
binding={'beauce':['D028','D045','D078','D091'],'landes_gascony':['D040'],'cerdanya':['D066','D009'],'ecrins':['D005','D038'],'upper_tarentaise':['D073'],'bauges':['D073','D074','D038'],'corsica_interior':['D02A','D02B'],'reunion':['D974'],'mayotte':['D976'],'martinique':['D972'],'basse_terre':['D971'],'marie_galante':['D971'],'ile_d_oleron':['D017']}
requests=[dict(id=dept,url=catalog[dept]['url'],package=catalog[dept]['title'],catalogue=catalog[dept]['catalogue']) for dept in sorted({d for ds in binding.values() for d in ds})]
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_france_packages_20261110',worker_seconds=650,requests=requests,binding=binding)
(OUT/'PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
