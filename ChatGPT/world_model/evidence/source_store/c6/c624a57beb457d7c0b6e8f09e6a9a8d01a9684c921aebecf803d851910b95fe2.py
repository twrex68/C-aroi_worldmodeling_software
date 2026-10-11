import ast
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import build_carrand_estuary_review_v1 as build
from carrand_bounded_job_v1 import PKG,run,write_new_json,file_identity,ROOT
def worker(report):
 tree=ast.parse(Path(build.__file__).read_text(encoding='utf-8'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='worker');end=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.If) and 'guide_wet.all' in ast.unparse(n.test));env=dict(build.__dict__,report=report);exec(compile(ast.Module(body=fn.body[:end],type_ignores=[]),build.__file__,'exec'),env)
 wet=env['wet'];east=env['east'];north=env['north'];curve=env['curve'];bad=~env['guide_wet'];rows=[]
 for n in [-30,0,27,50,75,100,150,200,223,250,300]:
  ids=np.flatnonzero(wet[int(round(n-env['ymin']))]);parts=np.split(ids,np.where(np.diff(ids)>1)[0]+1);rows.append(dict(north_km=n,water_intervals_east_km=[[float(east[q[0]]),float(east[q[-1]])] for q in parts if len(q)]))
 rgb=np.full((*wet.shape,3),(218,212,190),np.uint8);rgb[wet]=(115,187,210);im=Image.fromarray(rgb[::-1]).resize((660,1170));d=ImageDraw.Draw(im);xy=lambda q:((q[0]+30)*3,(320-q[1])*3);d.line([xy(q) for q in curve],fill='white',width=3)
 for q in curve[bad][::10]:x,y=xy(q);d.ellipse((x-3,y-3,x+3,y+3),fill='red')
 for r in rows:d.text((4,(320-r['north_km'])*3),str(r['north_km']),font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17),fill='black')
 out=report.parent/'ESTUARY_GEOMETRY_DIAGNOSTIC_v1.png';im.save(out)
 write_new_json(report,dict(passed=True,water_rows=rows,invalid_guide_samples=int(bad.sum()),invalid_bounds_en_km=[curve[bad].min(0).tolist(),curve[bad].max(0).tolist()],plate=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),scope='Read-only diagnosis of the rejected first estuary proposal.'))
if __name__=='__main__':raise SystemExit(run(__file__,PKG/'profiles/carrand_estuary_review_v1.json',worker,extra_sources=(Path(build.__file__),)))
