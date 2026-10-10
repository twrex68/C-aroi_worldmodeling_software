"""Small indexed discharge -> volume operator with explicit seasonal duration.

Not a water-balance/model solve. Invalid entities are excluded with an explicit
validity mask, never inferred from zero. Strict cap bounds validation/replay RAM.
"""
import math
import struct

from .contracts import ContractError, GridSpec, number, positive_int
from .fields import CellIndexSpec, PhaseAxis, TensorFieldSpec


class DischargeVolume:
    def __init__(self, grid: GridSpec, phase: PhaseAxis, index: CellIndexSpec, field: TensorFieldSpec,
                 indices, rates, validity, *, max_values):
        positive_int(max_values, "max_values")
        if not isinstance(field, TensorFieldSpec) or not isinstance(phase, PhaseAxis) or not isinstance(index, CellIndexSpec):
            raise ContractError("discharge: typed field, phase and index required")
        field.validate_bindings(grid, phase=phase, index=index)
        if (field.quantity, field.units, field.temporal.meaning) != ("discharge", "m3/s", "interval_mean") or tuple(a.role for a in field.axes) != ("entity", "phase") or field.fortran_order or field.dtype not in {"<f4", ">f4", "<f8", ">f8"}:
            raise ContractError("discharge: entity x phase interval-mean m3/s required")
        if index.count * phase.count > max_values:
            raise ContractError("discharge: numerical value budget exceeded")
        index.validate_values(indices, grid, max_values=max_values)
        if not isinstance(validity, (list, tuple)) or len(validity) != index.count or any(type(v) is not bool for v in validity):
            raise ContractError("discharge: one explicit boolean validity per entity required")
        if field.validity_asset_id is None and not all(validity):
            raise ContractError("discharge: false validity requires a declared mask identity")
        if not isinstance(rates, (list, tuple)) or len(rates) != index.count:
            raise ContractError("discharge: exact entity rows required")
        parsed = []
        for row in rates:
            if not isinstance(row, (list, tuple)) or len(row) != phase.count:
                raise ContractError("discharge: exact phase columns required")
            values = tuple(number(v, "discharge.rate") for v in row)
            if any(v < 0 for v in values):
                raise ContractError("discharge: negative discharge is unsupported by this operator")
            parsed.append(values)
        self.grid, self.phase, self.index, self.field = grid, phase, index, field
        self.indices, self.rates, self.validity = tuple(indices), tuple(parsed), tuple(validity)

    def step(self, cumulative, phase_index):
        if type(phase_index) is not int or not 0 <= phase_index < self.phase.count:
            raise ContractError("discharge: phase index outside declared cycle")
        if not isinstance(cumulative, tuple) or len(cumulative) != self.index.count:
            raise ContractError("discharge: exact immutable cumulative state required")
        dt = self.phase.durations_s[phase_index]
        values = []
        for old, rates, valid in zip(cumulative, self.rates, self.validity):
            old = number(old, "discharge.cumulative")
            if old < 0 or (not valid and old != 0):
                raise ContractError("discharge: invalid cumulative state")
            new = number(old + rates[phase_index] * dt, "discharge.volume_m3") if valid else 0.0
            values.append(new)
        return tuple(values)

    def prefix(self, completed):
        if type(completed) is not int or not 0 <= completed <= self.phase.count:
            raise ContractError("discharge: invalid completed phase count")
        cumulative = (0.0,) * self.index.count
        for k in range(completed):
            cumulative = self.step(cumulative, k)
        return cumulative

    def encode(self, cumulative):
        if not isinstance(cumulative, tuple) or len(cumulative) != self.index.count:
            raise ContractError("discharge: wrong checkpoint size")
        return b"".join(struct.pack("<d", number(v, "checkpoint.volume")) for v in cumulative)

    def recover(self, raw, completed):
        if not isinstance(raw, bytes) or len(raw) != self.index.count * 8:
            raise ContractError("discharge: checkpoint must contain exactly one little-endian f8 per entity")
        expected = self.prefix(completed)
        if raw != self.encode(expected):
            raise ContractError("discharge: checkpoint numerical state differs from input prefix")
        return expected

    def result(self, cumulative):
        expected = self.prefix(self.phase.count)
        if self.encode(cumulative) != self.encode(expected):
            raise ContractError("discharge: incomplete or incorrect final state")
        try:
            total = number(math.fsum(v for v, valid in zip(cumulative, self.validity) if valid), "discharge.section_sum_m3")
        except OverflowError as exc:
            raise ContractError("discharge: section sum overflow") from exc
        return {"schema": "indexed-discharge-volume-v1", "world_id": self.grid.world_id,
                "grid_id": self.grid.grid_id, "phase_axis_id": self.phase.axis_id, "units": "m3",
                "indices": list(self.indices), "validity": list(self.validity), "volume_m3": list(cumulative),
                "section_sum_m3": total,
                "sum_meaning": "Sum across supplied river sections; not basin outflow or a global water balance"}
