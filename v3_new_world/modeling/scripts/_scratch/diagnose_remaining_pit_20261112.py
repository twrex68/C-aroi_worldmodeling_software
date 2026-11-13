"""Counter-only replay from retained r3 heights; no saved terrain candidate."""
import argparse,hashlib,inspect,json
from pathlib import Path
import numpy as np
from numba import njit
import l3_drainage_integrity_v15 as I
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025/dcr12'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
C=B/'candidate_r3/out';j=read(C/'journal/commit-000001.json');blob=C/'journal'/j['blob']['path']
assert hashlib.sha256(blob.read_bytes()).hexdigest()==j['blob']['sha256']
with np.load(blob,allow_pickle=False) as f:
    z=f['height_m'].astype(float);origin=f['carved_m'].astype(float);floor=f['feasibility_floor_m'];keep=f['authored_fixed']|f['context_fixed'];outlet=f['outlets'];rec=f['receiver'].ravel()
roots=np.full(z.size,-1,np.int64);roots[outlet.ravel()]=np.flatnonzero(outlet)
for c in np.argsort(z.ravel()):
    if rec[c]>=0:roots[c]=roots[rec[c]]
target=40303;seeds=keep.ravel()&(roots>=0)&(z.ravel()<z.ravel()[target]);barriers=keep.ravel()&~seeds
cfg=j['state']['profile']['connectivity'];floor=np.maximum(floor,origin-cfg['max_cut_m']);floor[keep]=origin[keep]
src=inspect.getsource(I.hybrid_flood.py_func).replace('@njit(cache=False)\n','')
src=src.replace('N = H * W','N = H * W\n    causes = np.zeros((N, 10), np.float64)\n    count = 0',1)
src=src.replace('if not found or grade < grade_floor:\n                        n_abandon += 1',
'''if not found or grade < grade_floor:
                        causes[count,0]=nb;causes[count,1]=1;causes[count,2]=probe;causes[count,3]=grade;causes[count,4]=length;count+=1
                        n_abandon += 1''')
src=src.replace('elif best - z[nb] > max_fill:\n                    n_abandon += 1',
'''elif best - z[nb] > max_fill:
                    causes[count,0]=nb;causes[count,1]=2;causes[count,2]=cur;causes[count,3]=grade;causes[count,4]=s;causes[count,5]=cut_len;causes[count,6]=best-z[nb];causes[count,7]=lneed-z[nb];causes[count,8]=k;causes[count,9]=kbest;count+=1
                    n_abandon += 1''')
src=src.replace('return n_trace, n_fill, n_cut, n_abandon, n_long','return n_trace, n_fill, n_cut, n_abandon, n_long, causes[:count]')
env=I.__dict__.copy();exec(compile(src,'<counter-only-final-port>','exec'),env);probe=njit(cache=False)(env['hybrid_flood'])
before=z.copy();stats=probe(z.ravel(),origin.ravel(),seeds.astype(np.uint8),keep.ravel().astype(np.uint8),floor.ravel(),*z.shape,
    np.array([1.,0,0,1,.05,.05,0,0,0,0,0]),cfg['minimum_grade'],cfg['max_cut_m'],0.,cfg['max_breach_m'],np.empty(z.size,np.int32),np.empty(z.size,float),None,True,barriers,True,4*float(np.spacing(np.float32(np.max(np.abs(origin)))))/50)
report=dict(stats=list(map(int,stats[:5])),changed_cells=int(np.count_nonzero(z!=before)),
    columns=['entry','kind_1_grade_2_trace','endpoint','grade','path_m','deep_cut_m','best_raise_m','required_raise_m','path_cells','selected_cells'],
    refusals=stats[5].tolist(),terrain_attempts=0,method='Counter-only replay of retained float32 final surface and final port selection; no terrain saved')
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
