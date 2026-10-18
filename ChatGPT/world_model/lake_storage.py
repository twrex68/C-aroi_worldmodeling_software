"""Bounded constant-area level-pool routing with explicit flux/state accounting.

Backward Euler uses an explicit monotone storage-discharge table. Periodicity
is a bracketed initial-state solve, never annual outflow normalization. Actual
specified losses exceeding available water, table overflow and nonconvergence
are refusals. This is not HEC-HMS's Modified Puls implementation.
"""
from dataclasses import dataclass
import math

from .contracts import ContractError, WorldSpec, identifier, nonempty, number, positive_int
from .fields import PhaseAxis
from .lake_area import finite_sum, nonnegative
from .water_budget import WaterTerm, assess_budget


@dataclass(frozen=True)
class StorageRating:
    storage_m3: tuple[float, ...]
    discharge_m3_s: tuple[float, ...]
    provenance: str

    def __post_init__(self):
        nonempty(self.provenance, "rating provenance")
        if not isinstance(self.storage_m3, tuple) or not isinstance(self.discharge_m3_s, tuple):
            raise ContractError("rating: immutable tuples required")
        if not 2 <= len(self.storage_m3) <= 4096 or len(self.storage_m3) != len(self.discharge_m3_s):
            raise ContractError("rating: matching 2..4096 point tables required")
        for key, values in (("storage_m3", self.storage_m3), ("discharge_m3_s", self.discharge_m3_s)):
            for value in values:
                nonnegative(value, key)
        if self.storage_m3[0] != 0 or self.discharge_m3_s[0] != 0:
            raise ContractError("rating: zero storage must have zero discharge")
        if any(a >= b for a, b in zip(self.storage_m3, self.storage_m3[1:])) or any(a > b for a, b in zip(self.discharge_m3_s, self.discharge_m3_s[1:])):
            raise ContractError("rating: increasing storage and nondecreasing discharge required")

    def discharge(self, storage):
        storage = nonnegative(storage, "storage")
        if storage > self.storage_m3[-1]:
            raise ContractError("rating: storage beyond table; extrapolation refused")
        lo, hi = 0, len(self.storage_m3) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.storage_m3[mid] <= storage:
                lo = mid
            else:
                hi = mid
        fraction = (storage - self.storage_m3[lo]) / (self.storage_m3[hi] - self.storage_m3[lo])
        return number(self.discharge_m3_s[lo] + fraction * (self.discharge_m3_s[hi] - self.discharge_m3_s[lo]), "rated discharge")

    def implicit_storage(self, available, dt):
        # Invert the strictly increasing table S + dt*Q(S), without Newton guesses.
        available = number(available, "available volume")
        dt = number(dt, "dt", positive=True)
        if available < 0:
            raise ContractError("lake: specified actual losses exceed available water; source or loss model required")
        def indication(i):
            return finite_sum((self.storage_m3[i], dt * self.discharge_m3_s[i]))
        if available > indication(len(self.storage_m3) - 1):
            raise ContractError("lake: next storage beyond rating table; extrapolation refused")
        lo, hi = 0, len(self.storage_m3) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if indication(mid) <= available:
                lo = mid
            else:
                hi = mid
        left, right = indication(lo), indication(hi)
        if right <= left:
            raise ContractError("lake: storage indication interval lost to floating precision")
        fraction = (available - left) / (right - left)
        storage = self.storage_m3[lo] + fraction * (self.storage_m3[hi] - self.storage_m3[lo])
        storage = nonnegative(storage, "implicit storage")
        if storage > self.storage_m3[-1]:
            raise ContractError("lake: numerical storage outside table")
        return storage


@dataclass(frozen=True)
class LakeSpec:
    lake_id: str
    world_id: str
    datum_id: str
    bed_elevation_m: float
    area_m2: float
    rating: StorageRating
    geometry_provenance: str

    def __post_init__(self):
        for key in ("lake_id", "world_id", "datum_id"):
            identifier(getattr(self, key), key)
        number(self.bed_elevation_m, "bed_elevation_m")
        number(self.area_m2, "area_m2", positive=True)
        if not isinstance(self.rating, StorageRating):
            raise ContractError("lake: typed storage-discharge rating required")
        nonempty(self.geometry_provenance, "geometry_provenance")


@dataclass(frozen=True)
class LakePhaseInput:
    runoff_m3: float
    precipitation_m: float
    evaporation_m: float
    source_m3: float
    seepage_m3: float
    forcing_provenance: str
    source_provenance: str

    def __post_init__(self):
        for key in ("runoff_m3", "precipitation_m", "evaporation_m", "source_m3", "seepage_m3"):
            nonnegative(getattr(self, key), key)
        nonempty(self.forcing_provenance, "forcing_provenance")
        nonempty(self.source_provenance, "source_provenance")


@dataclass(frozen=True)
class LakeSolverLimits:
    substeps_per_phase: int
    max_periodic_iterations: int
    max_total_steps: int
    storage_absolute_tolerance_m3: float
    storage_relative_tolerance: float
    budget_absolute_tolerance_m3: float
    budget_relative_tolerance: float

    def __post_init__(self):
        for key in ("substeps_per_phase", "max_periodic_iterations", "max_total_steps"):
            positive_int(getattr(self, key), key)
        if self.substeps_per_phase > 4096 or self.max_periodic_iterations > 256 or self.max_total_steps > 1000000:
            raise ContractError("lake limits: hard step/iteration ceilings exceeded")
        for key in ("storage_absolute_tolerance_m3", "budget_absolute_tolerance_m3"):
            nonnegative(getattr(self, key), key)
        for key in ("storage_relative_tolerance", "budget_relative_tolerance"):
            if not 0 <= number(getattr(self, key), key) < 1:
                raise ContractError("lake limits: relative tolerance must be in [0,1)")


class LakeSolveError(ContractError):
    """Bounded diagnostic carried with refusal; no usable seasonal product."""
    def __init__(self, message, diagnostic):
        super().__init__(message)
        self.diagnostic = diagnostic | {"passed": False, "converged": False}


ROLES = {"runoff": "inflow", "precipitation": "inflow", "source": "inflow",
         "evaporation": "outflow", "seepage": "outflow", "outlet": "outflow", "storage": "storage_change"}


def _budget(lake, period_id, volumes, limits, provenance):
    terms = tuple(WaterTerm(k, lake.lake_id, period_id, ROLES[k], v, provenance[k], "independent")
                  for k, v in volumes.items())
    qa = assess_budget(terms, scope_id=lake.lake_id, period_id=period_id, required_terms=ROLES,
                       absolute_tolerance_m3=limits.budget_absolute_tolerance_m3,
                       relative_tolerance=limits.budget_relative_tolerance)
    return {"volumes_m3": volumes, "terms": [t.__dict__ for t in terms], "budget": qa}


def _validate(lake, forcing, axis, world, limits, periodic):
    if not isinstance(lake, LakeSpec) or not isinstance(world, WorldSpec) or not isinstance(axis, PhaseAxis) or not isinstance(limits, LakeSolverLimits):
        raise ContractError("lake: typed lake/world/phase/limits required")
    axis.validate_world(world)
    if lake.world_id != world.world_id or lake.datum_id != world.vertical_datum:
        raise ContractError("lake: world or elevation datum mismatch")
    if not isinstance(forcing, tuple) or len(forcing) != axis.count or any(not isinstance(f, LakePhaseInput) for f in forcing):
        raise ContractError("lake: one typed input per phase required")
    worst = axis.count * limits.substeps_per_phase * (limits.max_periodic_iterations + 2 if periodic else 1)
    if worst > limits.max_total_steps:
        raise ContractError("lake: declared work budget cannot cover worst-case solve")


def _period(lake, forcing, axis, initial, limits):
    initial = nonnegative(initial, "initial_storage_m3")
    lake.rating.discharge(initial)  # Validate even before the first step.
    storage = initial
    rows = []
    max_step_error = 0.0
    for index, (f, duration) in enumerate(zip(forcing, axis.durations_s)):
        start = storage
        volumes = {"runoff": f.runoff_m3, "precipitation": number(f.precipitation_m * lake.area_m2, "rain volume"),
                   "source": f.source_m3, "evaporation": number(f.evaporation_m * lake.area_m2, "evaporation volume"),
                   "seepage": f.seepage_m3}
        provenance = {k: f.forcing_provenance + "; independent supplied flux" for k in volumes}
        provenance["source"] = f.source_provenance + "; explicitly added to available water"
        provenance["outlet"] = lake.rating.provenance + "; sum of dt*Q(S_end) per substep"
        provenance["storage"] = lake.geometry_provenance + "; saved end minus saved start"
        net = finite_sum(volumes[k] * (1 if ROLES[k] == "inflow" else -1) for k in volumes)
        dt = number(duration / limits.substeps_per_phase, "substep seconds", positive=True)
        flows = []
        minimum = maximum = storage
        for _ in range(limits.substeps_per_phase):
            before = storage
            available = finite_sum((storage, net / limits.substeps_per_phase))
            storage = lake.rating.implicit_storage(available, dt)
            out = number(dt * lake.rating.discharge(storage), "outlet volume")
            error = finite_sum((net / limits.substeps_per_phase, -out, -(storage - before)))
            bound = max(limits.budget_absolute_tolerance_m3, limits.budget_relative_tolerance * max(abs(net / limits.substeps_per_phase), out, abs(storage - before)))
            if abs(error) > bound:
                raise LakeSolveError("lake: substep budget failed", {"phase": index, "residual_m3": error, "bound_m3": bound})
            max_step_error = max(max_step_error, abs(error))
            flows.append(out)
            minimum, maximum = min(minimum, storage), max(maximum, storage)
        volumes["outlet"] = finite_sum(flows)
        volumes["storage"] = storage - start
        qa = _budget(lake, f"{axis.axis_id}.{index}", volumes, limits, provenance)
        if not qa["budget"]["passed"]:
            raise LakeSolveError("lake: phase budget failed", qa["budget"])
        rows.append({"phase": index, "duration_s": duration, "storage_start_m3": start, "storage_end_m3": storage,
                     "elevation_start_m": number(lake.bed_elevation_m + start / lake.area_m2, "start elevation"),
                     "elevation_end_m": number(lake.bed_elevation_m + storage / lake.area_m2, "end elevation"),
                     "storage_min_m3": minimum, "storage_max_m3": maximum,
                     "discharge_mean_m3_s": number(volumes["outlet"] / duration, "mean discharge"), **qa})
    annual_volumes = {k: finite_sum(row["volumes_m3"][k] for row in rows) for k in ROLES if k != "storage"}
    annual_volumes["storage"] = storage - initial
    annual = _budget(lake, axis.axis_id, annual_volumes, limits,
                     {k: "separately summed phase counter; see per-phase source/forcing/rating provenance" if k != "storage"
                      else "saved final minus saved initial storage" for k in ROLES})
    if not annual["budget"]["passed"]:
        raise LakeSolveError("lake: period budget failed", annual["budget"])
    return {"schema": "lake-level-pool-v1", "lake_id": lake.lake_id, "world_id": lake.world_id,
            "datum_id": lake.datum_id, "phase_axis_id": axis.axis_id, "period_s": axis.period_s,
            "area_m2": lake.area_m2, "bed_elevation_m": lake.bed_elevation_m,
            "initial_storage_m3": initial, "final_storage_m3": storage,
            "phases": rows, "period_budget": annual, "max_substep_residual_m3": max_step_error,
            "substeps_per_phase": limits.substeps_per_phase, "annual_outflow_rescaled": False,
            "rating": lake.rating.__dict__, "geometry_provenance": lake.geometry_provenance,
            "forcing_inputs": [f.__dict__ for f in forcing], "phase_axis": axis.__dict__, "limits": limits.__dict__,
            "geometry_model": "explicit constant area; elevation = bed + storage/area",
            "forcing_meaning": "interval totals, uniform within each phase; no event-weather inference",
            "author_accepted": False, "passed": True}


def route_lake_period(lake, forcing, axis, world, *, initial_storage_m3, limits):
    """Transient routing exports real storage change; it does not imply periodicity."""
    _validate(lake, forcing, axis, world, limits, False)
    return _period(lake, forcing, axis, initial_storage_m3, limits) | {"periodic_verified": False}


def solve_periodic_lake(lake, forcing, axis, world, *, storage_bracket_m3, limits):
    """Require opposite signs for T(S)-S on an explicitly valid storage bracket."""
    _validate(lake, forcing, axis, world, limits, True)
    if not isinstance(storage_bracket_m3, tuple) or len(storage_bracket_m3) != 2:
        raise ContractError("lake: explicit immutable two-state bracket required")
    lo, hi = (nonnegative(s, "storage bracket") for s in storage_bracket_m3)
    if lo >= hi:
        raise ContractError("lake: increasing storage bracket required")
    lower, upper = _period(lake, forcing, axis, lo, limits), _period(lake, forcing, axis, hi, limits)
    def residual(row):
        return row["final_storage_m3"] - row["initial_storage_m3"]
    def bound(row):
        return max(limits.storage_absolute_tolerance_m3,
                   limits.storage_relative_tolerance * max(row["initial_storage_m3"], row["final_storage_m3"]))
    candidates = [lower, upper]
    iterations = 0
    if residual(lower) < -bound(lower) or residual(upper) > bound(upper):
        raise LakeSolveError("lake: periodic root is not bracketed", {"lower_state_residual_m3": residual(lower), "upper_state_residual_m3": residual(upper), "iterations": 0})
    best = min(candidates, key=lambda r: abs(residual(r)))
    while abs(residual(best)) > bound(best) and iterations < limits.max_periodic_iterations:
        mid = lo + (hi - lo) / 2
        if mid == lo or mid == hi:
            break
        trial = _period(lake, forcing, axis, mid, limits)
        iterations += 1
        if abs(residual(trial)) < abs(residual(best)):
            best = trial
        if residual(trial) > 0:
            lo = mid
        else:
            hi = mid
    diagnostic = {"state_residual_m3": residual(best), "state_bound_m3": bound(best), "iterations": iterations,
                  "period_evaluations": iterations + 2, "initial_bracket_m3": list(storage_bracket_m3),
                  "steps_evaluated": (iterations + 2) * axis.count * limits.substeps_per_phase}
    if abs(residual(best)) > bound(best):
        raise LakeSolveError("lake: periodic state did not converge; hydrograph refused", diagnostic)
    annual = best["period_budget"]["budget"]
    water_residual = finite_sum((annual["inflow_m3"], -annual["outflow_m3"]))
    water_bound = finite_sum((bound(best), annual["bound_m3"]))
    diagnostic.update(periodic_water_residual_m3=water_residual, periodic_water_bound_m3=water_bound, converged=True)
    if abs(water_residual) > water_bound:
        raise LakeSolveError("lake: periodic water budget failed; hydrograph refused", diagnostic)
    return best | {"periodic_verified": True, "periodic_solve": diagnostic,
                   "periodic_uniqueness_verified": False}
