from world_model.production_research.valley_monitor import screen
import numpy as np

def diagnose(g,z,active,domain,fixed,step,final):
    w=z.shape[1]
    moves=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])
    to=np.arange(z.size)
    to[domain.ravel()]+=moves[g['diagnostic_codes'][domain]]
    stamp=g['stamp']
    p=g['p'][stamp]
    loc=(p-p.min(0)+1)*g['z'].shape[1:]
    def unpack(tiles):
        a=np.zeros(z.shape,tiles.dtype)
        for (i,j),b in zip(loc,tiles):a[i:i+b.shape[0],j:j+b.shape[1]]=b
        return a
    with np.load(g['E']/'reach30/build_r1/out/SURFACE.npz') as f:
        np.testing.assert_array_equal(f['native'],p)
        last=unpack(f['height'])
    inherited=(active&~domain)|fixed
    codes=unpack(g['codes'][stamp])
    u=np.flatnonzero(inherited)
    while u.size:
        v=u+moves[codes.ravel()[u]]
        u=v[domain.ravel()[v]&~inherited.ravel()[v]]
        inherited.ravel()[u]=True
    rows,summary=screen(z,to,domain,fixed,step,{'C026':unpack(g['older'][stamp]),'C030':last,'C031':final},inherited)
    # Verify the complete station cohort and the historical measures.
    prior=g['read'](g['E']/'reach30/build_r1/out/REACHES.json')
    assert len(prior)==len(rows)
    for old,new in zip(prior,rows):
        for key in ('end','km','side','length','y','x','pin_m','path_m'):
            assert old[key]==new[key],key
        for key,label in [('26','C026'),('28','reference'),('30','C030')]:
            assert old[key]==new['banks'][label][:5],key
    g['save']('REACHES.json',rows)
    g['save']('SUMMARY.json',summary)
