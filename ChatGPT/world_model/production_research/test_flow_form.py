import numpy as np
from .flow_form import preserve_crossfall, finish_channels
from .channel_network import forest, tributaries
from .tributary_quality import check_forest, StraightTributary


def test_edge():
    y,x = np.indices((161,161))
    wet = x==160
    inside = np.ones_like(wet)
    before = (160.-x)*.12+(160.-y)*.002
    before[wet] = 0.
    mobile = (x>80)&~wet
    after = before+mobile*.85
    for flip in (False,True):
        a,b,mask,w,edit = [v.T.copy() if flip else v for v in
                           (before,after,inside,wet,mobile)]
        graph = forest(a,mask,w)[::2]
        repaired,_ = preserve_crossfall(a,b,mask,w,edit,50.,graph)
        assert np.array_equal(repaired[~edit],a[~edit])
        assert np.array_equal((repaired.T if flip else repaired)[:,81],before[:,81])
        assert np.array_equal((repaired.T if flip else repaired)[:,100:],after[:,100:])
        assert preserve_crossfall(a,a,mask,w,edit,50.,graph)[0] is a
        excavated = b.copy()
        excavated[90,90] -= 12.
        protected,_ = preserve_crossfall(a,excavated,mask,w,edit,50.,graph)
        assert np.all(protected >= np.minimum(a,excavated))


def trials():
    for pitch in (25.,50.,100.):
        y,x = np.indices((int(5500/pitch)+1,int(4200/pitch)+1))
        mid = x.shape[1]//2
        for slope in (.00025,.009):
            for flip in (False,True):
                h = (abs(x-mid)*.035 + (x-mid)*.009 + (y.max()-y)*slope)*pitch
                wet = y==y.max()
                inside = np.ones_like(wet)
                edit = (x>2)&(x<x.max()-2)&(y>2)&(y<y.max()-3)
                if flip:
                    h,wet,inside,edit = [v.T.copy() for v in (h,wet,inside,edit)]
                graph = forest(h,inside,wet)
                try:
                    check_forest(graph,wet,pitch,edit)
                except StraightTributary as e:
                    initial = e.runs[0]['length_m']
                else:
                    raise AssertionError('Missing negative control')
                row = dict(pitch=pitch,slope=slope,flip=flip,original_m=initial)
                try:
                    out = finish_channels(h,inside,wet,wet,edit,pitch,0)
                except StraightTributary as e:
                    yield dict(row,held_m=e.runs[0]['length_m'])
                    continue
                final = forest(out,inside,wet)
                check_forest(final,wet,pitch,edit)
                assert np.array_equal(h[~edit],out[~edit])
                assert final[1][wet.ravel()].sum()==h.size
                assert np.array_equal(out,finish_channels(out,inside,wet,wet,edit,pitch,0))
                runoff = final[1].reshape(h.shape)*pitch**2
                axis = x.T if flip else x
                offset = float(np.max(abs(axis[(runoff>=2.e6)&edit]-mid))*pitch)
                assert offset>=pitch
                yield dict(row,offset_m=offset)


def test_transport():
    rows = list(trials())
    assert len(rows)==12 and all('offset_m' in r for r in rows)


def test_public():
    y,x = np.indices((111,85))
    wet = y==110
    h = (abs(x-42)*.035+(x-42)*.009+(110.-y)*.009)*50.
    inside = (x>=2)&(x<=82)
    wet &= inside
    edit = inside & ~wet & (y>2)&(y<107)&(x>4)&(x<80)
    result,_ = tributaries(h,h,inside,wet,edit,np.zeros_like(edit),50.)
    assert np.array_equal(result[~edit],h[~edit])
    graph = forest(result,inside,wet)
    check_forest(graph,wet,50.,edit)
    assert graph[1][wet.ravel()].sum()==inside.sum()
    assert np.any(result!=h)


def test_spill():
    # A raised strip intercepts shallow sheet flow at the edge of a district.
    y,x = np.indices((161,161))
    wet = (x==160)|(y==160)
    inside = np.ones_like(wet)
    base = (160.-x)*.12+(160.-y)*.002
    edit = (x>80)&~wet
    proposal = base+edit*.85
    graph = forest(proposal,inside,wet)
    try:
        check_forest(graph,wet,50.,edit)
    except StraightTributary as err:
        assert err.runs[0]['fixed']>100
    else:
        raise AssertionError('Expected boundary collector')
    corrected,_ = preserve_crossfall(base,proposal,inside,wet,edit,50.,forest(base,inside,wet)[::2])
    check_forest(forest(corrected,inside,wet),wet,50.,edit)
    result,_ = tributaries(proposal,base,inside,wet,edit,np.zeros_like(edit),50.)
    assert np.array_equal(result[~edit],base[~edit])
    check_forest(forest(result,inside,wet),wet,50.,edit)
