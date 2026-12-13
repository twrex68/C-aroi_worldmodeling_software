"""Native coupled-field regressions, not terrain morphology acceptance."""
import unittest
import numpy as np
from world_model.coupled_landform import Controls,MaterialPotential,SurfaceRelationshipFailure,solve
from world_model.district_descriptors import _d8_receivers


class CoupledLandformTests(unittest.TestCase):
    def test_affine_material_potential_and_exact_constraints(self):
        y,x=np.mgrid[:27,:39]
        q=2.*x+3.*y
        material=MaterialPotential((0.,30.,80.,180.),(3000.,3010.,3300.,3400.))
        expected=material.decode(q)
        boundary=np.zeros(q.shape,bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
        controls=Controls(q.shape);controls.add(boundary,expected,role='analytic',owner='known-plane')
        result=solve(np.ones(q.shape,bool),controls,material=material)
        np.testing.assert_allclose(result['height_m'],expected,rtol=0.,atol=2e-8)
        np.testing.assert_array_equal(result['height_m'][boundary],expected[boundary])
        self.assertFalse(result['screening_applied'])
        self.assertFalse(result['post_solve_conditioning_applied'])

    def test_ridge_change_propagates_across_face_while_floor_stays_exact(self):
        shape=(37,43);floor=np.zeros(shape,bool);floor[0,:]=True
        crest=np.zeros(shape,bool);crest[25,20]=True
        fields=[]
        for height in (100.,160.):
            controls=Controls(shape);controls.add(floor,np.arange(43)*.02,role='floor',owner='one-floor')
            controls.add(crest,height,role='ridge',owner='one-crest')
            fields.append(solve(np.ones(shape,bool),controls)['height_m'])
        delta=fields[1]-fields[0]
        np.testing.assert_array_equal(delta[floor],0.)
        self.assertGreater(delta[30,40],1.)
        self.assertTrue(np.all(delta[~floor]>0))
        for field in fields:
            receiver,_=_d8_receivers(field,np.ones(shape,bool),50.)
            self.assertEqual(np.flatnonzero(receiver<0).tolist(),[0])

    def test_control_collision_reports_address_and_never_clips(self):
        controls=Controls((11,11));one=np.zeros((11,11),bool);one[5,5]=True
        controls.add(one,100.,role='floor',owner='left')
        controls.add(one,100.,role='floor',owner='left')
        for height,role,owner in ((90.,'floor','left'),(100.,'ridge','left'),(100.,'floor','right')):
            with self.subTest(height=height,role=role,owner=owner),self.assertRaisesRegex(ValueError,r'\(5,5\)'):
                controls.add(one,height,role=role,owner=owner)
        self.assertEqual(controls.height[5,5],100.)

    def test_unanchored_flat_or_bad_material_cannot_silently_qualify(self):
        domain=np.ones((9,9),bool);controls=Controls(domain.shape)
        with self.assertRaisesRegex(ValueError,'Unanchored'):solve(domain,controls)
        controls.add(np.eye(9,dtype=bool),2.,role='test',owner='intentional-flat')
        with self.assertRaisesRegex(ValueError,'flat disposition'):solve(domain,controls)
        constant=solve(domain,controls,allow_constant=True)['height_m']
        np.testing.assert_allclose(constant,2.,rtol=0.,atol=2e-10)
        with self.assertRaises(ValueError):MaterialPotential((0.,1.,2.),(0.,1.,1.))
        with self.assertRaises(ValueError):solve(domain,controls,spacing_m=250.)

    def test_potential_units_and_uniform_conductance_scale_do_not_change_height(self):
        y,x=np.mgrid[:19,:25];expected=1000.*x/24.
        boundary=np.zeros(expected.shape,bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
        controls=Controls(expected.shape);controls.add(boundary,expected,role='analytic',owner='plane')
        for potential_scale in (1e-13,1.,1e100):
            for k in (1e-300,1.,1e308):
                with self.subTest(potential_scale=potential_scale,k=k):
                    material=MaterialPotential((0.,potential_scale),(0.,1000.))
                    result=solve(np.ones(expected.shape,bool),controls,material=material,
                                 conductance=np.full(expected.shape,k))
                    np.testing.assert_allclose(result['height_m'],expected,rtol=0.,atol=2e-7)
        with self.assertRaises(ValueError):
            controls.add(np.eye(19,25,dtype=bool),3.,role='a'*33,owner='long-identifier')

    def test_shifted_charts_and_restart_readback_share_one_physical_solution(self):
        import tempfile
        from pathlib import Path
        shape=(33,41);controls=Controls(shape)
        floor=np.zeros(shape,bool);floor[0,:]=True
        ridge=np.zeros(shape,bool);ridge[25,6:35]=True
        controls.add(floor,np.arange(41)*.02,role='floor',owner='one')
        controls.add(ridge,80.+np.indices(shape)[1]*.3,role='ridge',owner='one')
        clean=solve(np.ones(shape,bool),controls)['height_m']
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'physical.npz';np.savez_compressed(path,height_m=clean)
            with np.load(path) as saved:restored=saved['height_m']
            a=restored[3:29,2:32];b=restored[10:33,15:41]
            np.testing.assert_array_equal(a[7:,13:],b[:19,:17])
        rerun=solve(np.ones(shape,bool),controls)['height_m']
        np.testing.assert_array_equal(clean,rerun)

    def test_joint_wall_order_preserves_floor_and_avoids_post_clip_pit(self):
        from scipy import sparse
        shape=(25,27);domain=np.ones(shape,bool);controls=Controls(shape)
        floor=np.zeros(shape,bool);floor[0,:]=True
        crest=np.zeros(shape,bool);crest[20,13]=True
        controls.add(floor,np.arange(27)*.03,role='floor',owner='one')
        controls.add(crest,100.,role='ridge',owner='one')
        baseline=solve(domain,controls)['height_m'];rec,_=_d8_receivers(baseline,domain,50.)
        donors=np.flatnonzero(~controls.fixed.ravel())
        edge=np.column_stack((donors,rec[donors]))
        row=np.repeat(np.arange(len(edge)),2)
        col=edge.ravel();data=np.tile([-1.,1.],len(edge))
        c=sparse.coo_matrix((data,(row,col)),shape=(len(edge),domain.size)).tocsr()
        # This low wall point, if clipped independently, would become a pit.
        wall=np.ravel_multi_index((15,13),shape);summit=np.ravel_multi_index((20,13),shape)
        cap=sparse.coo_matrix(([1.,-1.],([0,0],[wall,summit])),shape=(1,domain.size)).tocsr()
        matrix=sparse.vstack((c,cap),format='csr');upper=np.r_[np.full(len(edge),-.001),-75.]
        result=solve(domain,controls,relation_matrix=matrix,relation_upper_potential=upper)
        self.assertEqual(result['joint_relationships']['solver'],'clarabel_0.11.1')
        self.assertLessEqual(result['height_m'].ravel()[wall],25.+1e-6)
        np.testing.assert_array_equal(result['height_m'][controls.fixed],controls.height[controls.fixed])
        receiver,_=_d8_receivers(result['height_m'],domain,50.)
        self.assertEqual(np.flatnonzero(receiver<0).tolist(),[0])

    def test_incompatible_fixed_relationship_is_rejected(self):
        from scipy import sparse
        shape=(5,5);controls=Controls(shape);domain=np.ones(shape,bool)
        controls.add(domain,np.indices(shape)[0].astype(float),role='analytic',owner='fully-fixed')
        c=sparse.coo_matrix(([1.,-1.],([0,0],[24,0])),shape=(1,25)).tocsr()
        with self.assertRaisesRegex(ValueError,'Fixed surface relationship'):
            solve(domain,controls,relation_matrix=c,relation_upper_potential=np.array([-1.]))

    def test_native_detail_target_is_fitted_jointly_with_exact_controls_and_drainage(self):
        from scipy import sparse
        shape=(19,23);y,x=np.indices(shape);domain=np.ones(shape,bool)
        controls=Controls(shape);boundary=(y==0)|(y==18)|(x==0)|(x==22)
        plane=3.*y+.2*x
        controls.add(boundary,plane,role='analytic',owner='drained-plane')
        free=np.flatnonzero(~boundary.ravel());receiver=free-shape[1]
        c=sparse.coo_matrix((np.tile([-1.,1.],len(free)),
            (np.repeat(np.arange(len(free)),2),np.column_stack((free,receiver)).ravel())),
            shape=(len(free),domain.size)).tocsr()
        target=plane+12.*np.exp(-((x-11.)**2+(y-7.)**2)/7.)
        target[12,11]=1.  # An independently restored floor would hide this pit.
        results=[]
        for scale in (1e-13,1.,1e100):
            result=solve(domain,controls,material=MaterialPotential((0.,scale),(0.,100.)),
                relation_matrix=c,relation_upper_potential=np.full(len(free),-.001*scale/100.),
                target_height_m=target,target_weight=2.)
            z=result['height_m'];results.append(z)
            np.testing.assert_array_equal(z[boundary],plane[boundary])
            self.assertTrue(result['screening_applied'])
            self.assertFalse(result['post_solve_conditioning_applied'])
            self.assertGreater(result['target_fit']['constructor_raised_cells'],0)
            self.assertGreater(result['target_fit']['constructor_lowered_cells'],0)
            rec,_=_d8_receivers(z,domain,50.)
            self.assertEqual(np.flatnonzero(rec<0).tolist(),[0])
            self.assertGreater(z[7,11],plane[7,11]+3.)
        for z in results[1:]:np.testing.assert_allclose(z,results[0],rtol=0.,atol=1e-7)
        with self.assertRaisesRegex(ValueError,'explicit target and surface relationships'):
            solve(domain,controls,target_height_m=target,target_weight=2.)
        with self.assertRaisesRegex(ValueError,'nonnegative'):
            solve(domain,controls,target_height_m=target,target_weight=-1.)

    def test_material_anchor_precision_loss_and_effectively_unanchored_weights_fail(self):
        shape=(1,4);domain=np.ones(shape,bool);fixed=np.array([[True,False,False,True]])
        controls=Controls(shape);controls.add(fixed,np.array([[0.,0.,0.,.25]]),role='analytic',owner='strip')
        with self.assertRaisesRegex(ValueError,'Material precision'):
            solve(domain,controls,material=MaterialPotential((1e16,1e16+2.),(0.,1.)))
        with self.assertRaisesRegex(ValueError,'conductance contrast'):
            solve(domain,controls,conductance=np.array([[1e-100,1.,1.,1e-100]]))

    def test_infeasible_joint_certificate_retains_the_sparse_format(self):
        from scipy import sparse
        shape=(7,7);y,x=np.indices(shape);boundary=(x==0)|(y==0)|(x==6)|(y==6)
        controls=Controls(shape);controls.add(boundary,x+y,role='analytic',owner='plane')
        centre=np.ravel_multi_index((3,3),shape)
        c=sparse.coo_matrix(([1.,-1.,-1.,1.],([0,0,1,1],[centre,0,centre,0])),shape=(2,49)).tocsr()
        with self.assertRaises(SurfaceRelationshipFailure) as caught:
            solve(np.ones(shape,bool),controls,relation_matrix=c,relation_upper_potential=np.array([-1.,-1.]))
        data=caught.exception.arrays
        self.assertEqual(data['relation_format'].item(),'csr')
        recovered=sparse.csr_matrix((data['relation_data'],data['relation_indices'],data['relation_indptr']),
                                    shape=tuple(data['relation_shape']))
        recovered.check_format(full_check=True)
        self.assertLess(float(data['relation_bound']@data['dual_ray']),-.1)
        self.assertLess(float(np.abs(recovered.T@data['dual_ray']).max()),1e-6)
