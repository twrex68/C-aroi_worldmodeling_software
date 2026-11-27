"""Locate the first physical constraint at unclosed watershed corners."""
import argparse,json,os,traceback
from pathlib import Path
import numpy as np
from world_model.lp_plain_catchment import PlainCatchments,fit_divide_shoulders,minimal_drainage,check_routes,raw_receivers,OFFSETS
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent
def run(out):
    obj=PlainCatchments(Path(os.environ['CEAROI_ROOT']))
    rows=load_json(HERE/'peers_r1/out/BUILD.json')['rows']
    result=[]
    for row in rows:
        if row['accepted'] or not row['attempted'][0]['dry_edges_crossing_divide']:continue
        key=tuple(row['outlet_yx'])
        r=obj.sample(key,6)
        tex,_=obj._texture(r,key)
        taper=np.minimum(np.clip((r['dist']-155.)/275.,0.,1.),np.minimum(1.,r['coastdist']/350.))
        raw=r['back']*np.minimum(1.,r['coastdist']/300.)+2.2*np.maximum(0.,1.-r['dist']/220.)*np.minimum(1.,r['coastdist']/220.)
        fit=fit_divide_shoulders(raw,r['labels'],r['dry_native'],r['sea'],r['dy'],r['pitch'])
        trial=fit+tex*taper*.85
        z=minimal_drainage(trial,r['dry'],r['wet'])
        ky=[]
        for y,x,v,u,*_ in row['attempted'][1]['crossing_examples']:
            near=[]
            for dy,dx in [(0,0)]+OFFSETS:
                sy,sx=y+dy,x+dx
                near.append(dict(offset=[dy,dx],label=int(r['labels'][sy,sx]),mine=bool(r['dry'][sy,sx]),distance=float(r['dist'][sy,sx]),
                    regional=float(raw[sy,sx]),fit=float(fit[sy,sx]),tex=float(trial[sy,sx]-fit[sy,sx]),lift=float(z[sy,sx]-trial[sy,sx])))
            ky.append(dict(donor=[y,x],recipient=[v,u],near=near))
        result.append(dict(key=key,debug=ky))
    (out/'DIAG.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
