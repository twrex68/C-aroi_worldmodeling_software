"""Two synthetic river corridors with a reserved side and an internal class break."""
import argparse
import json
import numpy as np
from pathlib import Path
from courses import intervals, clip_vertices
from world_model import lp_river_meanders as rivers


class Chart:
    def latlon(self, row, column):
        return 40. - row*.01, 20. + column*.01

    def step_km(self, lat):
        factor = np.pi*10512.07 / 180. * .01
        return factor, factor*np.cos(np.deg2rad(lat))


def trial(size):
    chart = Chart()
    valid = np.ones((size, size), bool)
    valid[:, size//2] = False
    hi = np.zeros_like(valid)
    g = np.array([[16., 8.], [21., size//2], [17., size-8.]])
    chain = rivers.chain(g, chart)
    s, original = rivers.stations(g, chart)
    permitted = valid[tuple(np.rint(original).astype(int).T)]
    runs = intervals(s, permitted)
    assert len(runs) == 2 and runs[0][0] == 0 and runs[-1][-1] == len(s)-1
    assert s[runs[1][0]] - s[runs[0][1]] > 1000
    for a,b in runs:
        reach = clip_vertices(g, chain, s[a], s[b])
        edge = dict(id='fixture', native_yx=reach.tolist())
        values, _ = rivers.fit(edge, dict(edges=[edge]), chart, valid, hi, np.array([0,0]), 200., 27)
        loc = values['native_yx']
        np.testing.assert_allclose(loc[[0,-1]], original[[a,b]], atol=1e-12)
        assert valid[tuple(np.rint(loc).astype(int).T)].all()
        assert rivers.chain(loc, chart)[-1] > 5000
    # A proposed loop across a tight turn returns to the guide within its
    # neighbourhood. A remote bend on the same arm keeps its full excursion.
    base = np.column_stack((np.zeros(size), np.arange(size,dtype=float)))
    q = base.copy()
    q[19:22] = [[1.,20.],[-1.,20.],[0.,19.]]
    q[-6,0] = 1.
    assert rivers.self_crosses(q)
    fixed = rivers.fit_inside_tight_turns(base, q, 100.)
    assert not rivers.self_crosses(fixed)
    np.testing.assert_array_equal(fixed[-10:], q[-10:])
    np.testing.assert_array_equal(fixed[[0,-1]], base[[0,-1]])
    return len(s)


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    a,_=p.parse_known_args()
    sizes=[72,104]
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        counts=[trial(k) for k in sizes]
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
    (a.out/'FIXTURES.json').write_text(json.dumps(dict(status='PASS',charts=sizes,station_counts=counts)),encoding='utf-8')
