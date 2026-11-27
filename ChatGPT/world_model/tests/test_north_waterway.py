"""Checking wet support, guide endpoints and public fairway requests on a small straight river."""
import json
import math
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import execute
from world_model.lp_north_confluence import NorthernStage, unit_xyz
from world_model.lp_north_waterway import NorthernCourse, north_sections, sample_wet_depth
from world_model.lp_waterway import SCHEMA


def equator():
    radius = 10512070.
    degree = math.degrees(100./radius)
    wet = np.ones((105,155),dtype=bool)
    y,x = np.indices(wet.shape)
    return NorthernCourse(('carrand','junction'),np.array([[100.,100.],[100.,110.],[100.,140.]]),
        np.array([0.,1000.,4000.]),np.array([100.,100.,95.]),np.array([50,0]),wet,
        9.+.01*x+.02*y,radius,(0.,degree,0.,100*degree,0.,-degree),{}, {},
        dict(maximum_length_m=24.384,maximum_beam_m=9.144,minimum_simultaneous_vessels=2),1000.,{})


class NorthernWaterwayTests(unittest.TestCase):
    def test_turn_field_honours_all_shared_anchors_and_is_level_across_cargo_rotation(self):
        base = equator()
        places = dict(carrand=(20,20,300.),carrand_main_confluence=(180,220,100.),falls_head=(340,460,5.),
                      osul=(10,450,250.),wuran=(250,500,210.),wuran_osul_confluence=(120,300,175.))
        def link(name,start,end,levels):
            a,b = (unit_xyz(base.affine,*p) for p in (start,end))
            arc = np.arctan2(np.linalg.norm(np.cross(a,b)),a@b)
            return replace(base,name=name,native_yx=np.array([start,end]),stages_m=np.array(levels),
                           chainage_m=np.array([0.,base.radius_m*arc]))
        reaches = []
        for a,b in [('carrand','carrand_main_confluence'),('carrand_main_confluence','falls_head'),
                    ('osul','wuran_osul_confluence'),('wuran','wuran_osul_confluence'),
                    ('wuran_osul_confluence','carrand_main_confluence')]:
            y,x,z = places[a]
            end_y,end_x,end_z = places[b]
            reaches.append(link((a,b),(y,x),(end_y,end_x),(z,end_z)))
        shores = {}
        for name in ('carrand','wuran','osul'):
            y,x,z = places[name]
            shores[name] = link((name+'_port',name),(y,x),(y-1,x),(z,z))
        common = NorthernStage(reaches,shores)
        for reach in reaches:
            np.testing.assert_allclose(common.evaluate(*reach.native_yx.T),reach.stages_m,rtol=0,atol=1.e-8)
        for i,node in enumerate(common.nodes):
            phase = np.linspace(0.,2*np.pi,91)
            y,x = common.local_planes[i].native(39.76*np.cos(phase),39.76*np.sin(phase))
            np.testing.assert_array_equal(common.evaluate(y,x),np.full(len(phase),node.level_m))
            inside = np.arange(0,len(phase),2)
            np.testing.assert_array_equal(common.evaluate(y[inside],x[inside]),common.evaluate(y,x)[inside])

    def test_partial_bilinear_never_fills_a_dry_or_unsounded_native_cell(self):
        depths = np.array([[10.,14.,np.nan],[20.,np.nan,np.nan]])
        water = np.array([[True,True,False],[True,True,False]])
        y = np.array([.25,.75,0.,-.51,.25,.5])
        x = np.array([.25,.75,2.,0.,.5,.5])
        wet, depth = sample_wet_depth(depths,water,y,x)
        np.testing.assert_array_equal(wet,[True,True,False,False,True,True])
        self.assertAlmostEqual(depth[0],(10*9+14*3+20*3)/15)
        self.assertAlmostEqual(depth[4],(10*3+14*3+20)/7)
        self.assertTrue(np.isnan(depth[[1,2,3,5]]).all())

    def test_full_and_overlapping_dispatch_match_signed_centre_and_independent_lateral_plane(self):
        course = equator()
        a = north_sections(course,0,81)
        b = north_sections(course,15,41)
        for name in a:
            expected = a[name] if name=='offset_m' else a[name][15:41]
            np.testing.assert_array_equal(b[name],expected)
        m = len(a['offset_m'])//2
        np.testing.assert_allclose(a['stage_m'][[0,20,-1],m],[100.,100.,95.])
        np.testing.assert_allclose(a['native_x'][[0,20,-1],m],[100.,110.,140.],atol=1e-8)
        expected_depth = 9.+.01*a['native_x']+.02*(a['native_y']-50)
        np.testing.assert_allclose(a['stage_m']-a['bed_m'],expected_depth,atol=1e-10)
        request = dict(schema=SCHEMA,waterway='northern',reach=0,station_cells=[15,41])
        with TemporaryDirectory() as temp, patch('world_model.lp_north_waterway.load_north',return_value=[course]):
            temp = Path(temp)
            filename = temp/'request.json'
            filename.write_text(json.dumps(request))
            first = execute(filename,temp,temp/'out')
            self.assertTrue(first['cargo']['sectional_pass'])
            self.assertEqual(first['cargo']['folded_cargo_corridor_quads'],0)
            self.assertEqual(first,execute(filename,temp,temp/'out',resume=True))
            request['reach'] = True
            filename.write_text(json.dumps(request))
            with self.assertRaises(ContractError):
                execute(filename,temp,temp/'invalid')

