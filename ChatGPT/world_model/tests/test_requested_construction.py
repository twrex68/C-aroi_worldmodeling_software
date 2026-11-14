"""Regression for incidental baseline directions, using independent paths."""
import unittest
import numpy as np
from world_model.contracts import ContractError
from world_model.drainage_contracts import baseline_witness, project_witness, project_requested, _interval_flood
from world_model.tests.test_witness_construction import raw_oracle


def fixture():
    y,x=np.mgrid[:9,:9]
    base=(100.+2*(8-x)+.25*(8-y)).astype(np.float32)
    fixed=np.ones(base.shape,bool);fixed[1:-1,1:-1]=False
    ports=np.zeros_like(fixed);ports[-1,:]=True;ports[:,-1]=True
    geometry={k:np.full(base.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.025).items()}
    wish=base.copy()
    # A north/south trough crosses the incidental eastward base slope.
    wish[1:-1,1:-1]=100.+.5*(8-y[1:-1,1:-1])+2*abs(x[1:-1,1:-1]-4)
    return base,wish,fixed,ports,geometry


class RequestedConstructionTests(unittest.TestCase):
    def test_integrated_default_exact_and_separate_stage_forests(self):
        import ast
        from pathlib import Path
        import l3_plains_stage_v142 as old
        import l3_plains_stage_v143 as new
        from world_model.tests.test_district_carver import fixture as component
        from world_model.tests.test_metric_carver import frame
        from world_model.tests.test_witness_construction import TARGETS, CONSTRUCTION
        funcs=lambda mod:{n.name:ast.dump(n) for n in ast.parse(Path(mod.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
        before,after=funcs(old),funcs(new)
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='carve_reference_district_feasible'))
        z,a,c,o=component(81)
        expected,s0,r0=old.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        actual,s1,r1=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        np.testing.assert_array_equal(actual,expected);self.assertEqual(r0,r1)
        for key in s0:np.testing.assert_array_equal(s0[key],s1[key])
        z,a,c,o=component(121)
        result,s,report=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True,
            metric_frame=frame(z.shape),taper_m=250.,construction=CONSTRUCTION)
        for name,prefix in (('initial_m','initial_'),('carved_m','')):
            field=s[name];receiver=s[prefix+'witness_receiver'].ravel();drops=s[prefix+'witness_drop_m'].ravel();edge=receiver>=0
            self.assertEqual(raw_oracle(field,o),z.size)
            np.testing.assert_array_equal(field[a|c],z[a|c])
            self.assertTrue(np.all(field.ravel()[edge].astype(float)-field.ravel()[receiver[edge]]>=drops[edge]))
        self.assertTrue(np.all(abs(s['initial_m'].astype(float)-z)<=8.))
        self.assertTrue(np.all(result<=s['initial_m']))
        self.assertTrue(np.all(s['initial_m'].astype(float)-result<=3.))
        self.assertFalse(report['baseline_directions_required']);self.assertFalse(report['scientific_acceptance'])
        np.testing.assert_array_equal(s['conditioning_delta_m'],np.zeros(z.shape))

    def test_requested_trough_preserved_without_baseline_directions(self):
        z,wish,fixed,ports,g=fixture()
        # The boundary transition needs a low enough southern outlet row.
        z[-1,:]=wish[-1,:]=99.;z[:,-1]=wish[:,-1]=99.
        # The bottom-right boundary junction is a port, not an interior sink.
        r,order,drops,_=baseline_witness(z,fixed,ports,g,minimum_grade=.005)
        before,_,_=project_witness(z,wish,fixed,ports,r,order,drops,down_m=25.,up_m=25.)
        after,lo,hi,receiver,drop,meta=project_requested(z,wish,fixed,ports,g,down_m=25.,up_m=25.,minimum_grade=.005)
        self.assertGreater(float(np.max(abs(before-wish))),1.)
        np.testing.assert_array_equal(after,wish)
        self.assertEqual(raw_oracle(after,ports),z.size)
        edge=receiver>=0
        self.assertTrue(np.any(z.ravel()[edge]<=z.ravel()[receiver[edge]]))
        self.assertFalse(meta['baseline_directions_required'])
        self.assertEqual(meta['maximum_request_error_m'],0.)
        self.assertTrue(np.all((after>=lo)&(after<=hi)))

    def test_fixed_anchor_upper_conflict_and_cut_only_bounds(self):
        z,wish,fixed,ports,g=fixture();fixed[4,4]=True
        wish[4,4]=-1000.
        result,_,_,r,d,meta=project_requested(z,wish,fixed,ports,g,down_m=3.,up_m=0.,minimum_grade=.005)
        np.testing.assert_array_equal(result[fixed],z[fixed])
        self.assertTrue(np.all(result<=z));self.assertTrue(np.all(z.astype(float)-result<=3.))
        self.assertEqual(raw_oracle(result,ports),z.size)
        self.assertGreater(meta['maximum_request_error_m'],0.)
        z[4,4]=-1000.
        with self.assertRaisesRegex(ContractError,'No drainage path'):
            project_requested(z,wish,fixed,ports,g,down_m=0.,up_m=0.,minimum_grade=.005)

    def test_physical_drop_lengths_and_input_refusals(self):
        z,wish,fixed,ports,g=fixture()
        result,_,_,r,d,_=project_requested(z,z,fixed,ports,g,down_m=0.,up_m=0.,minimum_grade=.005)
        ids=np.flatnonzero(r>=0);y,x=np.divmod(ids,9);py,px=np.divmod(r[ids],9)
        lengths=np.hypot((py-y)*50.,(px-x)*25.)
        fall=z.ravel()[ids].astype(float)-z.ravel()[r[ids]]
        np.testing.assert_allclose(d[ids],np.where(fall>0,np.minimum(.005*lengths,.5*fall),.005*lengths),rtol=1e-14)
        np.testing.assert_array_equal(result,z)
        for cap,grade in ((-1.,.005),(1.,0.)):
            with self.assertRaises(ContractError):
                project_requested(z,wish,fixed,ports,g,down_m=cap,up_m=0.,minimum_grade=grade)

    def test_flood_matches_independent_all_path_relaxation(self):
        z,_,fixed,ports,g=fixture();vectors=tuple(g[k].ravel() for k in ('gyy','gxy','gyx','gxx'))
        rng=np.random.default_rng(71)
        for _ in range(8):
            lo=z.ravel()-rng.integers(0,8,z.size).astype(np.float32);hi=z.ravel()+2
            lo[fixed.ravel()]=hi[fixed.ravel()]=z[fixed]
            actual,r,order,d=_interval_flood(z.ravel(),lo,hi,ports.ravel(),vectors,9,9,.005)
            expected=np.full(z.size,np.inf);expected[ports.ravel()]=lo[ports.ravel()]
            for iteration in range(z.size):
                previous=expected.copy()
                for child in range(z.size):
                    if ports.ravel()[child]:continue
                    y,x=divmod(child,9)
                    for py in range(max(0,y-1),min(9,y+2)):
                        for px in range(max(0,x-1),min(9,x+2)):
                            parent=py*9+px
                            if child==parent or not np.isfinite(previous[parent]):continue
                            drop=.005*np.hypot((py-y)*50.,(px-x)*25.)
                            fall=float(z.ravel()[child])-float(z.ravel()[parent])
                            if fall>0:drop=min(drop,.5*fall)
                            exact=previous[parent]+drop;value=np.float32(exact)
                            if value<exact:value=np.nextafter(value,np.float32(np.inf))
                            if value<=previous[parent]:value=np.nextafter(np.float32(previous[parent]),np.float32(np.inf))
                            value=max(lo[child],value)
                            if value<=hi[child]:expected[child]=min(expected[child],value)
                if np.array_equal(previous,expected):break
            np.testing.assert_array_equal(actual,expected)
            self.assertEqual(len(order),z.size)
