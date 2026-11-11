"""Reuse complete checked exports and retry only interrupted source requests."""
from pathlib import Path
import hashlib,json
p=Path(__file__).parent;s=(p/'district_queensland_arcgis_20261110.py').read_text(encoding='utf-8')
s=s.replace("def fetch(name,url,per=16*2**20):\n    left=", """def fetch(name,url,per=16*2**20):
    prior=B/'district_queensland_samples_20261110/out'/name;pm=prior/'manifest.json';can_reuse=pm.exists()
    if name.endswith('_export'):
        dm=prior.with_name(name.removesuffix('_export')+'_dem')/'manifest.json';can_reuse=can_reuse and dm.exists() and read(dm).get('download_complete',False)
    if can_reuse:
        m=read(pm)
        if m.get('download_complete'):
            assert m['assets'][0]['url']==url;archive=prior/'raw_gis_assets.zip'
            with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==m['archive_sha256']
            with zipfile.ZipFile(archive) as z:data=z.read(m['assets'][0]['member'])
            assert hashlib.sha256(data).hexdigest()==m['assets'][0]['sha256']
            save(OUT/(name+'.REUSED.json'),dict(manifest=str(pm.relative_to(ROOT)),manifest_sha256=hashlib.sha256(pm.read_bytes()).hexdigest(),archive_sha256=m['archive_sha256']))
            m['_retained_archive']=str(archive.relative_to(ROOT));return data,m
    left=""")
s=s.replace('    return data,m',"    m['_retained_archive']=str((dest/'raw_gis_assets.zip').relative_to(ROOT))\n    return data,m")
s=s.replace("archive=str((OUT/(token+'_dem/raw_gis_assets.zip')).relative_to(ROOT))","archive=manifest['_retained_archive']")
assert "m['_retained_archive']=str(archive.relative_to(ROOT));return data,m" in s
d=p/'district_queensland_recovery_20261110.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
root=p.parents[3];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025';old=json.loads((b/'district_queensland_samples_20261110/PLAN.json').read_text(encoding='utf-8-sig'));old.update(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_queensland_recovery_20261110',worker_seconds=500,ids=['darling_downs_plain','wallum_wide_bay'])
out=b/'district_queensland_recovery_20261110';out.mkdir();(out/'PLAN.json').write_text(json.dumps(old,indent=2),encoding='utf-8')
print(hashlib.sha256(d.read_bytes()).hexdigest())
