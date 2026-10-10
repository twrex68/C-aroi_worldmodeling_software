"""Versioned world/grid/field contracts. SI units are explicit in parameter names.

This module has no filesystem access, project paths or inherited-model imports.
Validation proves input structure, not scientific correctness or author approval.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Any

NUMERIC_DTYPE_PATTERN = r"[<>=|](?:f(?:2|4|8)|[iu](?:1|2|4|8)|b1)"
PRIMITIVE_DTYPE_PATTERN = r"[<>=|](?:f(?:2|4|8)|[iu](?:1|2|4|8)|b1|[US][0-9]+)"


class ContractError(ValueError):
    """A caller-actionable refusal, with the offending field and reason."""


def exact_keys(value: Any, keys: set[str], where: str) -> dict:
    if isinstance(value, dict) and any(not isinstance(key, str) for key in value):
        raise ContractError(f"{where}: object keys must be strings")
    if not isinstance(value, dict) or set(value) != keys:
        actual = set(value) if isinstance(value, dict) else set()
        raise ContractError(f"{where}: expected object keys {sorted(keys)}; "
                            f"missing={sorted(keys - actual)}, extra={sorted(actual - keys)}")
    return value


def nonempty(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{where}: nonempty string required")
    return value


def identifier(value: Any, where: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", value):
        raise ContractError(f"{where}: invalid logical identifier")
    return value


def number(value: Any, where: str, *, positive: bool = False) -> float:
    if type(value) not in (int, float):
        raise ContractError(f"{where}: finite number required (booleans are not numbers)")
    try:
        result = float(value)
    except (ValueError, OverflowError) as exc:
        raise ContractError(f"{where}: finite representable number required") from exc
    if not math.isfinite(result) or (positive and result <= 0):
        raise ContractError(f"{where}: finite {'positive ' if positive else ''}number required")
    return result


def positive_int(value: Any, where: str) -> int:
    if type(value) is not int or value <= 0:
        raise ContractError(f"{where}: positive integer required")
    return value


@dataclass(frozen=True)
class PlanetSpec:
    radius_m: float
    gravity_m_s2: float
    surface_pressure_pa: float
    sidereal_day_s: float
    year_s: float

    def __post_init__(self):
        for key in self.__dataclass_fields__:
            number(getattr(self, key), f"planet.{key}", positive=True)

    @classmethod
    def from_dict(cls, doc: dict) -> PlanetSpec:
        exact_keys(doc, set(cls.__dataclass_fields__), "planet")
        return cls(**doc)


@dataclass(frozen=True)
class ArrayHeader:
    """Immutable primitive NPY schema, including safe legacy string metadata."""
    member: str | None
    shape: tuple[int, ...]
    dtype: str
    fortran_order: bool
    payload_bytes: int

    def __post_init__(self):
        if self.member is not None:
            nonempty(self.member, "array_header.member")
        if not isinstance(self.shape, tuple) or len(self.shape) > 8 or any(type(n) is not int or n < 0 for n in self.shape):
            raise ContractError("array_header.shape: invalid dimensions")
        if not isinstance(self.dtype, str) or not re.fullmatch(PRIMITIVE_DTYPE_PATTERN, self.dtype):
            raise ContractError("array_header.dtype: primitive supported dtype required")
        if type(self.fortran_order) is not bool or type(self.payload_bytes) is not int or self.payload_bytes < 0:
            raise ContractError("array_header: invalid order/size")
        itemsize = int(self.dtype[2:]) * (4 if self.dtype[1] == "U" else 1)
        if self.payload_bytes != math.prod(self.shape) * itemsize:
            raise ContractError("array_header: payload size disagrees with dimensions/type")

    @classmethod
    def from_dict(cls, doc: dict) -> ArrayHeader:
        exact_keys(doc, set(cls.__dataclass_fields__), "array_header")
        if not isinstance(doc["shape"], list):
            raise ContractError("array_header.shape: JSON array required")
        return cls(**{**doc, "shape": tuple(doc["shape"])})


@dataclass(frozen=True)
class WorldSpec:
    world_id: str
    display_name: str
    planet: PlanetSpec
    vertical_datum: str
    sea_level_m: float
    parameter_authority: tuple[tuple[str, str], ...]

    def __post_init__(self):
        identifier(self.world_id, "world_id")
        nonempty(self.display_name, "display_name")
        if not isinstance(self.planet, PlanetSpec):
            raise ContractError("planet: PlanetSpec required")
        nonempty(self.vertical_datum, "vertical_datum")
        number(self.sea_level_m, "sea_level_m")
        if not isinstance(self.parameter_authority, tuple) or any(
                not isinstance(pair, tuple) or len(pair) != 2 or not isinstance(pair[0], str)
                for pair in self.parameter_authority):
            raise ContractError("parameter_authority: immutable citation pairs required")
        names = [key for key, _ in self.parameter_authority]
        required = set(PlanetSpec.__dataclass_fields__) | {"vertical_datum", "sea_level_m"}
        if len(names) != len(set(names)) or set(names) != required:
            raise ContractError("parameter_authority: exactly one citation per required parameter")
        for key, source in self.parameter_authority:
            nonempty(source, f"parameter_authority.{key}")

    @classmethod
    def from_dict(cls, doc: dict) -> WorldSpec:
        exact_keys(doc, {"schema", "_meta", "world_id", "display_name", "planet",
                         "vertical_datum", "sea_level_m", "parameter_authority"}, "world")
        if doc["schema"] != "world-profile-v1":
            raise ContractError("world.schema: unsupported schema")
        nonempty(doc["_meta"], "world._meta")
        authority = doc["parameter_authority"]
        if not isinstance(authority, dict):
            raise ContractError("parameter_authority: object required")
        return cls(doc["world_id"], doc["display_name"], PlanetSpec.from_dict(doc["planet"]),
                   doc["vertical_datum"], doc["sea_level_m"], tuple(sorted(authority.items())))


@dataclass(frozen=True)
class GridSpec:
    """Describes indexing; registration/metrics are supplied by a named adapter.

    Arbitrary sizes are supported by this contract. A coordinate-system string
    declares an adapter, and does not imply that its numerical implementation exists.
    """
    grid_id: str
    world_id: str
    shape: tuple[int, int]
    coordinate_system: str
    registration_asset_id: str
    cell_reference: str

    def __post_init__(self):
        for key in ("grid_id", "world_id", "registration_asset_id"):
            identifier(getattr(self, key), key)
        if not isinstance(self.shape, tuple) or len(self.shape) != 2:
            raise ContractError("grid.shape: two-dimensional tuple required")
        for value in self.shape:
            positive_int(value, "grid.shape")
        identifier(self.coordinate_system, "coordinate_system")
        if not isinstance(self.cell_reference, str) or self.cell_reference not in {"center", "corner"}:
            raise ContractError("cell_reference: center or corner required")


@dataclass(frozen=True)
class FieldSpec:
    """A scalar 2-D field contract; phase/vector fields need their own version."""
    field_id: str
    grid_id: str
    quantity: str
    units: str
    vertical_datum: str | None
    mask_asset_id: str
    dtype: str

    def __post_init__(self):
        for key in ("field_id", "grid_id", "quantity", "mask_asset_id"):
            identifier(getattr(self, key), key)
        nonempty(self.units, "field.units")
        if self.vertical_datum is not None:
            nonempty(self.vertical_datum, "field.vertical_datum")
        if not isinstance(self.dtype, str) or not re.fullmatch(NUMERIC_DTYPE_PATTERN, self.dtype):
            raise ContractError("field.dtype: supported primitive numeric NPY dtype required")

    def validate_header(self, header: dict, grid: GridSpec) -> None:
        if grid.grid_id != self.grid_id:
            raise ContractError("field.grid_id: grid identity mismatch")
        if header.get("shape") != list(grid.shape) or header.get("dtype") != self.dtype:
            raise ContractError(f"{self.field_id}: shape/dtype mismatch; no implicit conversion")
