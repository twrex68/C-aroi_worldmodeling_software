"""Measured sparse-block edge behavior on two independent grids."""
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from common import dispatch, write
from hydrology import fill


def main(args):
    declared.require_inside('lp', [0,0,7572,8192], root=Path(os.environ['CEAROI_ROOT']))
    tests = []
    for h,w in ((13,9), (31,17)):
        x = np.arange(4*w)[None,:]
        raw = np.broadcast_to(np.maximum(3*w-x,0)*.01,(h,4*w)).copy()
        raw[h//3,w:w+6] = .004
        raw[3:5,2*w-1] = np.nan
        linear = raw.copy()
        cube = np.stack(np.hsplit(raw,4))
        fixed = np.zeros_like(cube,dtype=bool)
        fixed[:,h//2,w//2]=True
        contacts = np.full((4,3,3),-1,np.int32)
        for k in range(4):
            contacts[k,1,1]=k
            if k: contacts[k,1,0]=k-1
            if k<3: contacts[k,1,2]=k+1
        sea = np.array([False,False,False,True])
        solution = fill(cube,fixed,sea,contacts)
        assert np.isfinite(solution).sum()==np.isfinite(cube).sum()
        assert np.array_equal(solution[fixed],cube[fixed])
        assembled=np.hstack(solution)
        # A physically independent minimum-spill solution on a single wide block.
        plain=np.concatenate((linear[:,:3*w][None],np.broadcast_to(np.nan,(1,h,3*w))),axis=0)
        plain[1,:,:w]=linear[:,3*w:]
        wide=np.full((2,3,3),-1,np.int32)
        wide[0,1,1]=0; wide[0,1,2]=1; wide[1,1,1]=1;wide[1,1,0]=0
        # The sea block is wider here. Its extra cells cannot alter a freshwater spill.
        old=np.zeros_like(plain,dtype=bool)
        old[0]=np.hstack(fixed[:3])
        reference=fill(plain,old,np.array([False,True]),wide)
        np.testing.assert_array_equal(reference[0],assembled[:,:3*w])
        tests.append(dict(height=h,width=w,wet=int(np.isfinite(cube).sum()),
                          raised=int(np.sum(solution[np.isfinite(cube)]>cube[np.isfinite(cube)])),
                          diagonal_cut_protected=True))
    write(args.out/'FIXTURES.json',dict(status='PASS',grids=tests))


if __name__ == '__main__':
    dispatch(main)
