from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
import random
import unittest

from world_model.contracts import ContractError, WorldSpec
from world_model.fields import PhaseAxis
from world_model.lake_storage import (LakePhaseInput, LakeSolveError, LakeSolverLimits,
                                      LakeSpec, StorageRating, route_lake_period, solve_periodic_lake)
from world_model.safe_io import load_json

OBSERVATIONS = []
PACKAGE = Path(__file__).resolve().parents[1]


def setup(profile="example_world_v1.json", substeps=4):
    world = WorldSpec.from_dict(load_json(PACKAGE/"profiles"/profile))
    year = world.planet.year_s
    axis = PhaseAxis("year", world.world_id, year, (0., year*.2, year*.55, year), "fixture epoch", "explicit synthetic unequal phases")
    rate = 1 / year
    rating = StorageRating((0., 10000.), (0., 10000 * rate), "synthetic linear Q=S/year, not a Cëaroi outlet choice")
    lake = LakeSpec("test-lake", world.world_id, world.vertical_datum, 123., 100., rating, "synthetic constant-area vertical-wall pool")
    forcing = tuple(LakePhaseInput(1000 * d/year, .2 * d/year, .1 * d/year, 5 * d/year, 3 * d/year,
                                  "synthetic interval forcing", "explicit synthetic source; not ET lake 2") for d in axis.durations_s)
    limits = LakeSolverLimits(substeps, 64, 20000, 1e-7, 1e-12, 1e-8, 1e-12)
    return world, axis, lake, forcing, limits


def decimal_linear_period(forcing, axis, area, year, substeps, initial):
    # A separate 60-digit analytic linear recurrence; no production rating/solver calls.
    with localcontext() as ctx:
        ctx.prec = 60
        d = Decimal.from_float
        storage, outputs, starts, ends = d(float(initial)), [], [], []
        for f, duration in zip(forcing, axis.durations_s):
            starts.append(storage)
            n = Decimal(substeps)
            dt = d(duration) / n
            net = d(float(f.runoff_m3)) + d(float(f.source_m3)) + d(float(area)) * (d(float(f.precipitation_m))-d(float(f.evaporation_m))) - d(float(f.seepage_m3))
            out = Decimal(0)
            for _ in range(substeps):
                storage = (storage + net/n) / (1 + dt/d(float(year)))
                out += dt * storage / d(float(year))
            outputs.append(out)
            ends.append(storage)
        return storage, tuple(outputs), tuple(starts), tuple(ends)


class LakeStorageTests(unittest.TestCase):
    def test_transient_states_and_fluxes_against_decimal_recurrence(self):
        world, axis, lake, forcing, limits = setup()
        actual = route_lake_period(lake, forcing, axis, world, initial_storage_m3=500, limits=limits)
        end, flows, starts, ends = decimal_linear_period(forcing, axis, lake.area_m2, world.planet.year_s, limits.substeps_per_phase, 500)
        self.assertLess(abs(Decimal.from_float(actual["final_storage_m3"])-end), Decimal("1e-10"))
        for row, flow, start, end in zip(actual["phases"], flows, starts, ends):
            self.assertLess(abs(Decimal.from_float(row["volumes_m3"]["outlet"])-flow), Decimal("1e-10"))
            self.assertAlmostEqual(row["elevation_end_m"], 123 + float(end)/100)
            self.assertAlmostEqual(row["volumes_m3"]["storage"], float(end-start))
            self.assertTrue(row["budget"]["passed"])
        self.assertGreater(actual["period_budget"]["volumes_m3"]["storage"], 0)
        self.assertFalse(actual["periodic_verified"])
        self.assertFalse(actual["annual_outflow_rescaled"])

    def test_periodic_two_worlds_unequal_phases_and_explicit_sources(self):
        for name in ("cearoi_v1.json", "example_world_v1.json"):
            world, axis, lake, forcing, limits = setup(name)
            r = solve_periodic_lake(lake, forcing, axis, world, storage_bracket_m3=(0., 3000.), limits=limits)
            # Constant net rate: equilibrium storage = annual net = 1000+20-10+5-3.
            self.assertAlmostEqual(r["initial_storage_m3"], 1012, places=5)
            self.assertTrue(r["periodic_verified"])
            self.assertLessEqual(abs(r["periodic_solve"]["state_residual_m3"]), r["periodic_solve"]["state_bound_m3"])
            self.assertEqual(r["period_budget"]["volumes_m3"]["source"], 5)
            self.assertAlmostEqual(r["period_budget"]["volumes_m3"]["outlet"], 1012, places=5)
            self.assertNotEqual(r["period_budget"]["volumes_m3"]["storage"], 0) # Actual finite solve residual is retained.
            self.assertFalse(r["author_accepted"])
            OBSERVATIONS.append({"case": "periodic_linear_lake", "world_profile": name,
                                 "oracle_storage_m3": 1012, "inputs": [f.__dict__ for f in forcing],
                                 "phase_edges_s": list(axis.edges_s), "rating": lake.rating.__dict__,
                                 "limits": limits.__dict__, "result": r})

    def test_seasonal_periodic_initial_state_against_closed_form(self):
        world, axis, lake, forcing, limits = setup()
        forcing = tuple(replace(f, runoff_m3=v) for f, v in zip(forcing, (1600., 20., 50.)))
        end0, _, _, _ = decimal_linear_period(forcing, axis, lake.area_m2, world.planet.year_s, 4, 0)
        end1, _, _, _ = decimal_linear_period(forcing, axis, lake.area_m2, world.planet.year_s, 4, 1)
        with localcontext() as ctx:
            ctx.prec=60
            root=end0/(1-(end1-end0))
        r=solve_periodic_lake(lake, forcing, axis, world, storage_bracket_m3=(0., 5000.), limits=limits)
        self.assertLess(abs(Decimal.from_float(r["initial_storage_m3"])-root), Decimal("2e-7"))
        end, flows, _, _ = decimal_linear_period(forcing, axis, lake.area_m2, world.planet.year_s, 4, float(root))
        for row, flow in zip(r["phases"], flows):
            self.assertLess(abs(Decimal.from_float(row["volumes_m3"]["outlet"])-flow), Decimal("1e-7"))

    def test_nonconvergence_refuses_hydrograph_without_normalization(self):
        world, axis, lake, forcing, limits = setup()
        limits = replace(limits, max_periodic_iterations=1, storage_absolute_tolerance_m3=0., storage_relative_tolerance=0.)
        with self.assertRaises(LakeSolveError) as caught:
            solve_periodic_lake(lake, forcing, axis, world, storage_bracket_m3=(0., 3000.), limits=limits)
        d=caught.exception.diagnostic
        self.assertFalse(d["passed"])
        self.assertFalse(d["converged"])
        self.assertEqual(d["iterations"],1)
        self.assertNotEqual(d["state_residual_m3"],0)
        OBSERVATIONS.append({"case":"periodic_nonconvergence_refusal", "diagnostic":d})

    def test_unbracketed_growing_terminal_pool_refused(self):
        world, axis, lake, forcing, limits = setup()
        lake = replace(lake, rating=StorageRating((0.,10000.),(0.,0.), "explicit no outlet"))
        with self.assertRaises(LakeSolveError) as caught:
            solve_periodic_lake(lake,forcing,axis,world,storage_bracket_m3=(0.,3000.),limits=limits)
        self.assertIn("not bracketed",str(caught.exception))
        r=route_lake_period(lake,forcing,axis,world,initial_storage_m3=0,limits=limits)
        self.assertAlmostEqual(r["period_budget"]["volumes_m3"]["storage"],1012)
        self.assertEqual(r["period_budget"]["volumes_m3"]["outlet"],0)

    def test_actual_loss_deficit_refused_numeric_source_changes_equation(self):
        world, axis, lake, forcing, limits=setup()
        forcing=tuple(replace(f,runoff_m3=0,precipitation_m=0,evaporation_m=.1,source_m3=0,seepage_m3=0) for f in forcing)
        with self.assertRaises(ContractError):
            route_lake_period(lake,forcing,axis,world,initial_storage_m3=0,limits=limits)
        supplied=tuple(replace(f,source_m3=10,source_provenance="specified spring volume") for f in forcing)
        r=route_lake_period(lake,supplied,axis,world,initial_storage_m3=0,limits=limits)
        self.assertEqual(r["period_budget"]["volumes_m3"]["source"],30)
        self.assertEqual(r["final_storage_m3"],0)
        self.assertEqual(r["period_budget"]["volumes_m3"]["evaporation"],30)

    def test_storage_depletion_and_dry_zero_state(self):
        world,axis,lake,forcing,limits=setup()
        r=route_lake_period(lake,forcing,axis,world,initial_storage_m3=3000,limits=limits)
        self.assertLess(r["period_budget"]["volumes_m3"]["storage"],0)
        zero=tuple(replace(f,runoff_m3=0,precipitation_m=0,evaporation_m=0,source_m3=0,seepage_m3=0) for f in forcing)
        r=route_lake_period(lake,zero,axis,world,initial_storage_m3=0,limits=limits)
        self.assertEqual(r["final_storage_m3"],0)
        self.assertTrue(r["passed"])

    def test_piecewise_rating_and_dead_pool(self):
        rating=StorageRating((0.,100.,200.,300.),(0.,0.,10.,30.),"synthetic dead pool and two outlet segments")
        self.assertEqual(rating.discharge(50),0)
        self.assertEqual(rating.discharge(150),5)
        self.assertAlmostEqual(rating.implicit_storage(180,2), (180+20)/1.2)
        self.assertAlmostEqual(rating.implicit_storage(280,2),(280+60)/1.4)
        self.assertEqual(rating.implicit_storage(50,2),50)

    def test_random_piecewise_inverse_against_independent_bisection(self):
        rng=random.Random(6010)
        for _ in range(40):
            values=sorted(rng.sample(range(1,1000),6))
            rates=sorted(rng.sample(range(1,100),6))
            rating=StorageRating((0.,*map(float,values)),(0.,*map(float,rates)),"seeded synthetic monotone table")
            dt=.1+rng.random()*30
            available=rng.random()*(values[-1]+dt*rates[-1])
            lo,hi=0.,float(values[-1])
            # Independent direct interpolation by scanning every segment, and bisection.
            for _ in range(80):
                mid=(lo+hi)/2
                xs,ys=rating.storage_m3,rating.discharge_m3_s
                i=next(i for i in range(len(xs)-1) if xs[i]<=mid<=xs[i+1])
                q=ys[i]+(mid-xs[i])*(ys[i+1]-ys[i])/(xs[i+1]-xs[i])
                if mid+dt*q<available: lo=mid
                else: hi=mid
            self.assertAlmostEqual(rating.implicit_storage(available,dt),(lo+hi)/2,places=10)

    def test_table_overflow_and_numeric_overflow_refused(self):
        world,axis,lake,forcing,limits=setup()
        with self.assertRaises(ContractError):
            route_lake_period(lake,tuple(replace(f,runoff_m3=1e8) for f in forcing),axis,world,initial_storage_m3=0,limits=limits)
        with self.assertRaises(ContractError):
            route_lake_period(lake,tuple(replace(f,precipitation_m=1e308) for f in forcing),axis,world,initial_storage_m3=0,limits=limits)

    def test_timestep_refinement_against_continuous_linear_solution(self):
        import math
        errors=[]
        for n in (1,4,16,64):
            world,axis,lake,forcing,limits=setup(substeps=n)
            r=route_lake_period(lake,forcing,axis,world,initial_storage_m3=500,limits=limits)
            exact=1012+(500-1012)*math.exp(-1)
            errors.append(abs(r["final_storage_m3"]-exact))
        self.assertTrue(all(a>b for a,b in zip(errors,errors[1:])))
        self.assertLess(errors[-1],1.)
        OBSERVATIONS.append({"case":"linear_timestep_refinement", "substeps_per_phase":[1,4,16,64],
                             "final_storage_errors_m3":errors, "oracle":"continuous S=1012+(500-1012)*exp(-t/year)"})

    def test_direct_step_rejects_invalid_time_and_volume(self):
        rating=StorageRating((0.,100.),(0.,10.),"fixture")
        for available,dt in ((True,1),(1,False),(1,-1),(1,float("inf")),(-1,1)):
            with self.assertRaises(ContractError):
                rating.implicit_storage(available,dt)

    def test_world_datum_calendar_and_work_budget_refusals(self):
        world,axis,lake,forcing,limits=setup()
        for wrong_lake,wrong_axis,wrong_limits in (
            (replace(lake,world_id="other"),axis,limits), (replace(lake,datum_id="other"),axis,limits),
            (lake,replace(axis,world_id="other"),limits), (lake,axis,replace(limits,max_total_steps=1))):
            with self.assertRaises(ContractError):
                solve_periodic_lake(wrong_lake,forcing,wrong_axis,world,storage_bracket_m3=(0.,3000.),limits=wrong_limits)
        with self.assertRaises(ContractError):
            solve_periodic_lake(lake,forcing,axis,world,storage_bracket_m3=[0.,3000.],limits=limits)
        with self.assertRaises(ContractError):
            route_lake_period(lake,list(forcing),axis,world,initial_storage_m3=0,limits=limits)

    def test_invalid_parameters_and_ratings_refused(self):
        for x,y in (((0.,1.),(1.,2.)), ((0.,0.),(0.,1.)), ((0.,1.,2.),(0.,2.,1.)), ((0.,float("nan")),(0.,1.)), ([0.,1.],(0.,1.))):
            with self.assertRaises(ContractError): StorageRating(x,y,"fixture")
        world,axis,lake,forcing,limits=setup()
        for changes in ({"substeps_per_phase":True},{"substeps_per_phase":4097},{"max_periodic_iterations":257},
                        {"max_total_steps":1000001},{"budget_relative_tolerance":1},{"storage_absolute_tolerance_m3":-1}):
            with self.assertRaises(ContractError): replace(limits,**changes)
        with self.assertRaises(ContractError): replace(forcing[0],source_m3=-1)
        with self.assertRaises(ContractError): replace(lake,area_m2=0)
