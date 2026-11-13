"""Physical-distance and witnessed-interface oracles for the metric extension."""
import ast
import math
from pathlib import Path
import unittest
import tempfile
import json
import numpy as np
import cearoi_metric_v1 as M
import l3_plains_stage_v136 as old
import l3_plains_stage_v137 as new
from world_model.contracts import ContractError
from world_model.district_carver import prepare_metric_control_interface
from world_model.tests.test_district_connectivity import barrier


def frame(shape=(41, 41)):
    return dict(H=shape[0], W=shape[1], lat_n=60., lon_w=80.,
        dlat_deg=49./(M.KM_PER_DEG*1000),
        dlon_deg=25./(M.KM_PER_DEG*1000*math.cos(math.radians(60.))))


def repair(module, z, fixed, outlets, **kwargs):
    return module.repair_district_connectivity(z, fixed, outlets, enabled=True,
        max_cut_m=20., max_breach_m=2000., minimum_grade=.002, valley_slope_deg=8., **kwargs)


class MetricCarverTests(unittest.TestCase):
    def test_preparation_profile_cannot_enter_terrain_execution(self):
        from world_model.district_carver import execute
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); profile=root/'profile.json'
            profile.write_text(json.dumps(dict(schema='metric-control-interface-v1',execution_ready=False)))
            with self.assertRaises(ContractError):
                execute(profile,root,root/'output')
            self.assertFalse((root/'output').exists())

    def test_rectangular_boundary_matches_exhaustive_spherical_oracle(self):
        import l3_plains_stage_v138 as current
        f=frame(); g,_=current.district_latlon_geometry(f,(41,41))
        boundary=np.zeros((41,41),bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
        sy,sx=np.nonzero(boundary);la,lo=g.latlon(sy,sx)
        actual=current.district_boundary_distance(f)
        for y,x in ((0,0),(20,20),(3,30),(40,40),(39,1)):
            qa,qo=g.latlon(y,x)
            expected=float(np.min(M.gc_km(qa,qo,la,lo)))*1000
            self.assertAlmostEqual(actual[y,x],expected,delta=1e-7)
        self.assertTrue(np.all(actual[boundary]<1e-7))
        old_tree=ast.parse(Path(new.__file__).read_text(encoding='utf-8'))
        new_tree=ast.parse(Path(current.__file__).read_text(encoding='utf-8'))
        self.assertEqual(ast.dump(old_tree),ast.dump(ast.Module(body=new_tree.body[:-1],type_ignores=[])))

    def test_default_and_inherited_functions_remain_exact(self):
        z, fixed, outlets = barrier()
        a, sa, ra = repair(old, z, fixed, outlets)
        b, sb, rb = repair(new, z, fixed, outlets)
        np.testing.assert_array_equal(a, b); self.assertEqual(ra, rb)
        for key in sa:
            np.testing.assert_array_equal(sa[key], sb[key])
        funcs = lambda module: {n.name: ast.dump(n) for n in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body if isinstance(n, ast.FunctionDef)}
        before, after = funcs(old), funcs(new)
        self.assertTrue(all(after[k] == v for k, v in before.items() if k != 'repair_district_connectivity'))
        z = np.array([[np.nan, -0.]], np.float32)
        result, _, _ = new.repair_district_connectivity(z, metric_frame={'invalid': True})
        self.assertEqual(result.tobytes(), z.tobytes())

    def test_row_metric_and_split_frame_match_analytical_steps(self):
        import l3_drainage_integrity_v17 as integrity
        f = frame(); g, metric = new.district_latlon_geometry(f, (41, 41))
        for y in (0, 20, 40):
            lat = f['lat_n']-(y+.5)*f['dlat_deg']
            dx = M.KM_PER_DEG*1000*f['dlon_deg']*math.cos(math.radians(lat))
            self.assertAlmostEqual(integrity._step_m(y, 20, 0, 1, g.kernel_params(0, 0)), dx, places=8)
            self.assertAlmostEqual(integrity._step_m(y, 20, 1, 1, g.kernel_params(0, 0)), math.hypot(49., dx), places=8)
        sub = dict(f, H=21, lat_n=f['lat_n']-20*f['dlat_deg'])
        _, sm = new.district_latlon_geometry(sub, (21, 41))
        for key in metric:
            np.testing.assert_allclose(sm[key], metric[key][20:], rtol=1e-12, atol=1e-12)
        with self.assertRaises(ValueError):
            new.district_latlon_geometry(dict(f, dlon_deg=f['dlon_deg']*3), (41, 41))
        with self.assertRaises(ValueError):
            new.district_latlon_geometry(dict(f, H=40), (41, 41))

    def test_widening_uses_spherical_metres_not_square_pixels(self):
        f = frame(); g, _ = new.district_latlon_geometry(f, (41, 41))
        z = np.full((41, 41), 300., np.float32); channel = np.zeros(z.shape); channel[20, 20] = 1.
        out, _, _ = new.dissect_metric(z, z, channel, np.full(z.shape, -1, np.int32),
            np.full(z.shape, 10.), np.full(z.shape, 150.), np.zeros(z.shape), 1., 1., 1.,
            np.zeros(z.shape, bool), np.zeros(z.shape, bool), 1., geometry=g, minimum_width_m=25.)
        for y, x in ((20, 25), (23, 20), (22, 22), (25, 20)):
            lat0 = math.radians(f['lat_n']-20.5*f['dlat_deg'])
            lat = math.radians(f['lat_n']-(y+.5)*f['dlat_deg'])
            dlon = math.radians((x-20)*f['dlon_deg'])
            hav = math.sin((lat-lat0)/2)**2+math.cos(lat0)*math.cos(lat)*math.sin(dlon/2)**2
            distance = 2*M.RADIUS_KM*1000*math.asin(math.sqrt(hav))
            expected = 300.-10.*max(0., 1.-distance/150.)**1.6
            self.assertAlmostEqual(float(out[y, x]), expected, delta=2e-5)
        self.assertLess(out[20, 25], out[25, 20])

    def test_metric_repair_preserves_controls_and_area_weighted_volume(self):
        z, fixed, outlets = barrier(); f = frame()
        result, stages, report = repair(new, z, fixed, outlets, metric_frame=f)
        self.assertTrue(np.all(result <= z)); np.testing.assert_array_equal(result[fixed], z[fixed])
        self.assertEqual(report['raw_interior_terminals'], 0)
        receiver = stages['receiver'].ravel(); ids = np.flatnonzero(receiver >= 0)
        self.assertTrue(np.all(result.ravel()[ids] > result.ravel()[receiver[ids]]))
        lat = f['lat_n']-(np.arange(41)+.5)*f['dlat_deg']
        area = 49.*M.KM_PER_DEG*1000*f['dlon_deg']*np.cos(np.radians(lat))[:, None]
        expected = float(np.sum((z.astype(float)-result)*area))
        self.assertAlmostEqual(report['cut_volume_m3'], expected, delta=expected*1e-6)
        self.assertFalse(report['scientific_acceptance'])

    def test_interface_accounts_for_inflow_outflow_and_rejects_unwitnessed_edges(self):
        y, x = np.mgrid[-1:42, -1:42]
        halo = (200.-2*y-.3*x).astype(np.float32); z = halo[1:-1, 1:-1].copy()
        authored = np.zeros(z.shape, bool); authored[20, 20] = True
        masks, report = prepare_metric_control_interface(z, halo, frame(), authored, context_width_m=100.)
        self.assertGreater(report['incoming_edges'], 0); self.assertGreater(report['outgoing_edges'], 0)
        self.assertEqual(report['raw_unaccounted_terminals'], 0)
        self.assertEqual(report['raw_cells_reaching_witnessed_ports'], z.size)
        self.assertFalse(masks['editable_proposal'][20, 20]); self.assertFalse(report['execution_ready'])
        self.assertFalse(report['ports_are_authored_outlets'])
        for sy, sx, ty, tx in masks['outgoing_yxyx']:
            self.assertGreater(float(z[sy, sx]), float(halo[ty+1, tx+1]))
            self.assertTrue(ty in (-1, 41) or tx in (-1, 41))
        changed = halo.copy(); changed[20, 20] += 1
        with self.assertRaisesRegex(ContractError, 'Exact one-cell'):
            prepare_metric_control_interface(z, changed, frame(), authored, context_width_m=100.)

    def test_interface_does_not_hide_interior_pits(self):
        y, x = np.mgrid[-1:42, -1:42]
        halo = (200.-2*y-.3*x).astype(np.float32); halo[21, 21] = 0
        masks, r = prepare_metric_control_interface(halo[1:-1, 1:-1], halo, frame(),
            np.zeros((41, 41), bool), context_width_m=100.)
        self.assertGreater(r['raw_unaccounted_terminals'], 0)
        self.assertFalse(r['raw_interface_complete']); self.assertFalse(r['execution_ready'])
        self.assertFalse(masks['outlets'][20, 20])


if __name__ == '__main__':
    unittest.main()
