# Author rulings — 2026-09-22 (R60)

Recorded by the integrator (S10). Chain: R51 → … → R59 → **R60**.
Author: *"proceed"* — F08.

---

## R60-1 — F08 CLOSED: one versioned input graph, and a loader that refuses

Audit F08 asked for *"one versioned input graph with explicit schemas, units,
coordinates, phase times, water-body IDs, source hashes, producer/version and
status. Reject stale or missing inputs instead of falling back."*

**This is not a new mechanism.** The project already solved exactly this for
the TERRAIN stage under R32/R34-2 (DT-01, DT-02):
`c1_detail_stage_freeze_v1.py` hashes every input into one immutable manifest,
and `cearoi_districts_loader_v1.py` treats a hash mismatch as a refusal for
every purpose. **Extending that pattern was the right move rather than
inventing a second one**, and §3a found it before anything was written.

- **`c1_climate_stage_freeze_v1.py`** → `climate_stage_freeze_20260922_v2.json`.
  Nine inputs: world stitch, bed v7, winds v3, passage contracts, the polar
  handoff, three libraries and the L4 solver — each with producer, version,
  status, coordinates, units, array schema, and **phase times** for the winds.
- **`cearoi_climate_loader_v1.py`** — no defaults. Missing, stale,
  schema-mismatched or insufficiently-signed inputs are **refused**.
- **`test_climate_loader_v1.py`** — **12 fixtures, ALL GREEN**, every one of
  which makes the loader fail on purpose. *A loader whose refusals are never
  exercised is a loader nobody has checked.*

## R60-2 — The specific defects F08 named, and what now happens

| defect | now |
|---|---|
| `SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")` — a forgotten env var silently reads a v13 field and reports a v20 result | **`L4SRC` is recorded FORBIDDEN.** Asking the loader for it raises. Unknown inputs have no default at all. |
| **B_SEA** is 15 in the legacy runner, 3.1 standalone in `sea_temperature_v20`, 15 in `q_ocean` | **recorded UNRESOLVED.** The loader *refuses to hand out a value*. A producer needing it must set it explicitly and record it. The prior hydraulic/absorption agreement that motivated 15 was established on the OLD map and does not validate the new one. |
| `R_B` / `R_EDDY` treated as immutable | recorded as **model parameters, not planetary constants**, per F08. |
| candidate inputs reaching a result | `purpose="solve"` accepts only **approved** or **validated**. The L4 solver itself is `candidate` and is refused for solve — correctly, since it is still held. |

## R60-3 — The graph is CONSUMED, not merely built

The port now loads `bed` and `winds` through the loader rather than by path,
and embeds `CL.provenance()` in its report. **Building the graph and not using
it would have repeated the exact F02 failure** the previous ruling just closed.

## R60-4 — The discipline proved itself on a live change, not a synthetic one

Wiring the port to the loader **changed the port**, which invalidated freeze
v1. That refusal was **verified live before the pointer moved**:

```
solver_l4: STALE INPUT. c1_l4_ocean_repointed_v4.py has changed since the
freeze (ce16cc802508 vs frozen 30901d9e8abc). This is a refusal, not a
warning - issue a NEW freeze rather than editing this one.
```

Freeze **v1 is preserved** as the record of the state before the port was
wired in; **v2** is current. Freezes are immutable — a change means a new one.

## R60-5 — One defect found in my own loader

The first version assumed anything not `.npz` was JSON, and raised
`JSONDecodeError` on the three `.py` libraries in the graph. Caught by the
fixture that loads a library for review. Source files are now hash-verified
like any other input and their text returned.

---

**Open after R60:** **F10b/D03** (fraction-aware physics mask — 31.5%
resampled against the accepted 28.9%, without eroding coastlines) and **D04**
(native-Polnaria polar adapter). Then **Gate A**.
