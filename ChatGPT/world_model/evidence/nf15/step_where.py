"""nf15 diagnostic: where does the graded form in floor_mode surface exceed the step bound on the sloping unit fixture?

tests_r15 (retained failure): largest step 3.0 m over the larger of the local gradient step and the coarse step.
Reports the worst pairs with what each cell is (root, trunk, channel, ramped, capped, breached) and its heights.
"""
import argparse,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from world_model.tests import test_network_first as T
    parts=list(T.fixture());y,x=np.mgrid[:72,:60];parts[0]=base=(400.-1.*(y+x)).astype(np.float32);authored,context=parts[1],parts[2];fixed=authored|context
    kw=dict(max_raise_m=40.,design_relief_m=30.,channel_relief_share=2/3,channel_profile='saturating',upland_ratio=.65,floor_mode='surface',max_lower_m=5.)
    out={};keep={}
    for form in ('joined','graded'):
        z,st,rep=T.build(tuple(parts),hillslope_form=form,**kw);zz=z.astype(float);keep[form]=zz;below=~st['root']&(zz<base);on_lower=below&(z<=st['lower_m'])
        g=np.tan(np.radians(T.TARGETS['slope_p50_deg']))*np.exp(rep['hillslope_log_sigma']*parts[5]);rows=[]
        for axis,(sa,sb) in enumerate((((slice(1,None),),(slice(None,-1),)),((slice(None),slice(1,None)),(slice(None),slice(None,-1))))):
            ok=~st['root'][sa]&~st['root'][sb];allowed=np.maximum(np.maximum(g[sa],g[sb])*50.,np.abs(base[sa].astype(float)-base[sb]));ex=np.where(ok,np.abs(zz[sa]-zz[sb])-allowed,-np.inf)
            for flat in np.argsort(ex.ravel())[::-1][:6]:
                i,j=np.unravel_index(flat,ex.shape);ca=(i+1,j) if axis==0 else (i,j+1);cb=(i,j)
                def info(c):return dict(cell=[int(c[0]),int(c[1])],z=float(zz[c]),base=float(base[c]),upper=float(st['upper_m'][c]),root=bool(st['root'][c]),channel=bool(st['channel'][c]),capped=bool(st['capped'][c]),authored=bool(authored[c]))
                rows.append(dict(axis=axis,excess_m=float(ex[i,j]),allowed_m=float(allowed[i,j]),a=info(ca),b=info(cb)))
        extra=dict(below_base=int(below.sum()),on_lower_limit=int(on_lower.sum()),below_cells=[[int(i),int(j),float(zz[i,j]),float(base[i,j]),float(st['lower_m'][i,j]),float(keep['joined'][i,j])] for i,j in np.argwhere(below)[:12]])
        out[form]=dict(extra=extra,worst=sorted(rows,key=lambda r:-r['excess_m'])[:8],breached=rep['breached_cells'],lifted=rep['lifted_pits'],ramped=rep['ramped_cells'],capped=rep['capped_cells'],strict=rep['strictness_adjusted_cells'],trunks=rep['trunks'])
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,results=out),indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
