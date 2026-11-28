"""Exercise confluence geometry, shared physical coordinates and exact authored depth on two charts."""
import argparse,json,os,traceback
from pathlib import Path
import numpy as np
from form import PITCH,carve,fair_path,network_surface,joined_controls,shore_factor
from build import match_controls
from world_model.obligations import declared

def axis(points,width,depth):
    points=np.asarray(points,dtype=float)
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    return np.column_stack([s,points,np.full(s.shape,-depth),np.full(s.shape,width)])

def run(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    trunk=axis([(-5000,-700),(-1900,-550),(0,0),(1900,650),(2700,350),(7100,1200)],1350.,115.)
    branch=axis([(0,0),(-1100,950),(-1800,2100),(-1900,2600)],740.,78.)
    margin=np.broadcast_to((np.arange(81)-40.)*50.,(63,81)).copy()
    control=np.zeros(margin.shape,bool);control[25,34]=True
    linked=joined_controls(margin,control)>0.
    assert linked[25,34:48].all() and not linked[5,34]
    # An interior hollow that has no marine shoreline preserves its full land height.
    assert shore_factor(np.array([-.5,-.5]),np.array([False,False]),np.array([40.,500.]))[1]==1.
    assert shore_factor(np.array([-.5,-.5]),np.array([False,False]),np.array([40.,500.]))[0]<.01
    controls=[dict(i=11,role=1),dict(i=12,role=4)]
    paths={'11':fair_path(trunk,[trunk[2,0]],1,[0.,0.]),'12':fair_path(branch,[],4,[0.,0.])}
    assert np.min(np.linalg.norm(paths['11'][:,1:3],axis=1))<.001
    for raw,line in [(trunk,paths['11']),(branch,paths['12'])]:
        original=np.column_stack([np.interp(line[:,0],raw[:,0],raw[:,i]) for i in (1,2)])
        assert np.max(np.linalg.norm(line[:,1:3]-original,axis=1))<=265.001
        assert np.linalg.norm(line[0,1:3]-raw[0,1:3])<.001 and np.linalg.norm(line[-1,1:3]-raw[-1,1:3])<.001
    records=[];samples=[]
    for h,w in [(331,345),(365,389)]:
        y,x=np.indices((h,w),dtype=float);x=(x-w//2)*PITCH;y=(h//2-y)*PITCH
        bank,target,weight,distance,spine=network_surface(x,y,paths,controls)
        wet,bed,area,_=carve(x,y,bank,x-4100,target,weight,distance,spine,np.full_like(x,1500.))
        fork=(h//2,w//2);fore=(fork[0]-38,fork[1]-32)
        assert wet[fork] and wet[fore] and np.ptp(bed[wet])>45 and np.ptp(bed[~wet])>110
        assert (bed[wet]<0.).all() and (bed[~wet]>0.).all() and area.max()>8
        samples.append(np.array([bank[fork],bank[fore],spine[fork],bed[fork]]))
        fixed=np.zeros_like(wet);fixed[fork]=True;expected=np.where(fixed,-101.125,0.)
        fitted,water=match_controls(bed,wet,fixed,expected)
        assert fitted[fork]==expected[fork] and water[fork]
        records.append(dict(shape=[h,w],wet=int(wet.sum()),bed_at_fork_m=float(bed[fork]),highest_bank_m=float(bed.max()),
                            control_after_fit_m=float(fitted[fork]),max_drainage_area_cells=int(area.max())))
    np.testing.assert_allclose(samples[0],samples[1],rtol=0,atol=1e-5)
    (out/'FIXTURES.json').write_text(json.dumps(dict(status='PASS',shared_chart_samples=samples[0].tolist(),fixtures=records),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
