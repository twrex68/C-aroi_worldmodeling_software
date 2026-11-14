"""Cover the full constructor above the default limit using temporary analytical inputs."""
from pathlib import Path
R=Path(__file__).resolve().parents[4];p=R/'ChatGPT/world_model/tests/test_scoped_requested_execution.py';raw=p.read_bytes()
old=b'    def test_scoped_constructor_preserves_accepted_algorithm(self):'
new='''    def test_complete_constructor_above_default_size(self):
        z,a,c,o=fixture(513);a[:]=False;a[256,256]=True
        f=frame(z.shape);scope=scope_for(f)
        kwargs=dict(seed=9,taper_m=250.,enabled=True,metric_frame=f,construction=CONSTRUCTION)
        with self.assertRaises(ValueError):
            scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,**kwargs)
        result,stages,meta=scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,execution_scope=scope,**kwargs)
        np.testing.assert_array_equal(result[a|c],z[a|c])
        self.assertTrue(np.all(abs(stages['initial_m'].astype(float)-z)<=CONSTRUCTION['max_initial_adjustment_m']))
        self.assertTrue(np.all(result<=stages['initial_m']))
        self.assertTrue(np.all(stages['initial_m'].astype(float)-result<=CONSTRUCTION['max_cut_m']))
        receiver=stages['receiver'].ravel();edge=receiver>=0
        np.testing.assert_array_equal(~edge,o.ravel())
        self.assertTrue(np.all(result.ravel()[edge]>result.ravel()[receiver[edge]]))
        self.assertTrue(meta['component_drainage_pass'])
        self.assertFalse(stages['conditioning_delta_m'].any())

    def test_scoped_constructor_preserves_accepted_algorithm(self):'''.encode()
if b'\r\n' in raw:new=new.replace(b'\n',b'\r\n')
assert raw.count(old)==1;p.write_bytes(raw.replace(old,new))
print('Whole-constructor regression crosses the default guard with one analytical anchor and rectangular context.')
