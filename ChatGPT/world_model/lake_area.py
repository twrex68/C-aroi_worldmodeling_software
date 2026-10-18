"""Bounded steady terminal wet-area diagnostic; never writes a terrain mask.

All depths are metres over the caller's explicit period. Dry-floor runoff is
replaced, not retained, on inundated area. This restricted operator assumes
all remaining floor runoff reaches the lake and net wet-area demand is
nonnegative. A physical bed/stage/storage curve is a separate requirement.
"""
from dataclasses import dataclass
import math

from .contracts import ContractError, identifier, nonempty, number, positive_int
from .water_budget import WaterTerm, assess_budget


def finite_sum(values):
    try:
        value = math.fsum(values)
    except OverflowError as exc:
        raise ContractError("lake: unrepresentable sum") from exc
    return number(value, "lake sum")


def nonnegative(value, where):
    value = number(value, where)
    if value < 0:
        raise ContractError(f"{where}: nonnegative value required")
    return value


@dataclass(frozen=True)
class TerminalBand:
    band_id: str
    floor_elevation_m: float
    area_m2: float
    precipitation_m: float
    evaporation_m: float
    seepage_m: float
    dry_runoff_m: float

    def __post_init__(self):
        identifier(self.band_id, "band_id")
        number(self.floor_elevation_m, "floor_elevation_m")
        number(self.area_m2, "area_m2", positive=True)
        for key in ("precipitation_m", "evaporation_m", "seepage_m", "dry_runoff_m"):
            nonnegative(getattr(self, key), key)
        demand = finite_sum((self.evaporation_m, self.seepage_m,
                             -self.precipitation_m, self.dry_runoff_m))
        if demand < 0:
            raise ContractError("terminal area: negative wet-area demand needs a nonmonotone solver")


def terminal_wet_area(bands, *, world_id, lake_id, period_id, period_s,
                      upstream_m3, source_m3, forcing_provenance, source_provenance,
                      max_bands, absolute_tolerance_m3, relative_tolerance):
    """Solve U + source + q*D = integral_W(E + seepage - P + q).

Equal-elevation bands receive equal fractional coverage, avoiding an arbitrary
array-order preference. Fractions describe an area budget, not a raster lake
shoreline. Overflow demand at a full floor is a diagnostic, not measured flow.
"""
    for key, value in (("world_id", world_id), ("lake_id", lake_id), ("period_id", period_id)):
        identifier(value, key)
    number(period_s, "period_s", positive=True)
    upstream = nonnegative(upstream_m3, "upstream_m3")
    source = nonnegative(source_m3, "source_m3")
    nonempty(forcing_provenance, "forcing_provenance")
    nonempty(source_provenance, "source_provenance")
    positive_int(max_bands, "max_bands")
    if max_bands > 4096 or not isinstance(bands, tuple) or not 1 <= len(bands) <= max_bands:
        raise ContractError("terminal area: immutable 1..4096 bands within explicit cap required")
    if any(not isinstance(b, TerminalBand) for b in bands) or len({b.band_id for b in bands}) != len(bands):
        raise ContractError("terminal area: typed bands with unique IDs required")
    if any(a.floor_elevation_m > b.floor_elevation_m for a, b in zip(bands, bands[1:])):
        raise ContractError("terminal area: bands must be ordered from lowest floor upwards")
    absolute = nonnegative(absolute_tolerance_m3, "absolute_tolerance_m3")
    relative = nonnegative(relative_tolerance, "relative_tolerance")
    if relative >= 1:
        raise ContractError("terminal area: relative tolerance must be less than one")
    demand = tuple(finite_sum((b.evaporation_m, b.seepage_m, -b.precipitation_m, b.dry_runoff_m))
                   * b.area_m2 for b in bands)
    capacity = finite_sum(demand)
    target = finite_sum((upstream, source, *(b.dry_runoff_m * b.area_m2 for b in bands)))
    wet = [0.0] * len(bands)
    remaining = target
    start = 0
    while start < len(bands) and remaining > 0:
        stop = start + 1
        while stop < len(bands) and bands[stop].floor_elevation_m == bands[start].floor_elevation_m:
            stop += 1
        group = finite_sum(demand[start:stop])
        fraction = min(1.0, remaining / group) if group > 0 else 1.0
        wet[start:stop] = [fraction] * (stop - start)
        remaining = finite_sum((remaining, -group * fraction))
        start = stop
    # Each flux is evaluated from its own forcing and the selected wet fraction.
    volumes = {
        "upstream": upstream, "source": source,
        "dry-runoff": finite_sum(b.dry_runoff_m * b.area_m2 * (1 - f) for b, f in zip(bands, wet)),
        "precipitation": finite_sum(b.precipitation_m * b.area_m2 * f for b, f in zip(bands, wet)),
        "evaporation": finite_sum(b.evaporation_m * b.area_m2 * f for b, f in zip(bands, wet)),
        "seepage": finite_sum(b.seepage_m * b.area_m2 * f for b, f in zip(bands, wet)),
        "outlet": 0.0, "storage": 0.0,
    }
    roles = {k: "inflow" for k in ("upstream", "source", "dry-runoff", "precipitation")}
    roles.update({k: "outflow" for k in ("evaporation", "seepage", "outlet")})
    roles["storage"] = "storage_change"
    terms = tuple(WaterTerm(k, lake_id, period_id, roles[k], v,
        source_provenance if k == "source" else
        "explicit steady terminal boundary: zero outlet and zero storage change" if k in {"outlet", "storage"}
        else forcing_provenance + "; separate wet/dry area integral", "independent") for k, v in volumes.items())
    budget = assess_budget(terms, scope_id=lake_id, period_id=period_id, required_terms=roles,
                           absolute_tolerance_m3=absolute, relative_tolerance=relative)
    area = finite_sum(b.area_m2 * f for b, f in zip(bands, wet))
    full = all(f == 1 for f in wet)
    status = "SPILL_REQUIRED" if target > capacity else "FULL_AT_BALANCE" if full else "DRY_TERMINAL" if area == 0 else "PARTIAL_TERMINAL"
    return {"schema": "terminal-wet-area-v1", "world_id": world_id, "lake_id": lake_id,
            "period_id": period_id, "period_s": period_s, "status": status,
            "wet_area_m2": area, "floor_area_m2": finite_sum(b.area_m2 for b in bands),
            "bands": [b.__dict__ | {"wet_fraction": f} for b, f in zip(bands, wet)],
            "volumes_m3": volumes, "terms": [t.__dict__ for t in terms], "budget": budget,
            "required_spill_m3": max(0.0, finite_sum((target, -capacity))),
            "passed": status != "SPILL_REQUIRED" and budget["passed"],
            "geometry_meaning": "steady wet-area diagnostic; fractional bands are not a physical lake mask",
            "selection_rule": "lowest floors first; equal-height bands share one fraction; zero-target solution uses zero wet area",
            "tolerances": {"absolute_m3": absolute, "relative": relative},
            "forcing_provenance": forcing_provenance, "source_provenance": source_provenance,
            "storage_assumption": "explicit zero change for this steady diagnostic; no storage history inferred",
            "author_accepted": False}
