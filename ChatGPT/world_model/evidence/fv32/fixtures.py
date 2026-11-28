"""Independent analytical shoreline, divided flow and overlap checks at two 50 m chart sizes."""
import argparse,json,os,sys,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from relief import contributing_area,recut,incision,shore_distance,ease,PITCH,drain_new_depressions
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'fv31'))
from form import drainage,fabric

def run(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    surface=np.full((9,9),2.);water=np.ones_like(surface,bool)
    water[4,4]=False;surface[4,4]=1.;surface[4,5]=surface[5,4]=0.
    flux=contributing_area(surface,water)
    np.testing.assert_allclose(flux[[4,5],[5,4]],[.5,.5],atol=1.e-13)
    linear=np.broadcast_to(np.arange(23,dtype='float32'),(23,23)).copy()
    salt=linear==0.;frame=np.zeros_like(salt);frame[[0,-1],:]=True;frame[:,[0,-1]]=True
    previous=linear.copy();previous[4,15]=8.
    scratch=previous.copy();scratch[11,12]=2.
    fixed=drain_new_depressions(scratch,previous,salt,frame)
    assert previous[11,12]-1.<=fixed[11,12]<=previous[11,12]
    assert fixed[4,15]==previous[4,15] and np.array_equal(fixed[frame],previous[frame])
    values=[];records=[]
    for n in (217,273):
        y,x=np.indices((n,n),dtype=float);x=(x-n//2)*50.;y=(y-n//2)*50.
        slanted=(x*.6+y*.8)-117.
        sd=shore_distance(slanted,slanted>0.)
        middle=np.abs(x)<1500.;middle&=np.abs(y)<1500.
        err=np.abs(sd+slanted)
        assert np.percentile(err[middle],95)<4.
        # A finite island has the same watershed on both charts, so accumulating
        # outside its coastline cannot introduce fictitious incoming drainage.
        s=np.hypot(x+.10*y,y*1.22)-3300.;wet=s>0
        z=np.where(wet,-40.,38.+(-s)*(.27+.035*np.sin(x/370.)*np.cos(y/690.)))
        old=drainage(z,wet)
        inland=np.maximum(0.,-s)
        base=np.where(wet,z,np.maximum(.1,z-incision(old)*ease(inland/300.)))
        delta,area,parts=recut(base,wet,s,old,np.full_like(base,1700.),fabric(x,y))
        assert np.ptp(parts['grade_change_m'][~wet])>2.
        assert np.count_nonzero(abs(delta)>.01)>1000 and np.max(abs(delta))<24.
        assert (delta[wet]==0.).all() and np.all((base+delta)[~wet]>0.)
        mid=n//2;region=np.s_[mid-36:mid+37,mid-36:mid+37];values.append(delta[region])
        records.append(dict(size=n,dry=int((~wet).sum()),peak_change_m=float(np.abs(delta).max()),
            percentile95_shore_distance_error_m=float(np.percentile(err[middle],95))))
    np.testing.assert_allclose(values[0],values[1],atol=1.e-5,rtol=0.)
    (out/'FIXTURES.json').write_text(json.dumps(dict(status='PASS',charts=records,
        equal_downslope_recipients=[.5,.5],overlap_max_m=float(abs(values[0]-values[1]).max())),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
