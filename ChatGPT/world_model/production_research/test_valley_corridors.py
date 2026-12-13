"""Manufactured locked walls, long reaches and rotation invariance."""
import numpy as np
from .test_valley_refinement import example
from .valley_corridors import corridors, support_floors


def run_examples():
    from .test_valley_refinement import run_examples as baseline
    assert len(baseline())==18
    results = {}
    for pitch in ((50,50),(40,32),(25,25)):
        for kind in ('straight','offset','bend','fork','slot','sinuous'):
            z,to,mask = example(kind,pitch)
            x = z.shape[1]//2
            if kind=='slot':
                mask[:,[x-1,x+1]] = False
            original = z.copy()
            v,stats = corridors(z,to,mask,pitch)
            np.testing.assert_array_equal(z,original)
            np.testing.assert_array_equal(v[~mask],z[~mask])
            grid = np.arange(z.size).reshape(z.shape)
            rot = np.argsort(np.rot90(grid).ravel())[np.rot90(to)]
            other,_ = corridors(np.rot90(z),rot,np.rot90(mask),pitch[::-1])
            err = float(abs(other-np.rot90(v)).max())
            assert err < 1.e-6
            stats['rotation_error_m'] = err
            if kind=='straight':
                np.testing.assert_allclose(v,z,rtol=0,atol=1.e-8)
            else:
                assert stats['changed']>0
            if kind=='slot':
                valid = mask[:,x]
                rise = v[valid,x+1]-v[valid,x]
                assert np.allclose(rise,.34*pitch[1])
                stats['locked_bank_rise_m'] = float(rise.max())
                wall = z.copy()
                wall[:,:x] -= 100
                np.testing.assert_array_equal(support_floors(wall,mask,pitch),wall)
            if kind=='offset':
                shift = abs(np.argmin(v,axis=1)-x)*pitch[1]
                assert shift.max()>0
                stats['shift_m'] = int(shift.max())
            results[str(pitch)+' '+kind] = stats
    return results


def test_corridors():
    run_examples()
