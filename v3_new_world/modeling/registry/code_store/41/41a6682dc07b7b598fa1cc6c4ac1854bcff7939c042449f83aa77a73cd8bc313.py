#!/usr/bin/env python3
"""
cearoi_climate_loader_v1.py  --  F08: the no-default loader for the climate
chain. Refuses at ingest.

THE RULE, which is the whole point
----------------------------------
Every climate-stage consumer loads through `load(name, purpose=...)`. There
are NO defaults. A missing input, a stale input, an input whose hash has moved
since the freeze, or an input whose array schema does not match what the
freeze recorded, is a **REFUSAL** — never a warning and never a fallback.

This exists because audit F08 found the opposite everywhere:

    SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")

A consumer that forgets the environment variable reads a v13 field and reports
a v20 result, and nothing anywhere says so. The same shape of bug gave B_SEA
two values (15 in the runner, 3.1 standalone) depending on how a script was
invoked.

DELIBERATELY THE SAME PATTERN AS THE TERRAIN STAGE. `cearoi_districts_loader_v1`
already does this for terrain under R32/R34-2 (DT-01, DT-02): freeze
verification, no silent defaults, refusal for every purpose on mismatch. This
is that discipline applied to the climate chain rather than a second invented
mechanism.

PURPOSES
--------
  purpose="solve"   -- the strict path. Status must be approved or validated;
                       candidate and provisional inputs are REFUSED, because a
                       number that reaches a result must be one somebody signed
                       or measured.
  purpose="review"  -- returns anything in the freeze, with its status, for
                       plates, audits and diagnostics. Never for a solve.
  purpose="experiment" (R66-6, added for the D08 ridge experiment) -- as
                       "solve", but ALSO admits status "experiment", and ONLY
                       from a freeze whose id contains "_exp_". A production
                       freeze can therefore never carry an experimental input
                       into a solve, and an experiment can never read a
                       production freeze's candidates.

CONTESTED CONSTANTS are refused outright by `constant()`. B_SEA has no agreed
value, so the loader will not hand one out; a producer that needs it must set
it explicitly and say so in its report.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
# The CURRENT freeze. v1 is preserved: it is the record of the state before
# the L4 port was wired to load through this module, and re-pointing the port
# is exactly what invalidated it. That refusal was verified live rather than
# assumed - the loader rejected `solver_l4` against v1 with a hash mismatch
# before this pointer moved.
FREEZE = RF / "climate_stage_freeze_20260922_v15.json"  # v15: R71-2 adopted baseline (lag + highs, no upwelling, + precip/koppen); v8, v7, v6, v5 kept
# (every generation records the freeze it ran against in its input_graph, so pass
# freeze_path= to reproduce an older one)

SOLVE_OK = {"approved", "validated"}
EXPERIMENT_OK = SOLVE_OK | {"experiment"}


class ClimateInputError(RuntimeError):
    """Raised for any ingest failure. Never caught-and-defaulted internally."""


def _sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_freeze(freeze_path=None):
    p = Path(freeze_path or FREEZE)
    if not p.exists():
        raise ClimateInputError(
            f"no climate-stage freeze at {p}. Build one with "
            f"c1_climate_stage_freeze_v1.py. Running without a freeze is not "
            f"permitted: an unfrozen chain cannot say what produced its result.")
    return json.loads(p.read_text(encoding="utf-8")), _sha256(p)


def _entry(doc, name):
    for e in doc["entries"]:
        if e["name"] == name:
            return e
    raise ClimateInputError(
        f"'{name}' is not in the input graph. Known inputs: "
        f"{[e['name'] for e in doc['entries']]}. The loader has NO defaults - "
        f"add it to the freeze rather than reaching around this.")


def load(name, purpose="solve", freeze_path=None, expect_keys=None):
    """Load a frozen input. Returns (data, meta). Refuses on any mismatch."""
    if purpose not in ("solve", "review", "experiment"):
        raise ClimateInputError(f"unknown purpose {purpose!r}")
    doc, freeze_hash = load_freeze(freeze_path)
    if purpose == "experiment" and "_exp_" not in doc["id"]:
        raise ClimateInputError(
            f"purpose='experiment' requires an EXPERIMENT freeze (id containing "
            f"'_exp_'); {doc['id']} is a production freeze")
    e = _entry(doc, name)
    p = PROJECT / e["path"]

    if not p.exists():
        raise ClimateInputError(f"{name}: frozen input is MISSING at {p}")

    actual = _sha256(p)
    if actual != e["sha256"]:
        raise ClimateInputError(
            f"{name}: STALE INPUT. {p.name} has changed since the freeze "
            f"({actual[:12]} vs frozen {e['sha256'][:12]}). This is a refusal, "
            f"not a warning - issue a NEW freeze rather than editing this one.")

    if purpose == "experiment" and e["status"] not in EXPERIMENT_OK:
        raise ClimateInputError(
            f"{name}: status '{e['status']}' may not feed an EXPERIMENT solve "
            f"either. Only {sorted(EXPERIMENT_OK)} may.")
    if purpose == "solve" and e["status"] not in SOLVE_OK:
        raise ClimateInputError(
            f"{name}: status '{e['status']}' may not feed a SOLVE. Only "
            f"{sorted(SOLVE_OK)} may. Load it with purpose='review' for "
            f"diagnostics, or get it signed off.")

    if p.suffix == ".npz":
        data = np.load(p, allow_pickle=False)
        frozen_schema = e.get("schema", {})
        for k, spec in frozen_schema.items():
            if k not in data.files:
                raise ClimateInputError(
                    f"{name}: frozen key '{k}' is absent from the file")
            if list(data[k].shape) != spec["shape"]:
                raise ClimateInputError(
                    f"{name}: '{k}' shape {list(data[k].shape)} != frozen "
                    f"{spec['shape']}")
        if expect_keys:
            miss = [k for k in expect_keys if k not in data.files]
            if miss:
                raise ClimateInputError(
                    f"{name}: consumer expected {miss}, which the file does "
                    f"not contain. Keys present: {sorted(data.files)}")
    elif p.suffix == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
    else:
        # source files are in the graph because the RESULTS depend on them.
        # They are hash-verified like any other input; the text is returned so
        # a caller can record or diff it. An earlier draft assumed anything
        # not .npz was JSON and raised JSONDecodeError on the libraries.
        data = p.read_text(encoding="utf-8")

    meta = {k: v for k, v in e.items() if k != "schema"}
    meta["freeze_id"] = doc["id"]
    meta["freeze_sha256"] = freeze_hash
    return data, meta


def constant(symbol, freeze_path=None):
    """Refuse to hand out a constant whose value is contested."""
    doc, _ = load_freeze(freeze_path)
    for c in doc.get("contested_constants", []):
        if c["symbol"] == symbol or symbol in c["symbol"]:
            raise ClimateInputError(
                f"{symbol} is recorded as {c['status']} in the input graph: "
                f"{c['values']}. {c['note']} The loader will not choose for "
                f"you - set it explicitly in the producer and record it.")
    raise ClimateInputError(
        f"{symbol} is not declared in the input graph. Declare it rather than "
        f"defaulting it.")


def provenance(freeze_path=None):
    """The block every climate-stage producer must embed in its report."""
    doc, h = load_freeze(freeze_path)
    return dict(freeze_id=doc["id"], freeze_sha256=h,
                inputs={e["name"]: dict(version=e["version"],
                                        status=e["status"],
                                        sha256=e["sha256"]) for e in doc["entries"]})
