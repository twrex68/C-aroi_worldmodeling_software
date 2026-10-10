from dataclasses import replace
import math
import unittest

from world_model.contracts import ContractError, GridSpec
from world_model.registration import FittedSouthPolarGrid, NativeRegistrationChain

OBSERVATIONS = []


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.chain = NativeRegistrationChain((400, 600), (100, 150), True, 27,
            (10, 160, 12, 170), (120, 126), (40, 300), (481, 1024), .8)
        self.grid = GridSpec("native", "other-world", (400, 600), "geographic_degrees", "registration", "center")

    def test_chain_matches_separate_stepwise_oracle_and_inverse(self):
        # Stepwise scalar counterpart of the diagnostic; no affine coefficients.
        t = self.chain
        angle = math.radians(27)
        c, s = math.cos(angle), math.sin(angle)
        corners = [(c*y+s*x, -s*y+c*x) for y, x in ((0,0),(0,150),(100,0),(100,150))]
        shape = tuple(int(max(p[i] for p in corners)-min(p[i] for p in corners)+.5) for i in (0,1))
        off = ((99-c*(shape[0]-1)-s*(shape[1]-1))/2, (149+s*(shape[0]-1)-c*(shape[1]-1))/2)
        frame = t.world_pixels(self.grid)
        residuals = []
        for reference, points in (("center", ((0,0),(399,599),(199.25,299.125))), ("corner", ((0,0),(400,600),(400,0),(0,600)))):
            for y, x in points:
                d = .5 if reference == "corner" else 0
                ry, rx = (y-d+.5)/4-.5, 149-((x-d+.5)/4-.5)
                oy, ox = c*(ry-off[0])-s*(rx-off[1]), s*(ry-off[0])+c*(rx-off[1])
                expected = ((ox-12+.5)*126/158-.5+300, (oy-10+.5)*120/150-.5+40)
                actual = frame.xy(y, x, reference=reference)
                residuals.extend(abs(a-e) for a,e in zip(actual,expected))
                for a,e in zip(actual,expected):
                    self.assertAlmostEqual(a,e,places=11)
                yy, xx = frame.row_col(*actual, reference=reference)
                self.assertAlmostEqual(y,yy,places=9)
                self.assertAlmostEqual(x,xx,places=9)
        OBSERVATIONS.append({"case":"reflected_rotated_chain", "max_world_pixel_error":max(residuals), "samples":7})

    def test_historical_kt_saved_diagnostic_and_kalu_centers(self):
        kt = NativeRegistrationChain((6790,8192),(848,1024),False,335.5,(107,1068,134,1032),(116,108),(-2,515),(481,1024),.1204336092286456)
        grid = replace(self.grid, shape=kt.source_shape)
        geo = kt.geographic(grid,north_deg=84.375,south_deg=-84.375,west_deg=0,east_deg=360,radius_m=10512070)
        residuals = []
        for y,x,lat,lon in ((3395,1638.4,69.6751481583537,190.6944742765402),(3395,6553.6,58.885395916044004,214.33320092131524)):
            a,b = geo.latlon(y,x)
            error = max(abs(a-lat),abs((b-lon+180)%360-180))
            residuals.append(error)
            self.assertLess(error,1e-9)
        kalu = NativeRegistrationChain((5462,8192),(682,1024),False,0,(70,631,74,775),(100,124),(70,415),(481,1024),.17756443496185823)
        # Independent no-rotation algebra for the central sample.
        f = kalu.world_pixels(replace(self.grid, shape=kalu.source_shape))
        x,y = f.xy(2730.5,4095.5)
        self.assertAlmostEqual(y,((341-.5)-70+.5)*100/561-.5+70,places=12)
        self.assertAlmostEqual(x,((512-.5)-74+.5)*124/701-.5+415,places=12)
        OBSERVATIONS.append({"case":"saved_KT_diagnostic_20260920", "samples":2, "max_degree_error":max(residuals), "tolerance_deg":1e-9})

    def test_quadrants_identity_and_reflection_orientation(self):
        for angle in (0,90,180,270,360,-90):
            t = NativeRegistrationChain((3,5),(3,5),False,angle,(0,5,0,3) if angle%180 else (0,3,0,5),
                (5,3) if angle%180 else (3,5),(0,0),(8,8),1)
            frame = t.world_pixels(replace(self.grid,shape=(3,5)))
            if angle%360 == 0:
                self.assertEqual(frame.xy(0,0),(0,0))
            corners = [frame.xy(y,x) for y,x in ((0,0),(2,0),(0,4),(2,4))]
            self.assertEqual(sorted(corners),sorted((x,y) for y in (0,t.scaled_shape[0]-1) for x in (0,t.scaled_shape[1]-1)))
        t = NativeRegistrationChain((3,5),(3,5),True,0,(0,3,0,5),(3,5),(0,0),(8,8),1)
        self.assertEqual(t.world_pixels(replace(self.grid,shape=(3,5))).xy(0,0),(4,0))

    def test_polar_fit_orientation_reflection_and_limit_at_center(self):
        grid = replace(self.grid,shape=(8192,8192),coordinate_system="fitted_south_polar")
        p = FittedSouthPolarGrid(grid,10512070,(4032.,4097.5),149.,357.,False,90)
        for flip in (False,True):
            p = replace(p,lon_flipped=flip)
            for lat,lon in ((-90,45),(-80,0),(-75,90),(-70,-170)):
                theta = math.radians((-lon if flip else lon)+357)
                expected = (4097.5+(lat+90)*149*math.sin(theta),4032+(lat+90)*149*math.cos(theta))
                actual = p.row_col(lat,lon)
                for a,e in zip(actual,expected):
                    self.assertAlmostEqual(a,e,places=10)
                la,lo = p.latlon(*actual)
                self.assertAlmostEqual(la,lat,places=11)
                if lat != -90:
                    self.assertLess(abs((lo-lon+180)%360-180),1e-10)
        metric = p.local_metric(4097.5,4032)
        scale = 10512070*math.pi/180/149
        self.assertEqual(metric["row_step_m"],scale)
        self.assertEqual(metric["column_step_m"],scale)
        self.assertEqual(metric["local_area_m2"],scale**2)
        OBSERVATIONS.append({"case":"polar_center_inherited_zero_step_corrected", "new_step_m":scale, "inherited_step_m":0})

    def test_polar_corner_convention_and_known_radial_tangent_scales(self):
        p = FittedSouthPolarGrid(replace(self.grid,shape=(101,101),coordinate_system="fitted_south_polar"),2400000,(50.,50.),1.,0.,False,80)
        scale = 2400000*math.pi/180
        metric = p.local_metric(50,80)
        self.assertAlmostEqual(metric["column_step_m"],scale,places=9)
        self.assertAlmostEqual(metric["row_step_m"],scale*3/math.pi,places=9)
        self.assertAlmostEqual(metric["local_area_m2"]/(scale**2),3/math.pi,places=14)
        self.assertEqual(p.latlon(50.5,80.5,reference="corner"),p.latlon(50,80))
        self.assertEqual(p.row_col(-60,0),(50,80))
        for args in ((0,0),(50,0)):
            with self.assertRaises(ContractError):
                replace(p,max_colat_deg=10).latlon(*args)

    def test_malformed_chain_and_polar_refused(self):
        for changes in ({"reflect":1},{"source_shape":(True,600)},{"crop_yxyx":(0,999,0,2)},
                        {"offset_yx":(0,1.5)},{"nominal_scale":0},{"rotation_deg":float("nan")},
                        {"scaled_shape":(120,2048)},{"crop_yxyx":(5,5,1,2)}):
            with self.assertRaises(ContractError):
                replace(self.chain,**changes)
        with self.assertRaises(ContractError):
            self.chain.world_pixels(replace(self.grid,cell_reference="corner"))
        with self.assertRaises(ContractError):
            self.chain.geographic(self.grid,north_deg=20,south_deg=30,west_deg=0,east_deg=360,radius_m=1)
        for changes in ({"px_per_deg_colat":0},{"lon_flipped":1},{"max_colat_deg":180},{"radius_m":float("inf")},{"center_xy":[0,0]}):
            p = FittedSouthPolarGrid(replace(self.grid,coordinate_system="fitted_south_polar"),1,(0.,0.),10.,0.,False,120)
            with self.assertRaises(ContractError):
                replace(p,**changes)
