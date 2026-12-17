import numpy as np

from .channel_network import forest, tributaries
from .valley_spacing import refine
from .tributary_quality import require_geometry, StraightTributary


def rejected(fn, *args):
    try:
        fn(*args)
    except StraightTributary as error:
        return error.runs
    raise AssertionError('Straight tributary escaped the final check')


def test_runs():
    editable = np.zeros((51, 51), bool)
    editable[:, 35:] = True
    for dy, dx in ((0,1),(1,0),(1,1),(1,-1)):
        for sign in (1,-1):
            path = 25*51+25 + sign*np.arange(21)*(dy*51+dx)
            args = (editable.shape, path[:-1], path[1:], np.full(20,400), 50., editable)
            run, = rejected(require_geometry, *args)
            assert run['steps'] == 20
            assert run['start'] == (25,25)
            assert run['end'] == divmod(path[-1],51)
            if dx == 0:
                assert run['fixed'] == 20
    # A junction halfway through the straight reach across the edit seam.
    path = np.arange(25,46)+25*51
    src = np.r_[path[10]-51,path[:-1]]
    dst = np.r_[path[10],path[1:]]
    area = np.full(21,500)
    run, = rejected(require_geometry, editable.shape, src, dst, area, (40,50), editable)
    assert run['fixed'] == 10 and run['length_m'] == 1000.
    area[1] -= 1
    require_geometry(editable.shape, src, dst, area, (40,50), editable)
    area[1] += 1
    path[11:] = path[10]+np.arange(1,11)*51
    require_geometry(editable.shape, path[:-1], path[1:], area[1:], (40,50), editable)


def test_generators():
    y,x = np.indices((51,81))
    wet = x==80
    h = (80.-x)*.05 + abs(y-25)*.2
    h[wet] = 0.
    inside = np.ones_like(wet)
    fixed = np.zeros_like(wet)
    rec,_,_ = forest(h,inside,wet)
    rejected(tributaries,h,h,inside,wet,fixed,fixed,50.)
    rejected(refine,h,wet,rec.reshape(h.shape),np.s_[:,:30],fixed,50.,42)
    # The same pixel geometry at a scale below mapped channel initiation.
    out,_ = tributaries(h,h,inside,wet,fixed,fixed,10.)
    assert np.array_equal(out,h)
    out,_,_ = refine(h,wet,rec.reshape(h.shape),np.s_[:,:30],fixed,10.,42)
    assert np.array_equal(out,h)
