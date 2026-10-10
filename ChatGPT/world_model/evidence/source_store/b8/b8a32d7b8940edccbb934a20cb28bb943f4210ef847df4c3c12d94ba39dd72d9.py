from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
import math
from pathlib import Path
import random
import time
import unittest

from world_model.cell_area import (AreaIntegrationError, AreaLimits, PI, _Interval,
                                   degree_cell_frame_from_world_pixels, finite_cell_area, selected_cell_areas)
from world_model.contracts import ContractError, GridSpec, WorldSpec
from world_model.geometry import AffineRegistration, GeographicGrid
from world_model.registration import FittedSouthPolarGrid, NativeRegistrationChain
from world_model.safe_io import load_json
from world_model.tests.area_oracles import DECIMAL_PI, geographic_boundary_area, polar_boundary_area

PACKAGE=Path(__file__).resolve().parents[1]
OBSERVATIONS=[]
LIMITS=AreaLimits(32,1e-5,1e-12,256)


def world(profile="example_world_v1.json",radius=None):
    value=WorldSpec.from_dict(load_json(PACKAGE/"profiles"/profile))
    return value if radius is None else replace(value,planet=replace(value.planet,radius_m=radius))


def geo(w,transform=(175.,2.,.4,60.,-.3,-3.),shape=(3,5),reference="corner"):
    return GeographicGrid(AffineRegistration("tile",w.world_id,"registration","geographic_degrees",shape,reference,transform),w.planet.radius_m)


def polar(w,shape=(101,101),center=(50.,50.),ppd=1.,support=80):
    return FittedSouthPolarGrid(GridSpec("polar",w.world_id,shape,"fitted_south_polar","registration","center"),
                               w.planet.radius_m,center,ppd,0.,False,support)


class CellAreaTests(unittest.TestCase):
    def encloses(self,result,expected):
        self.assertTrue(result["passed"])
        self.assertLessEqual(Decimal.from_float(result["lower_bound_m2"]),expected)
        self.assertGreaterEqual(Decimal.from_float(result["upper_bound_m2"]),expected)
        error=abs(Decimal.from_float(result["area_m2"])-expected)
        self.assertLessEqual(error,Decimal.from_float(result["absolute_error_bound_m2"]))
        self.assertLessEqual(result["absolute_error_bound_m2"],result["requested_bound_m2"])

    def test_pi_and_basic_outward_operations_enclose_exact_rationals(self):
        self.assertLess(Decimal.from_float(PI.lo),DECIMAL_PI)
        self.assertGreater(Decimal.from_float(PI.hi),DECIMAL_PI)
        rng=random.Random(20261010)
        for _ in range(100):
            a,b=rng.uniform(-1e5,1e5),rng.uniform(1,1e5)
            x,y=_Interval.exact(a),_Interval.exact(b)
            for result,exact in ((x+y,Fraction(a)+Fraction(b)),(x-y,Fraction(a)-Fraction(b)),
                                 (x*y,Fraction(a)*Fraction(b)),(x/y,Fraction(a)/Fraction(b)),(x.square(),Fraction(a)**2)):
                self.assertLessEqual(Fraction(result.lo),exact)
                self.assertGreaterEqual(Fraction(result.hi),exact)

    def test_axis_aligned_whole_sphere_and_cap(self):
        w=world()
        g=geo(w,(-180.,30.,0.,90.,0.,-30.),(6,12))
        result=selected_cell_areas(g,tuple((r,c) for r in range(6) for c in range(12)),world=w,limits=LIMITS)
        with localcontext() as context:
            context.prec=80
            expected=4*DECIMAL_PI*Decimal.from_float(w.planet.radius_m)**2
        self.encloses(result|{"area_m2":result["total_area_m2"],"requested_bound_m2":math.inf},expected)
        for r in range(6):
            actual=finite_cell_area(g,r,0,world=w,limits=LIMITS)
            self.encloses(actual,geographic_boundary_area(g.registration.transform,"corner",r,0,w.planet.radius_m))
        OBSERVATIONS.append({"case":"whole_sphere_finite_cells", "radius_m":w.planet.radius_m,
                             "oracle_area_m2":str(expected),"result":result})

    def test_rotated_sheared_reflected_cells_against_boundary_integral(self):
        w=world()
        results=[]
        for t in ((175.,2.,.4,60.,-.3,-3.),(185.,-2.,-.4,60.,-.3,-3.),(2.,.8,1.1,-50.,2.2,-.7),
                  (350.,8.,-4.,10.,3.,6.)):
            g=geo(w,t)
            for row,col in ((0,0),(1,2),(2,4)):
                result=finite_cell_area(g,row,col,world=w,limits=LIMITS)
                expected=geographic_boundary_area(t,"corner",row,col,w.planet.radius_m)
                self.encloses(result,expected)
                results.append({"transform":list(t),"cell_reference":"corner","radius_m":w.planet.radius_m,
                                "oracle_area_m2":str(expected),"result":result})
        OBSERVATIONS.append({"case":"rotated_finite_cell_oracles","samples":results})

    def test_center_corner_equivalence_and_radius_scaling(self):
        w=world()
        g=geo(w)
        t=g.registration.transform
        centered=replace(g,registration=replace(g.registration,cell_reference="center",transform=(t[0]+(t[1]+t[2])/2,t[1],t[2],t[3]+(t[4]+t[5])/2,t[4],t[5])))
        a=finite_cell_area(g,1,2,world=w,limits=LIMITS)
        b=finite_cell_area(centered,1,2,world=w,limits=LIMITS)
        self.assertAlmostEqual(a["area_m2"]/b["area_m2"],1,places=14)
        ww=world(radius=w.planet.radius_m*2)
        c=finite_cell_area(replace(g,radius_m=ww.planet.radius_m),1,2,world=ww,limits=LIMITS)
        self.assertEqual(c["area_m2"],4*a["area_m2"])

    def test_near_pole_tiny_degree_cell_stays_stable(self):
        w=world()
        g=geo(w,(0.,1e-6,0.,89.999999,0.,-1e-7),(2,2))
        result=finite_cell_area(g,0,0,world=w,limits=AreaLimits(32,1e-20,1e-12,4))
        self.encloses(result,geographic_boundary_area(g.registration.transform,"corner",0,0,w.planet.radius_m))

    def test_rotated_subdivision_additivity(self):
        w=world()
        large=geo(w,(170.,12.,-4.,10.,6.,8.),(1,1))
        small=geo(w,(170.,4.,-2.,10.,2.,4.),(2,3))
        parent=finite_cell_area(large,0,0,world=w,limits=LIMITS)
        children=selected_cell_areas(small,tuple((r,c) for r in range(2) for c in range(3)),world=w,limits=LIMITS)
        self.assertLess(abs(parent["area_m2"]-children["total_area_m2"]),parent["absolute_error_bound_m2"]+children["absolute_error_bound_m2"])

    def test_polar_pole_cell_and_broad_cells_against_green_oracle(self):
        w=world()
        results=[]
        for p,row,col in ((polar(w),50,50),(polar(w),50,80),(polar(w),14,21),
                          (polar(w,shape=(3,3),center=(1.,1.),ppd=.02,support=170),1,1),
                          (polar(w,shape=(3,3),center=(1.,1.),ppd=.05,support=170),1,2)):
            result=finite_cell_area(p,row,col,world=w,limits=LIMITS)
            expected=polar_boundary_area(p.center_xy,p.px_per_deg_colat,row,col,p.radius_m)
            self.encloses(result,expected)
            results.append({"center_xy":list(p.center_xy),"px_per_deg_colat":p.px_per_deg_colat,
                            "radius_m":p.radius_m,"oracle_area_m2":str(expected),"result":result})
        center_area=results[0]["result"]["area_m2"]
        self.assertGreater(center_area,0)
        self.assertLess(center_area,polar(w).local_metric(50,50)["local_area_m2"])
        OBSERVATIONS.append({"case":"polar_finite_cell_oracles","samples":results})

    def test_polar_longitude_rotation_and_reflection_do_not_change_area(self):
        w=world()
        p=polar(w)
        a=finite_cell_area(p,30,60,world=w,limits=LIMITS)
        b=finite_cell_area(replace(p,lon_rotation_deg=177.,lon_flipped=True),30,60,world=w,limits=LIMITS)
        self.assertEqual(a,b)

    def test_polar_subdivision_additivity(self):
        w=world()
        p=polar(w,shape=(1,1),center=(0.,0.),ppd=.1,support=100)
        child=polar(w,shape=(2,2),center=(.5,.5),ppd=.2,support=100)
        a=finite_cell_area(p,0,0,world=w,limits=LIMITS)
        b=selected_cell_areas(child,((0,0),(0,1),(1,0),(1,1)),world=w,limits=LIMITS)
        self.assertLess(abs(a["area_m2"]-b["total_area_m2"]),a["absolute_error_bound_m2"]+b["absolute_error_bound_m2"])

    def test_polar_center_inside_but_corner_outside_refuses(self):
        w=world()
        p=polar(w,support=30.1)
        self.assertEqual(p.latlon(50,80)[0],-60)
        with self.assertRaises(ContractError):
            finite_cell_area(p,50,80,world=w,limits=LIMITS)

    def test_explicit_native_padding_adapter_keeps_whole_grid_gate(self):
        w=world()
        source=AffineRegistration("padded",w.world_id,"registration","world_pixels",(6,3),"center",(0.,1.,0.,-2.,0.,1.))
        degree=degree_cell_frame_from_world_pixels(source,world_shape=(3,3),north_deg=90,south_deg=-90,west_deg=0,east_deg=360)
        self.assertEqual(degree.xy(3,1),(180.,0.))
        with self.assertRaises(ContractError): GeographicGrid(degree,w.planet.radius_m)
        valid=finite_cell_area(degree,3,1,world=w,limits=LIMITS)
        self.encloses(valid,geographic_boundary_area(degree.transform,"center",3,1,w.planet.radius_m))
        with self.assertRaises(ContractError): finite_cell_area(degree,0,1,world=w,limits=LIMITS)
        for changes in ({"world_shape":[3,3]}, {"world_shape":(0,3)}, {"north_deg":-90}, {"east_deg":361}):
            kw=dict(world_shape=(3,3),north_deg=90,south_deg=-90,west_deg=0,east_deg=360)
            kw.update(changes)
            with self.assertRaises(ContractError): degree_cell_frame_from_world_pixels(source,**kw)

    def test_direct_degree_frame_refuses_overlap_and_foreign_units(self):
        w=world()
        for frame in (AffineRegistration("bad",w.world_id,"registration","geographic_degrees",(1,1),"corner",(0.,361.,0.,1.,0.,-1.)),
                      AffineRegistration("bad",w.world_id,"registration","projected_metres",(1,1),"corner",(0.,1.,0.,1.,0.,-1.))):
            with self.assertRaises(ContractError): finite_cell_area(frame,0,0,world=w,limits=LIMITS)

    def test_two_world_polar_radii_and_identity(self):
        a,b=world(),world("cearoi_v1.json")
        pa,pb=polar(a),polar(b)
        ra=finite_cell_area(pa,50,80,world=a,limits=LIMITS)
        rb=finite_cell_area(pb,50,80,world=b,limits=LIMITS)
        self.assertAlmostEqual(rb["area_m2"]/ra["area_m2"],(b.planet.radius_m/a.planet.radius_m)**2,places=12)
        with self.assertRaises(ContractError): finite_cell_area(pa,50,80,world=b,limits=LIMITS)

    def test_nonconvergence_and_unattainable_roundoff_tolerance_refuse(self):
        w=world()
        for g in (geo(w),polar(w)):
            r,c=(0,0) if isinstance(g,GeographicGrid) else (50,80)
            for limits in (AreaLimits(1,1e-20,1e-15,1),AreaLimits(32,1e-20,1e-18,1)):
                with self.assertRaises(AreaIntegrationError) as caught:
                    finite_cell_area(g,r,c,world=w,limits=limits)
                self.assertFalse(caught.exception.diagnostic["passed"])

    def test_shape_type_world_limits_duplicates_and_overflow_refused(self):
        w=world()
        g=geo(w)
        for cell in ((True,0),(-1,0),(3,0),(0,5)):
            with self.assertRaises(ContractError): finite_cell_area(g,*cell,world=w,limits=LIMITS)
        for cells in ([ (0,0) ],(),((0,0),(0,0)),((0,0,0),)):
            with self.assertRaises(ContractError): selected_cell_areas(g,cells,world=w,limits=LIMITS)
        with self.assertRaises(ContractError): selected_cell_areas(g,((0,0),(1,0)),world=w,limits=replace(LIMITS,max_cells=1))
        with self.assertRaises(ContractError): finite_cell_area(g,0,0,world=replace(w,world_id="other"),limits=LIMITS)
        huge=world(radius=1e308)
        with self.assertRaises(ContractError): finite_cell_area(replace(g,radius_m=huge.planet.radius_m),0,0,world=huge,limits=LIMITS)
        for changes in ({"max_series_terms":True},{"max_series_terms":65},{"relative_tolerance":1},{"absolute_tolerance_m2":-1},
                        {"max_cells":16385},{"absolute_tolerance_m2":0,"relative_tolerance":0}):
            with self.assertRaises(ContractError): replace(LIMITS,**changes)

    def test_pinned_native_and_fitted_polar_sample_areas(self):
        profile=load_json(PACKAGE/"profiles/cearoi_registration_reference_v1.json")
        w=world("cearoi_v1.json")
        samples=[]
        padding=[]
        for slug,ref in profile["references"].items():
            shape=tuple(ref["shape"])
            grid=GridSpec("native-"+slug,w.world_id,shape,"geographic_degrees" if ref["kind"]=="continuous_chain" else "fitted_south_polar",ref["registration_asset_id"],"center")
            if ref["kind"]=="continuous_chain":
                b=profile["world_bounds_deg"]
                g=degree_cell_frame_from_world_pixels(NativeRegistrationChain.from_dict(ref["metadata"]).world_pixels(grid),world_shape=tuple(ref["metadata"]["world_shape"]),north_deg=b["north"],south_deg=b["south"],west_deg=b["west"],east_deg=b["east"])
                for r,c in ((0,0),(0,shape[1]-1),(shape[0]-1,0),(shape[0]-1,shape[1]-1)):
                    try:
                        finite_cell_area(g,r,c,world=w,limits=LIMITS)
                    except ContractError as exc:
                        self.assertIn("crosses a pole",str(exc))
                        padding.append({"slug":slug,"cell":[r,c],"reason":str(exc)})
                points=((shape[0]//2,shape[1]//2),(shape[0]//3,shape[1]//3))
            else:
                fit=ref["metadata"]["fitted"]
                g=FittedSouthPolarGrid(grid,w.planet.radius_m,tuple(fit["center_xy"]),fit["px_per_deg_colat"],fit["lon_rotation_deg"],fit["lon_flipped"],profile["polar_supported_colat_deg"])
                points=((4097,4032),(4098,4032),(4097,7012),(1024,1024))
            for r,c in points:
                result=finite_cell_area(g,r,c,world=w,limits=LIMITS)
                if isinstance(g,AffineRegistration):
                    oracle=geographic_boundary_area(g.transform,"center",r,c,w.planet.radius_m)
                    geometry={"kind":"geographic","transform":list(g.transform),"cell_reference":"center"}
                else:
                    oracle=polar_boundary_area(g.center_xy,g.px_per_deg_colat,r,c,w.planet.radius_m)
                    geometry={"kind":"polar","center_xy":list(g.center_xy),"px_per_deg_colat":g.px_per_deg_colat}
                self.encloses(result,oracle)
                samples.append({"slug":slug,"geometry":geometry,"radius_m":w.planet.radius_m,"oracle_area_m2":str(oracle),"result":result})
        self.assertEqual(len(samples),24)
        self.assertTrue(padding)
        OBSERVATIONS.append({"case":"pinned_native_finite_cell_areas","samples":samples,"refused_padding_cells":padding,
                             "scope":"registered footprint areas only; masks, adoption and global totals not inferred"})

    def test_bounded_small_area_windows_measured_cost(self):
        w=world("cearoi_v1.json")
        cases=[]
        for g,cells in ((geo(w),tuple((r,c) for r in range(3) for c in range(5))),
                        (polar(w,shape=(8192,8192),center=(4032.,4097.5),ppd=149.,support=90),
                         tuple((r,c) for r in range(4089,4105) for c in range(7004,7020)))):
            start=time.perf_counter()
            result=selected_cell_areas(g,cells,world=w,limits=LIMITS)
            elapsed=time.perf_counter()-start
            self.assertTrue(result["passed"])
            cases.append({"kind":"geographic" if isinstance(g,GeographicGrid) else "polar", "seconds":elapsed,
                          "count":result["count"],"total_area_m2":result["total_area_m2"],
                          "error_bound_m2":result["absolute_error_bound_m2"],
                          "maximum_series_terms":max(x["series_terms"] for x in result["cells"])})
        OBSERVATIONS.append({"case":"bounded_finite_area_windows","cases":cases,"scope":"small CPU-only calls inside normal bounded fixture job; no whole-grid estimate"})
