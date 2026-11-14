"""Discriminate unit-order roundoff from physical witness failure, without generation."""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).parent
try:
    import numpy as np
    import cearoi_metric_v1 as M
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    c=D/'candidate_r1/out';state=read(c/'REPORT.json');entry=read(c/'journal/commit-000001.json')
    frame=state['profile']['metric_frame'];h,w=frame['H'],frame['W'];n=h*w
    north=float(np.float32(frame['dlat_deg']*M.KM_PER_DEG))
    latitude=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
    east=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float)
    grade=state['profile']['connectivity']['minimum_grade'];rows=[]
    with np.load(c/'journal'/entry['blob']['path'],allow_pickle=False) as f:
        for prefix in ('initial_',''):
            rec=f[prefix+'witness_receiver'].ravel();drops=f[prefix+'witness_drop_m'].ravel()
            metre=kilometre=material=different=0;max_relative=0.
            for first in range(0,n,200000):
                end=min(n,first+200000);ids=np.arange(first,end);rr=rec[first:end];edge=rr>=0
                ids=ids[edge];rr=rr[edge];dd=drops[first:end][edge];sy,sx=np.divmod(ids,w);ty,tx=np.divmod(rr,w)
                m=np.hypot((ty-sy)*(north*1000),(tx-sx)*(east[sy]*1000))
                k=np.hypot((ty-sy)*north,(tx-sx)*east[sy])*1000
                cm=dd<grade*m;ck=dd<grade*k
                metre+=int(cm.sum());kilometre+=int(ck.sum());different+=int(np.count_nonzero(cm!=ck))
                material+=int(np.count_nonzero(dd<grade*k-1e-12))
                max_relative=max(max_relative,float(np.max(abs(m-k)/k)))
                assert np.all(abs(dd[cm!=ck]-grade*k[cm!=ck])<=1e-12)
            published=state['generation']['initial_witness' if prefix else 'witness']['adaptive_edges']
            rows.append(dict(stage=prefix or 'final',metre_first_count=metre,kilometre_first_count=kilometre,published=published,
                differing_classifications=different,material_adaptive_count=material,max_relative_length_difference=max_relative,
                canonical_count_matches=kilometre==published))
    assert all(row['canonical_count_matches'] for row in rows)
    (a.out/'DIAGNOSIS.json').write_text(json.dumps(dict(passed=True,rows=rows,terrain_unchanged=True,
        diagnosis='Strict comparison at the target grade is sensitive to metre-versus-kilometre hypot evaluation order.'),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
