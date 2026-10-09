"""No-default district loader (R32 / DT-01, DT-02: refuse at ingest).

v2 (2026-10-01, agent_K; Stage H): + the generation v11 (rf1/districts_20261001_v11, sparse: the world-island
sheets), chain v11 -> v10 -> v9 -> v8 -> v7, default v11; every other sheet loads exactly what v1 loads.

The DT audit's core consumer rule: null or pending contract fields must never
be silently defaulted, and incomplete coverage must be refused, not papered
over. Every terrain-stage consumer of the district system goes through
`load_districts(slug, purpose=...)`:

- purpose="terrain"  -> REFUSES (DistrictContractError) unless EVERY instance
  has contract_status == "resolved" with non-null structure, physical
  parameters and boundary contract, EVERY boundary pair of the sheet is
  resolved in the current contracts generation (Phase 3, R34-2), coverage
  reconciles, and the generation's invariants are all green. Nothing
  downstream can consume a label as a mask.
- purpose="review"   -> returns everything, with pending/missing summarized in
  result["pending"], for plates, audits and contract-resolution tooling.

Instance ID zero is NOT ocean, NOT no-op terrain, NOT a default: v7 guarantees
every classified block an instance; a zero in `instance` where `district` > 0
is corruption and is refused for every purpose.

Freeze verification (R34-2): when the detail-stage freeze manifest exists,
every file this loader reads must match its frozen sha256 — a mismatch is a
REFUSAL for every purpose (an input changed after the freeze).
"""
import hashlib
import json
from pathlib import Path

import numpy as np

RF = Path(__file__).resolve().parents[3] / \
    "v3_new_world/modeling/intermediates/rf1"
GENERATIONS = {"v7": RF / "districts_20260920_v7",
               "v8": RF / "districts_20260920_v8",
               "v9": RF / "districts_20260920_v9",
               "v10": RF / "districts_20260920_v10",
               "v11": RF / "districts_20261001_v11"}     # v2: Stage H (sparse: the world-island sheets)
# v8/v9/v10 are SPARSE generations (R35-4 LP; R37-2 LP; R38-1 the ten
# other sheets); per-sheet fallback down the chain.
GENERATION_CHAIN = {"v11": ["v11", "v10", "v9", "v8", "v7"],     # v2
                    "v10": ["v10", "v9", "v8", "v7"],
                    "v9": ["v9", "v8", "v7"], "v8": ["v8", "v7"],
                    "v7": ["v7"]}
CONTRACTS = RF / "boundary_contracts_20260920_v4.json"
FREEZE = RF / "detail_stage_freeze_20260921_v7.json"
DEFAULT_GENERATION = "v11"     # v2 (v1: "v10"; v11 is sparse, so every v1 sheet falls to v10)


class DistrictContractError(RuntimeError):
    pass


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _verify_frozen(paths):
    """Refuse when a loaded file no longer matches the freeze (R34-2)."""
    if not FREEZE.exists():
        return "no freeze manifest (pre-freeze use)"
    frozen = {}
    for group in json.loads(FREEZE.read_text(encoding="utf-8"))[
            "files"].values():
        frozen.update(group)
    project = RF.parents[2]
    for p in paths:
        try:
            rel = str(Path(p).relative_to(project))
        except ValueError:
            continue                     # outside the project: never frozen
        if rel in frozen and _sha256(p) != frozen[rel]:
            raise DistrictContractError(
                f"{rel}: sha256 differs from the detail-stage freeze - an "
                "input changed after the freeze; REFUSED (new work needs a "
                "new generation + new freeze)")
    return "verified"


def load_boundary_contracts():
    if not CONTRACTS.exists():
        raise DistrictContractError(
            "boundary contracts generation missing - refuse, do not default")
    return json.loads(CONTRACTS.read_text(encoding="utf-8"))


def load_districts(slug, generation=DEFAULT_GENERATION, purpose="review"):
    if purpose not in ("terrain", "review"):
        raise ValueError(f"unknown purpose {purpose!r}")
    jpath = zpath = None
    for g in GENERATION_CHAIN.get(generation, [generation]):
        cand = GENERATIONS[g]
        if (cand / f"{slug}_districts.json").exists() and \
                (cand / f"{slug}_districts.npz").exists():
            jpath = cand / f"{slug}_districts.json"
            zpath = cand / f"{slug}_districts.npz"
            break
    if jpath is None:
        raise DistrictContractError(
            f"{slug}/{generation}: missing outputs in the generation "
            "chain - refuse, do not default")
    report = json.loads(jpath.read_text(encoding="utf-8"))
    z = np.load(zpath, allow_pickle=False)
    district, instance = z["district"], z["instance"]

    # corruption checks, refused for EVERY purpose
    bad = report.get("invariants", {})
    if not bad or not all(bad.values()):
        raise DistrictContractError(
            f"{slug}/{generation}: recorded invariants not all green: {bad}")
    if ((district > 0) & (instance == 0)).any():
        raise DistrictContractError(
            f"{slug}/{generation}: classified blocks with instance 0 "
            "(DT-02) - instance zero is not a default")
    cov = report.get("coverage", {})
    if not cov.get("audit_reconciliation", {}).get("match", False):
        raise DistrictContractError(
            f"{slug}/{generation}: coverage does not reconcile - refuse")

    _verify_frozen([jpath, zpath])

    pending = [r["district_instance_id"] for r in report["instances"]
               if r.get("contract_status") != "resolved"
               or r.get("structure") is None
               or r.get("physical_parameters") is None
               or r.get("boundary_contract") is None]
    # Phase 3 pair gate: the CURRENT contracts generation, not the embedded
    # skeleton rows (which stay "contract_missing" in the immutable v7 JSON).
    if CONTRACTS.exists():
        cdoc = load_boundary_contracts()
        unresolved_pairs = [c["contract_id"] for c in cdoc["contracts"]
                            if c["sheet"] == slug
                            and c.get("status") != "resolved"]
    else:
        unresolved_pairs = [p for p in report.get("adjacency_pairs", [])
                            if p.get("status") != "contract_resolved"]
    if purpose == "terrain" and (pending or unresolved_pairs):
        raise DistrictContractError(
            f"{slug}/{generation}: {len(pending)} instances with pending "
            f"contracts, {len(unresolved_pairs)} unresolved boundary pairs - "
            "terrain consumption refused (DT-01). Resolve contracts (S8 plan "
            "Phase 3/4); review/analysis callers pass purpose='review'.")
    return dict(district=district, instance=instance,
                glacial=z["glacial"], lat_blk=z["lat_blk"],
                area_blk_km2=z["area_blk_km2"], report=report,
                records=report["instances"],
                pending=dict(instances=pending, pairs=len(unresolved_pairs)))
