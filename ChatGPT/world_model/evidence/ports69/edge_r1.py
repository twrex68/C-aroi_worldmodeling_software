from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[3552,5472,4128,5856],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib
from scipy import ndimage as nd
from PIL import Image
E=D.parent;T=E/'tracks15'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p


from receiving import bind,plan_edge
for args in [([0],[1],[1.,2.],[1,1]),([0],[1],[3.,2.],[0,1]),([0,0],[1,2],[3.,2.,1.],[2,2,2])]:
    try:bind(*map(np.asarray,args))
    except ValueError:pass
    else:raise AssertionError
a,held=plan_edge([1.,1.],[1.,1.],[.1,.1],np.array([True,False]))
assert held.tolist()==[True,False] and a.tolist()==[1.,1.1]
rows=[]
for group in ['old','fresh']:
    for record in read(E/f'basin68/grade_r1/out/{group}.json'):
        b=record['bracket']
        if not b:continue
        # Use the native downstream arc as a strictly positive grade reference.
        drop=b['start_m']-b['end_m']
        new,_=plan_edge(b['edge_m'],b['start_m'],drop,False)
        original,held=plan_edge(b['edge_m'],b['start_m'],drop,True)
        assert original==b['edge_m'] and new>b['start_m']
        rows.append(dict(group=group,donor=record['source'],old_m=b['edge_m'],receiver=b['first'],receiver_m=b['start_m'],fixed_conflict=bool(held),new_minimum_m=float(new)))
assert sum(r['fixed_conflict'] for r in rows)==4
save('edges.json',rows)
