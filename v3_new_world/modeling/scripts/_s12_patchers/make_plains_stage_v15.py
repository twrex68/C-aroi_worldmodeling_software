"""Add bounded observational samples to F14; arithmetic and masks unchanged.
REUSE CHECK: the installed F producer already computes every needed boundary.
Extend it in place instead of approximating global routing/noise on a crop.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'l3_plains_stage_v14.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='57976ee612885df9bcd eff60f7a84494b1103f442e9b9b3600e3e5bc57bf0f2e'.replace(' ','')
 parent=p.read_text(encoding='utf8');body=parent;edits=[]
 def change(old,new):
  nonlocal body
  assert body.count(old)==1,old;body=body.replace(old,new,1);edits.append((old,new))
 change('    ap.add_argument("--no-plate", action="store_true")','    ap.add_argument("--no-plate", action="store_true")\n    ap.add_argument("--detail-samples",default=None,help="JSON list of named diagnostic bboxes; no terrain change")')
 change('    t0 = time.perf_counter()', '''    sample_spec=json.loads(a.detail_samples) if a.detail_samples else []
    sample_arrays={}
    assert len(sample_spec)<=8
    def snapshot(label,height):
        for row in sample_spec:
            y0,x0,y1,x1=row['bbox'];name=row['name']
            assert name.isidentifier() and 0<=y0<y1<=height.shape[0] and 0<=x0<x1<=height.shape[1]
            assert (y1-y0)*(x1-x0)<=3000000
            sample_arrays[name+'__'+label]=height[y0:y1,x0:x1].copy()
    t0 = time.perf_counter()''')
 change('    land_floor = ~(cls == CLS["rift"])', '''    for label,height in [('incoming',zE),('recipe_base',zs),('class',cls),('held',protF),('water',water),('mountain',dom),('glacial',touched),('from_v13',from_v13),('district',dist_px)]:snapshot(label,height)
    for key,height in fields.items():snapshot('recipe_'+key,height)
    land_floor = ~(cls == CLS["rift"])''')
 change('    # 1 pre-relief (the plains uplift), quiet classes','    snapshot("variety",zs)\n    # 1 pre-relief (the plains uplift), quiet classes')
 change('    z = z1\n    mtn = dom | touched','    snapshot("prerelief",z1)\n    z = z1\n    mtn = dom | touched')
 change('        cuts.append(dict(scale=sname,','        snapshot("dissection_"+sname,z)\n        snapshot("channels_"+sname,chan)\n        cuts.append(dict(scale=sname,')
 change('    z, bm_before = conserve_block_means(z, zE + vfield, protF, step)', '    snapshot("before_conservation",z)\n    z, bm_before = conserve_block_means(z, zE + vfield, protF, step)')
 change('    rep["block64_mean_dz_max_before_conservation_m"]','    snapshot("after_conservation",z)\n    rep["block64_mean_dz_max_before_conservation_m"]')
 change('    z[protF] = zE[protF]','    snapshot("before_held_restore",z)\n    z[protF] = zE[protF]\n    snapshot("after_held_restore",z)')
 change('    out.mkdir(parents=True)','''    snapshot('final',z)
    if sample_spec:report['detail_samples']=dict(spec=sample_spec,meaning='Observational operation-boundary samples; full-context computation, unchanged arithmetic')
    out.mkdir(parents=True)
    if sample_spec:np.savez_compressed(out/'detail_samples.npz',**sample_arrays)''')
 restored=body
 for old,new in reversed(edits):restored=restored.replace(new,old,1)
 assert restored==parent
 ast.parse(body);out=here/'l3_plains_stage_v15.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
 print('Observational extension qualified; default arithmetic exactly reconstructs parent')
if __name__=='__main__':main()
