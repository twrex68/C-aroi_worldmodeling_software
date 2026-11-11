"""Run bounded, explicit metadata requests through the existing raw importer."""
from pathlib import Path
import json,os,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[4]
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
deadline=time.monotonic()+cfg['worker_seconds'];results=[]
for asset in cfg['requests']:
    left=min(120,int(deadline-time.monotonic()-40))
    if left<40:break
    name=asset['id'];cat=OUT/(name+'.catalog.json');dest=OUT/name
    with cat.open('x',encoding='utf-8') as f:json.dump(dict(purpose='raw-gis-discovery',max_download_bytes=16*2**20,max_asset_bytes=16*2**20,assets=[asset]),f,indent=2)
    with (WORK/(name+'.log')).open('x') as log:
        p=subprocess.run([sys.executable,'-B',str(ROOT/'v3_new_world/modeling/scripts/c1_etopo_windows_v10.py'),'--raw-gis-catalog',str(cat),'--out',str(dest),'--budget-seconds',str(left),'--raw-windows-https','--raw-response-evidence'],stdout=log,stderr=log)
    m=json.loads((dest/'manifest.json').read_text(encoding='utf-8'))
    results.append(dict(id=name,status='METADATA_RETAINED' if m['download_complete'] else 'FAILED',bytes=m['download_bytes'],failure=m.get('failure'),manifest=str((dest/'manifest.json').relative_to(ROOT))))
with (OUT/'REPORT.json').open('x',encoding='utf-8') as f:
    json.dump(dict(results=results,unattempted=[a['id'] for a in cfg['requests'] if a['id'] not in {r['id'] for r in results}],layouts=0,terrain_attempts=0),f,indent=2);f.flush();os.fsync(f.fileno())
