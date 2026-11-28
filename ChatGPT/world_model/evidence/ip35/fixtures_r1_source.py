"""Exercise four separate plateaus on long and indented shores under an exact plan area."""
import numpy as np
from scipy import ndimage
from world_model.evidence.ip35.provinces import plateau_blocks
from world_model.evidence.wa33.common import dispatch,write

def main(args):
    checks=[]
    for n in (85,142):
        y,x=np.indices((n,n*2),dtype=np.float32);dry=((y-.53*n-.07*n*np.cos(x/n*6))/(n*.35))**2+((x-n)/(n*.84))**2<1
        score=ndimage.distance_transform_edt(dry)*.006+np.sin(y*.13+x*.03)*.07
        core,peaks=plateau_blocks(score,dry,y*.05,x*.047,4,.50,50.,47.)
        labels,num=ndimage.label(core,np.ones((3,3)))
        assert num==len(peaks)==4 and core.sum()==round(.5*dry.sum())
        assert np.min(np.bincount(labels.ravel())[1:])>.022*dry.sum()
        checks.append(dict(size=n,blocks=num,core_cells=int(core.sum())))
    write(args.out/'TESTS.json',dict(status='PASS',fixtures=checks))
if __name__=='__main__':dispatch(main)
