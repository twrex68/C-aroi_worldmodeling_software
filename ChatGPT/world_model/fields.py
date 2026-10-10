"""Explicit seasonal and indexed field contracts; no arrays are loaded here.

Axis order, temporal meaning and validity are separate from units. These types
extend, rather than reinterpret, the original scalar FieldSpec contract.
"""
from dataclasses import dataclass
import math
import re

from .contracts import (ArrayHeader, ContractError, GridSpec, NUMERIC_DTYPE_PATTERN,
                        WorldSpec, exact_keys, identifier, nonempty, number)


def _count(value, where, *, empty=False):
    if type(value) is not int or value < (0 if empty else 1):
        raise ContractError(f"{where}: {'nonnegative' if empty else 'positive'} integer required")
    return value


@dataclass(frozen=True)
class PhaseAxis:
    axis_id: str
    world_id: str
    period_s: float
    edges_s: tuple[float, ...]
    origin: str
    authority: str

    def __post_init__(self):
        identifier(self.axis_id, "phase.axis_id")
        identifier(self.world_id, "phase.world_id")
        period = number(self.period_s, "phase.period_s", positive=True)
        nonempty(self.origin, "phase.origin")
        nonempty(self.authority, "phase.authority")
        if not isinstance(self.edges_s, tuple) or not 2 <= len(self.edges_s) <= 4097:
            raise ContractError("phase.edges_s: immutable edges for 1..4096 intervals required")
        edges = tuple(number(v, "phase.edge") for v in self.edges_s)
        if edges[0] != 0 or edges[-1] != period or any(a >= b for a, b in zip(edges, edges[1:])):
            raise ContractError("phase.edges_s: strictly increasing from zero to period, without rescaling")

    @property
    def count(self):
        return len(self.edges_s) - 1

    @property
    def durations_s(self):
        return tuple(b - a for a, b in zip(self.edges_s, self.edges_s[1:]))

    def validate_world(self, world: WorldSpec):
        if not isinstance(world, WorldSpec) or self.world_id != world.world_id:
            raise ContractError("phase: world identity mismatch")
        if self.period_s != world.planet.year_s:
            raise ContractError("phase: seasonal period must equal the explicit world year in seconds")

    def aggregate(self, values, *, meaning: str):
        """One finite scalar per interval; no unweighted mean or state-to-flux conversion."""
        if not isinstance(values, (list, tuple)) or len(values) != self.count:
            raise ContractError("phase.aggregate: exactly one scalar per interval required")
        vals = tuple(number(v, "phase.value") for v in values)
        if meaning == "interval_total":
            terms = vals
        elif meaning == "interval_mean":
            # Weight before summing to avoid overflowing a representable average.
            terms = tuple(v * (dt / self.period_s) for v, dt in zip(vals, self.durations_s))
        else:
            raise ContractError("phase.aggregate: only interval_total or interval_mean is supported")
        try:
            return number(math.fsum(terms), "phase.aggregate.result")
        except OverflowError as exc:
            raise ContractError("phase.aggregate: unrepresentable result") from exc

    @classmethod
    def from_dict(cls, doc):
        exact_keys(doc, {"schema", "_meta"} | set(cls.__dataclass_fields__), "phase")
        if doc["schema"] != "seasonal-axis-v1":
            raise ContractError("phase.schema: unsupported schema")
        nonempty(doc["_meta"], "phase._meta")
        if not isinstance(doc["edges_s"], list):
            raise ContractError("phase.edges_s: JSON array required")
        return cls(**{k: tuple(v) if k == "edges_s" else v for k, v in doc.items()
                      if k not in {"schema", "_meta"}})


@dataclass(frozen=True)
class AxisSpec:
    name: str
    role: str
    size: int

    def __post_init__(self):
        identifier(self.name, "axis.name")
        if not isinstance(self.role, str) or self.role not in {"row", "column", "phase", "entity"}:
            raise ContractError("axis.role: unsupported axis role")
        _count(self.size, "axis.size", empty=self.role == "entity")

    @classmethod
    def from_dict(cls, doc):
        return cls(**exact_keys(doc, set(cls.__dataclass_fields__), "axis"))


@dataclass(frozen=True)
class TemporalSpec:
    meaning: str
    axis_id: str | None

    def __post_init__(self):
        meanings = {"static", "interval_total", "interval_mean", "interval_end",
                    "cycle_total", "cycle_mean", "cycle_maximum"}
        if not isinstance(self.meaning, str) or self.meaning not in meanings:
            raise ContractError("temporal.meaning: unsupported meaning")
        if self.meaning == "static":
            if self.axis_id is not None:
                raise ContractError("temporal: static field cannot imply a seasonal axis")
        else:
            identifier(self.axis_id, "temporal.axis_id")

    @classmethod
    def from_dict(cls, doc):
        return cls(**exact_keys(doc, set(cls.__dataclass_fields__), "temporal"))


@dataclass(frozen=True)
class CellIndexSpec:
    index_asset_id: str
    grid_id: str
    count: int
    dtype: str
    flattening: str

    def __post_init__(self):
        identifier(self.index_asset_id, "index.asset_id")
        identifier(self.grid_id, "index.grid_id")
        _count(self.count, "index.count", empty=True)
        if not isinstance(self.dtype, str) or self.dtype not in {"<i4", ">i4", "=i4", "<i8", ">i8", "=i8"}:
            raise ContractError("index.dtype: explicit signed 32/64-bit integer required")
        if self.flattening != "C":
            raise ContractError("index.flattening: only row-major C indexing is implemented")

    def validate_header(self, header: ArrayHeader):
        if not isinstance(header, ArrayHeader) or header.shape != (self.count,) or header.dtype != self.dtype:
            raise ContractError("index: header shape/dtype mismatch")
        if header.fortran_order:
            raise ContractError("index: C storage required")

    def validate_values(self, values, grid: GridSpec, *, max_values: int):
        """Bounded small-payload validation; large index streaming is a future adapter."""
        _count(max_values, "index.max_values")
        if not isinstance(grid, GridSpec) or grid.grid_id != self.grid_id:
            raise ContractError("index: grid identity mismatch")
        if self.count > max_values or not isinstance(values, (list, tuple)) or len(values) != self.count:
            raise ContractError("index: values exceed budget or disagree with count")
        extent = math.prod(grid.shape)
        dtype_limit = 2 ** (8 * int(self.dtype[2:]) - 1)
        if self.count > extent or any(type(v) is not int or not 0 <= v < min(extent, dtype_limit) for v in values):
            raise ContractError("index: invalid flat cell index")
        if len(set(values)) != self.count:
            raise ContractError("index: duplicate cells")

    @classmethod
    def from_dict(cls, doc):
        return cls(**exact_keys(doc, set(cls.__dataclass_fields__), "index"))


@dataclass(frozen=True)
class TensorFieldSpec:
    field_id: str
    world_id: str
    grid_id: str
    quantity: str
    units: str
    vertical_datum: str | None
    validity_asset_id: str | None
    dtype: str
    fortran_order: bool
    layout: str
    axes: tuple[AxisSpec, ...]
    temporal: TemporalSpec
    index_asset_id: str | None

    def __post_init__(self):
        for k in ("field_id", "world_id", "grid_id", "quantity"):
            identifier(getattr(self, k), f"tensor.{k}")
        nonempty(self.units, "tensor.units")
        if self.vertical_datum is not None:
            nonempty(self.vertical_datum, "tensor.vertical_datum")
        for k in ("validity_asset_id", "index_asset_id"):
            if getattr(self, k) is not None:
                identifier(getattr(self, k), f"tensor.{k}")
        if not isinstance(self.dtype, str) or not re.fullmatch(NUMERIC_DTYPE_PATTERN, self.dtype):
            raise ContractError("tensor.dtype: supported primitive numeric dtype required")
        if type(self.fortran_order) is not bool:
            raise ContractError("tensor.fortran_order: boolean required")
        if not isinstance(self.axes, tuple) or not 1 <= len(self.axes) <= 4 or any(
                not isinstance(a, AxisSpec) for a in self.axes):
            raise ContractError("tensor.axes: immutable typed axes required")
        roles = {a.role for a in self.axes}
        if len(roles) != len(self.axes) or len({a.name for a in self.axes}) != len(self.axes):
            raise ContractError("tensor.axes: repeated name or role")
        if not isinstance(self.temporal, TemporalSpec):
            raise ContractError("tensor.temporal: TemporalSpec required")
        if ("phase" in roles) != self.temporal.meaning.startswith("interval_"):
            raise ContractError("tensor: phase axis and interval temporal meaning must agree")
        if self.layout == "grid":
            if not {"row", "column"} <= roles or "entity" in roles or self.index_asset_id is not None:
                raise ContractError("tensor.grid: row/column axes required without entity/index binding")
        elif self.layout == "indexed_grid":
            if "entity" not in roles or {"row", "column"} & roles or self.index_asset_id is None:
                raise ContractError("tensor.indexed_grid: entity/index binding required without row/column axes")
        elif self.layout == "axis_only":
            if "entity" in roles or self.index_asset_id is not None:
                raise ContractError("tensor.axis_only: entity/index binding is not supported")
        else:
            raise ContractError("tensor.layout: unsupported layout")

    def validate_bindings(self, grid: GridSpec, *, phase: PhaseAxis | None = None,
                          index: CellIndexSpec | None = None):
        if not isinstance(grid, GridSpec) or (self.grid_id, self.world_id) != (grid.grid_id, grid.world_id):
            raise ContractError("tensor: grid/world identity mismatch")
        roles = {a.role: a.size for a in self.axes}
        for role, size in zip(("row", "column"), grid.shape):
            if role in roles and roles[role] != size:
                raise ContractError(f"tensor.{role}: grid dimension mismatch")
        if self.temporal.axis_id is not None:
            if not isinstance(phase, PhaseAxis) or (phase.axis_id, phase.world_id) != (
                    self.temporal.axis_id, self.world_id):
                raise ContractError("tensor: seasonal axis/world binding mismatch")
            if "phase" in roles and roles["phase"] != phase.count:
                raise ContractError("tensor: seasonal dimension mismatch")
        elif phase is not None:
            raise ContractError("tensor: unexpected seasonal binding")
        if self.layout == "indexed_grid":
            if not isinstance(index, CellIndexSpec) or (index.index_asset_id, index.grid_id, index.count) != (
                    self.index_asset_id, self.grid_id, roles["entity"]):
                raise ContractError("tensor: coupled index binding mismatch")
            if index.count > math.prod(grid.shape):
                raise ContractError("tensor: index count exceeds grid extent")
        elif index is not None:
            raise ContractError("tensor: unexpected index binding")

    def validate_header(self, header: ArrayHeader):
        if not isinstance(header, ArrayHeader) or (header.shape, header.dtype, header.fortran_order) != (
                tuple(a.size for a in self.axes), self.dtype, self.fortran_order):
            raise ContractError("tensor: header shape/dtype/order mismatch; no implicit conversion")

    @classmethod
    def from_dict(cls, doc):
        exact_keys(doc, {"schema", "_meta"} | set(cls.__dataclass_fields__), "tensor")
        if doc["schema"] != "tensor-field-v1":
            raise ContractError("tensor.schema: unsupported schema")
        nonempty(doc["_meta"], "tensor._meta")
        if not isinstance(doc["axes"], list):
            raise ContractError("tensor.axes: JSON array required")
        values = {k: v for k, v in doc.items() if k not in {"schema", "_meta"}}
        values["axes"] = tuple(AxisSpec.from_dict(a) for a in doc["axes"])
        values["temporal"] = TemporalSpec.from_dict(doc["temporal"])
        return cls(**values)
