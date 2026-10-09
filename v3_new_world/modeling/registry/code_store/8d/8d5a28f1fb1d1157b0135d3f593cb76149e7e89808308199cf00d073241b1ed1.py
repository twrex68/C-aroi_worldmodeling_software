"""Locate authentic frozen source bytes inside existing backups; no extraction."""
import csv, hashlib, json, zipfile
from pathlib import Path

BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[1]
checks=json.loads((BASE/'evidence_v2/preservation_checks.json').read_text())
targets={Path(r['path']).name:r for r in checks if r['source']=='terrain' and r['result']=='CHANGED'}
rows=list(csv.DictReader((BASE/'analysis_v2/project_files.csv').open(encoding='utf-8-sig')))
found=[]
for r in rows:
    p=ROOT/r['path']
    if p.suffix=='.zip':
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                name=n.replace('\\','/').split('/')[-1]
                if name in targets:
                    h=hashlib.sha256(z.read(n)).hexdigest()
                    found.append(dict(target=targets[name]['path'],container=r['path'],member=n,sha256=h,matches_terrain_freeze=h==targets[name]['expected']))
    elif p.name in targets:
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        found.append(dict(target=targets[p.name]['path'],path=r['path'],sha256=h,matches_terrain_freeze=h==targets[p.name]['expected']))
(BASE/'historical_code_locations.json').write_text(json.dumps(found,indent=2),encoding='utf-8')
print(json.dumps([r for r in found if r['matches_terrain_freeze']],indent=2))
