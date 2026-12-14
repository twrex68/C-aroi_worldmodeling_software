import numpy as np
from .channel_network import centreline, _tributaries, forest


def regression():
    rows=[]
    for pitch in (25.,50.,100.):
        y,x=np.indices((101,141))
        for flip in (False,True):
            wet=x==140
            old=(140.-x)*.08+abs(y-50)*.12
            old[wet]=0
            old[50,118]=.01  # An old mouth, now dry and below every neighbour.
            bank=old.copy()
            bank[:,119:126]+=7
            donor=(y==50)&(x==117)
            keep=np.ones_like(wet)
            if flip:old,bank,donor,wet,keep=[np.ascontiguousarray(v.T) for v in (old,bank,donor,wet,keep)]
            z,info=_tributaries(bank,old,keep,wet,~wet,donor,pitch)
            rec,area,_=forest(z,keep,wet)
            assert info['repaired_reference']>0 and info['incised']>0
            assert np.all(z[wet]==0.) and np.all(z[~wet]>0.)
            assert area[wet.ravel()].sum()==wet.size
            assert np.all(z.ravel()[rec[~wet.ravel()]]<z[~wet])
            rows.append(dict(pitch=pitch,transpose=flip,**info))
        for half in (0,4,46):
            path=np.column_stack([np.full(131,50),np.arange(5,136)])
            axis,s=centreline(path,np.arange(len(path))*pitch,abs(y-50)<=half,y*1.,pitch,82)
            assert (abs(axis[:,0]-50)<=half).all()
            assert len(np.unique(axis,axis=0))==len(axis)
            assert (np.diff(s)>0).all() and (abs(np.diff(axis,axis=0)).max(axis=1)==1).all()
    return dict(blocked_bar=rows,centreline_cases=9,passed=True)


def test_regression():
    regression()
