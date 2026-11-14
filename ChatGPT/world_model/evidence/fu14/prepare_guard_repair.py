"""Add the discriminating above-default fixture and prepare bounded repair jobs."""
from pathlib import Path
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
p=R/'ChatGPT/world_model/tests/test_scoped_requested_execution.py';raw=p.read_bytes()
old=b'    def test_scoped_constructor_preserves_accepted_algorithm(self):'
new='''    def test_explicit_scope_reaches_final_witness_validation(self):
        # Just above the ordinary guard, including the public projection's
        # final witness validation, not only its internal flood kernel.
        h,w=513,512
        z=np.broadcast_to((100.+.5*(h-1-np.arange(h)))[:,None],(h,w)).astype(np.float32)
        fixed=np.ones(z.shape,bool);fixed[1:-1,1:-1]=False
        ports=np.zeros(z.shape,bool);ports[-1,:]=True
        geometry={k:np.full(z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.031).items()}
        args=dict(down_m=0.,up_m=0.,minimum_grade=.005)
        with self.assertRaisesRegex(ContractError,'cell limit'):
            project_requested(z,z,fixed,ports,geometry,**args)
        result,lo,hi,receiver,drop,_=project_requested(z,z,fixed,ports,geometry,cell_limit=z.size,**args)
        for field in (result,lo,hi):np.testing.assert_array_equal(field,z)
        np.testing.assert_array_equal(receiver<0,ports.ravel())
        ids=np.flatnonzero(receiver>=0);targets=receiver[ids]
        dy=targets//w-ids//w;dx=targets%w-ids%w
        self.assertTrue(np.all(np.maximum(abs(dy),abs(dx))==1))
        length=np.hypot(dy*50.,dx*31.);fall=z.ravel()[ids].astype(float)-z.ravel()[targets]
        np.testing.assert_allclose(drop[ids],np.minimum(.005*length,.5*fall),rtol=1e-14)
        self.assertTrue(np.all(fall>=drop[ids]) and np.all(drop[ids]>0))
        # Strict descent plus only ports as terminals proves every cell drains.

    def test_scoped_constructor_preserves_accepted_algorithm(self):'''.encode()
if b'\r\n' in raw:new=new.replace(b'\n',b'\r\n')
assert raw.count(old)==1;p.write_bytes(raw.replace(old,new))
s=(D/'run_job.ps1').read_text(encoding='utf-8-sig').replace('checks_r1','checks_r2').replace('check_test_scope.py','check_repair_scope.py')
(D/'run_repair_job.ps1').write_text(s,encoding='utf-8')
print('Above-default regression added; candidate retry remains forbidden by the shared attempt counter.')
