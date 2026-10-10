"""Cëaroi adapter checks against pinned historical files, not model execution."""
import math
from pathlib import Path
import unittest

from world_model.contracts import GridSpec
from world_model.registration import NativeRegistrationChain,FittedSouthPolarGrid
from world_model.safe_io import file_identity,load_json,resolve_asset

PACKAGE = Path(__file__).resolve().parents[1]
PROJECT = PACKAGE.parents[1]
OBSERVATIONS = []


def stepwise(t,y,x):
    """Independent sequential version of the frozen native-map formula."""
    c,s = math.cos(math.radians(t["rotation_deg"])),math.sin(math.radians(t["rotation_deg"]))
    h,w = t["reduced_shape"]
    corners = [(c*r+s*q,-s*r+c*q) for r,q in ((0,0),(0,w),(h,0),(h,w))]
    hh,ww = (int(max(v[k] for v in corners)-min(v[k] for v in corners)+.5) for k in (0,1))
    oy = (h-1)/2-(c*(hh-1)+s*(ww-1))/2
    ox = (w-1)/2-(-s*(hh-1)+c*(ww-1))/2
    ry,rx = (y+.5)*h/t["source_shape"][0]-.5,(x+.5)*w/t["source_shape"][1]-.5
    if t["reflect"]:
        rx = w-1-rx
    yy,xx = c*(ry-oy)-s*(rx-ox),s*(ry-oy)+c*(rx-ox)
    y0,y1,x0,x1 = t["crop_yxyx"]
    wy = (yy-y0+.5)*t["scaled_shape"][0]/(y1-y0)-.5+t["offset_yx"][0]
    wx = (xx-x0+.5)*t["scaled_shape"][1]/(x1-x0)-.5+t["offset_yx"][1]
    return wy,wx


class LegacyRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.profile = load_json(PACKAGE/"profiles/cearoi_registration_reference_v1.json")

    def test_all_pinned_original_files_and_metadata_still_match(self):
        for row in self.profile["inputs"]:
            self.assertEqual(file_identity(resolve_asset(PROJECT,row["path"])),{k:row[k] for k in ("sha256","bytes")})
        for ref in self.profile["references"].values():
            self.assertEqual(load_json(resolve_asset(PROJECT,ref["original"]["path"])),ref["metadata"])
        self.assertEqual(len(self.profile["references"]),11)

    def test_ten_real_chains_centers_corners_inverse_and_jacobians(self):
        residuals,jerrors,count = [],[],0
        for slug,row in self.profile["references"].items():
            if row["kind"] != "continuous_chain":
                continue
            t = row["metadata"]
            chain = NativeRegistrationChain.from_dict(t)
            self.assertEqual(chain.source_shape,tuple(row["shape"]))
            grid = GridSpec("native-"+slug,self.profile["world_id"],chain.source_shape,"geographic_degrees",row["registration_asset_id"],"center")
            f = chain.world_pixels(grid)
            h,w = chain.source_shape
            for reference,points in (("center",((0,0),(h-1,w-1),((h-1)/2,(w-1)/2))),
                                     ("corner",((0,0),(h,w),(h,0),(0,w)))):
                for y,x in points:
                    shift = .5 if reference == "corner" else 0
                    wy,wx = stepwise(t,y-shift,x-shift)
                    actual = f.xy(y,x,reference=reference)
                    residuals.extend((abs(actual[0]-wx),abs(actual[1]-wy)))
                    self.assertLess(max(abs(actual[0]-wx),abs(actual[1]-wy)),1e-9)
                    iy,ix = f.row_col(*actual,reference=reference)
                    self.assertAlmostEqual(iy,y,delta=1e-7)
                    self.assertAlmostEqual(ix,x,delta=1e-7)
                    count += 1
            y,x = (h-1)/2,(w-1)/2
            p,p_y,p_x = stepwise(t,y,x),stepwise(t,y+1,x),stepwise(t,y,x+1)
            jac = (p_x[1]-p[1],p_y[1]-p[1],p_x[0]-p[0],p_y[0]-p[0])
            analytic = (f.transform[1],f.transform[2],f.transform[4],f.transform[5])
            for a,e in zip(analytic,jac):
                jerrors.append(abs(a-e))
                self.assertLess(abs(a-e),1e-10)
        self.assertEqual(count,70)
        OBSERVATIONS.append({"case":"ten_pinned_native_chains","samples":count,"max_world_pixel_error":max(residuals),"max_jacobian_component_error":max(jerrors),
            "scope":"continuous geometry only; no raster parity/adoption"})

    def test_saved_kt_coordinates_and_fitted_polar_metric(self):
        row = self.profile["references"]["kal_torith"]
        chain = NativeRegistrationChain.from_dict(row["metadata"])
        grid = GridSpec("kt",self.profile["world_id"],chain.source_shape,"geographic_degrees",row["registration_asset_id"],"center")
        bounds = self.profile["world_bounds_deg"]
        geo = chain.geographic(grid,north_deg=bounds["north"],south_deg=bounds["south"],west_deg=bounds["west"],east_deg=bounds["east"],radius_m=self.profile["radius_m"])
        for sample in self.profile["saved_diagnostic"]["metadata"]["samples"]:
            lat,lon = geo.latlon(*sample["native_yx"])
            a,b = sample["derived_lat_lon"]
            self.assertLess(max(abs(lat-a),abs((lon-b+180)%360-180)),1e-9)
        row = self.profile["references"]["polnaria"]
        fit = row["metadata"]["fitted"]
        p = FittedSouthPolarGrid(GridSpec("pol",self.profile["world_id"],tuple(row["shape"]),"fitted_south_polar",row["registration_asset_id"],"center"),self.profile["radius_m"],
            tuple(fit["center_xy"]),fit["px_per_deg_colat"],fit["lon_rotation_deg"],fit["lon_flipped"],self.profile["polar_supported_colat_deg"])
        cx,cy = fit["center_xy"]
        metric = p.local_metric(cy,cx+149*20)
        radial = self.profile["radius_m"]*math.pi/180/149
        self.assertAlmostEqual(metric["column_step_m"],radial,delta=1e-10)
        self.assertAlmostEqual(metric["row_step_m"],radial*math.sin(math.pi/9)/(math.pi/9),delta=1e-10)
        self.assertAlmostEqual(p.latlon(cy,cx+149*20)[0],-70,places=12)
        self.assertAlmostEqual(p.latlon(cy,cx+149*20)[1],3,places=12)
