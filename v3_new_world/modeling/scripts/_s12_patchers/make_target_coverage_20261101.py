"""REUSE CHECK: F71 actual-target whole neighbourhood preparation.
Repair only coverage ordering: largest uncovered inscribed point wastes source
windows on narrow slivers. Select the largest uncovered window occupancy instead.
No source duplication limit, input bank, core, fit or resource rule is relaxed.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v71.py').read_text(encoding='utf-8')
old="""        distance=ndimage.distance_transform_edt(free&~coverage,sampling=(dy,float(dx.min())))
        cy,cx=np.unravel_index(np.argmax(distance),base.shape);add(cy,cx,False)"""
new="""        # Existing complete window footprint; maximize newly supported samples,
        # not inscribed distance. Fixed terrain may supply sampling context but
        # never becomes editable. Integral counts are exact, no parameter sweep.
        missing=free&~coverage
        integral=np.pad(missing.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
        kh,kw=2*ry+1,2*rx+1
        counts=integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]
        counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
        a,b=np.unravel_index(np.argmax(counts),counts.shape)
        if counts[a,b]<=0:raise ValueError('No acquired source window covers remaining target')
        add(a+ry,b+rx,False)"""
assert s.count(old)==1;t=s.replace(old,new)
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={'prepare_earth_target_neighbourhoods'}
(p/'l3_plains_stage_v72.py').write_text(t,encoding='utf-8',newline='\n')
check=(p/'_scratch/whole_target_context_check_20261101.py').read_text(encoding='utf-8')
check=check.replace('l3_plains_stage_v71','l3_plains_stage_v72').replace("'whole_target_context_20261101'","'whole_target_context_20261101_r2'").replace("'_w_whole_target_context_20261101'","'_w_whole_target_context_20261101_r2'")
(p/'_scratch/whole_target_context_check_20261101_v2.py').write_text(check,encoding='utf-8',newline='\n')
