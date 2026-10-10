"""Water-volume ledger with explicit scope, term completeness and provenance.

This verifies arithmetic and declarations, not the truth of provenance claims.
Residual-derived losses are diagnostic estimates, never independent closure.
"""
from dataclasses import dataclass
import math

from .contracts import ContractError, identifier, nonempty, number


@dataclass(frozen=True)
class WaterTerm:
    term_id: str
    scope_id: str
    period_id: str
    role: str
    volume_m3: float
    provenance: str
    derivation: str

    def __post_init__(self):
        for key in ("term_id", "scope_id", "period_id"):
            identifier(getattr(self, key), key)
        if self.role not in {"inflow", "outflow", "storage_change"} or self.derivation not in {"independent", "residual"}:
            raise ContractError("water term: explicit role and derivation required")
        value = number(self.volume_m3, "volume_m3")
        if self.role != "storage_change" and value < 0:
            raise ContractError("water term: flow magnitude cannot be negative")
        nonempty(self.provenance, "provenance")


def assess_budget(terms, *, scope_id, period_id, required_terms, absolute_tolerance_m3,
                  relative_tolerance):
    """Use signed storage delta S_end-S_start; never infer absent storage as zero."""
    identifier(scope_id, "scope_id")
    identifier(period_id, "period_id")
    absolute = number(absolute_tolerance_m3, "absolute_tolerance_m3")
    relative = number(relative_tolerance, "relative_tolerance")
    if absolute < 0 or not 0 <= relative < 1:
        raise ContractError("budget: invalid explicit tolerance")
    if not isinstance(required_terms, dict) or not required_terms or any(v not in {"inflow", "outflow", "storage_change"} for v in required_terms.values()):
        raise ContractError("budget: explicit complete term/role inventory required")
    for name in required_terms:
        identifier(name, "required_term")
    if "storage_change" not in required_terms.values() or "inflow" not in required_terms.values() or "outflow" not in required_terms.values():
        raise ContractError("budget: inflow, outflow and storage inventories required")
    if not isinstance(terms, (tuple, list)) or any(not isinstance(t, WaterTerm) for t in terms):
        raise ContractError("budget: typed terms required")
    by_id = {t.term_id: t for t in terms}
    if len(by_id) != len(terms) or set(by_id) - set(required_terms):
        raise ContractError("budget: duplicate/unexpected term")
    for term in terms:
        if term.scope_id != scope_id or term.period_id != period_id or term.role != required_terms[term.term_id]:
            raise ContractError("budget: scope/period/role mismatch")
    missing = sorted(set(required_terms) - set(by_id))
    residual_terms = sorted(t.term_id for t in terms if t.derivation == "residual")
    result = {"scope_id": scope_id, "period_id": period_id, "units": "m3", "missing_terms": missing,
              "residual_derived_terms": residual_terms, "independent_closure_verified": False, "passed": False}
    if missing:
        return result | {"status": "INCOMPLETE"}
    try:
        inflow = math.fsum(t.volume_m3 for t in terms if t.role == "inflow")
        outflow = math.fsum(t.volume_m3 for t in terms if t.role == "outflow")
        storage = math.fsum(t.volume_m3 for t in terms if t.role == "storage_change")
        residual = math.fsum((inflow, -outflow, -storage))
        scale = max(inflow, outflow, abs(storage))
        bound = max(absolute, relative * scale)
        if not all(math.isfinite(v) for v in (inflow, outflow, storage, residual, bound)):
            raise OverflowError
    except OverflowError as exc:
        raise ContractError("budget: unrepresentable sum") from exc
    arithmetic_passed = abs(residual) <= bound
    return result | {"status": "NONINDEPENDENT" if residual_terms else "CHECKED",
                     "inflow_m3": inflow, "outflow_m3": outflow, "storage_change_m3": storage,
                     "residual_m3": residual, "bound_m3": bound, "arithmetic_passed": arithmetic_passed,
                     "independent_closure_verified": not residual_terms and arithmetic_passed,
                     "passed": not residual_terms and arithmetic_passed}
