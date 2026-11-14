"""Prepare exact local checks from retained masks and source identities.

Uses gs13 retained imagery bounds and gc13 frozen structure tables; no source
selection by metric improvement, terrain generation or styled rendering.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from pyproj import Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gp=R/'ChatGPT/world_model/evidence/gs13/decisions_r1/out/REPORT.json';cp=R/'ChatGPT/world_model/evidence/gc13/canterbury_r3/out/REPORT.json'
g,c=read(gp),read(cp);requests=[]
for w in g['remaining_registered_fan_windows']:
    x,y,width,height=w['image_window'];left=476075+x*10;top=4142100-y*10
    requests.append(dict(id=f"fan_{w['objectid']}",row=w['row'],col=w['col'],objectid=w['objectid'],bbox=[left,top-height*10,left+width*10,top],crs='EPSG:25830',width=width*5,height=height*5,spacing_m=2))
tx=Transformer.from_crs(32759,4326,always_xy=True)
w=[r for r in c['windows'] if r['component']==232]
geo=sorted({v for r in w for v in r['intersections']['geology']});folds=sorted({v for r in w for v in r['intersections']['folds']})
out=dict(inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (gp,cp)],guadix=requests,
    canterbury=dict(windows=w,centres_lon_lat=[list(tx.transform(*r['centre'])) for r in w],
        geology=[dict(id=f['id'],properties=f['properties']) for f in c['intersecting_features']['geology'] if f['id'] in geo],
        folds=[dict(id=f['id'],properties=f['properties']) for f in c['intersecting_features']['folds'] if f['id'] in folds]),
    source_admissions=0,layout_count=0,terrain_attempts=0)
(a.out/'FOCUS.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out['canterbury'],indent=2))
