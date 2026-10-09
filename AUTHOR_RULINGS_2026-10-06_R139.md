# Author ruling R139 (2026-10-06): the R138 schematic ACCEPTED — amended to five falls; steps 1 and 2 isolated by stretches, steps 3–5 close together

Recorded by the integrator (S13 continuation, the post-crash follow-up session). Chain: … R137 → R138 → **R139**.
Source: the author's reply to `PLATE_LP_r138_falls_raise_schematic.png` (staged 2026-10-06 11:45, sha 9705ccec…).

## The author, verbatim

> *"schematic accepted. step 1 and 2 can be separated by stretchesfrom each other and the later falls. step 3, 4,
> and 5 should be close together."*

## R139-1 — the rulings

1. **The R138 schematic is ACCEPTED**: the falls site (the registered yellow box), the ~400 m total drop to sea
   level, the 4-lake raise extent (the rasterized red-circle interior, `r138_raise_mask_native.npy`), and both
   measured deltas (Carrand +415.5 m, Saral +212.6 m to the ≥500 m floor). The chain-input-only semantics stand
   (recorded on the LP control, applied by the chain producers, nothing hand-carved). **This releases handoff
   §7.1 — the R138 re-propagation into the LP control.**
2. **The falls structure is amended to FIVE steps** *(impl reading, flagged for an easy veto: the staged plate
   drew FOUR steps [150/120/80/50 m]; the author's reply numbers a step 5, so the split is re-derived to five
   drops. If the author instead counted the falls head as step 1, the spatial structure below is unchanged and
   only the drop count reverts to four — one word corrects it.)*
3. **The spacing structure:** **steps 1 and 2 are each separated by stretches** — step 1 from step 2, and both
   from the later falls (run-out reaches of flowing channel between the major drops); **steps 3, 4 and 5 sit
   close together** (a tight cascade cluster at the lower end).

*(impl)*
- [PROPOSED] the five drops, steepest first per R138's proposal, summing to the full measured head→sea drop
  (~400 m nominal): **150 / 120 / 60 / 40 / 30 m**, each with its plunge pool — two isolated major falls, then
  the clustered triad.
- [PROPOSED] spacing along the registered course through the yellow box: falls head → step 1, step 1 → step 2,
  and step 2 → the cluster each take a stretch of **8–15 km**; within the 3–4–5 cluster the steps sit
  **0.5–2 km** apart. Station values resolve against the course's actual length at chain time; the proportions
  (isolated / isolated / clustered) are the ruling.
- `r138_falls_create` on the LP control is updated to the five-step structure with the spacing stations and this
  ruling's id; the stale pre-raise numerics still carried anywhere on the control (the known one:
  `LP_branch_LP_trunk_771_r1`'s receiving level, numeric 84.5) convert to the R138 "design ≥500 m, resolve
  actual at chain time" marker in the same sweep.
- The re-rendered five-step schematic returns beside the delivery as the record of the amendment — a
  confirmation copy, not a new gate; the acceptance stands.

## Delivered (2026-10-06 evening, the LP control builder; integrator hash-verified, diff-verified)

- **`r138_falls_create` updated to five steps** [PROPOSED 150/120/60/40/30 m]: the superseded four-step values
  kept as audit keys; the fixed ruling recorded as drop PROPORTIONS (0.375/0.3/0.15/0.1/0.075 of the nominal
  400 m); the spacing recorded as the proposed km bands plus EXPLICITLY-PLACEHOLDER proportional stations
  (resolved against the actual course length at chain time, per this ruling). Registration, course, width,
  semantics and the retaining-strip record byte-identical to R138's.
- **The stale-numeric sweep found a SYSTEMIC gap, not one straggler: 4,422 features** (not 1) still carried the
  numeric 84.5 — R138's conversion matched only receiving_kind containing "LAKE" or `lake_draining: true` (the
  37), never the generated descendants whose receiving_kind is "inherited from parent …" but whose join chain
  roots at a Lake-1 primary. All 4,422 were verified by walking every join chain to its root (0 exceptions,
  0 cycles) and converted to the exact R138 marker schema with the prior numeric preserved as a sibling baseline
  key (`LP_branch_LP_trunk_771_r1`, R136's named straggler, among them). Saral: 0 candidates exist (no authored
  stroke addresses it — the control's own measurement agrees; nothing owed).
- **The computed diff is exactly in scope**: 4,422 features changed only in the receiving-level keys; one
  non-feature key changed (`r138_falls_create`); one provenance key added (`r139_stale_numeric_sweep`); feature
  count and order unchanged; 0 unexpected diff shapes.
- Deliverables (in the follow-up session's workspace, staged after the R144 pass lands on the same copy):
  `control_LPF-b1_full_r139.json` (sha 571c1e18…), the pristine backup (2681883e…, matches the staged original),
  `diff_report.json` (70244433…). **The five-step plate IS staged:**
  `S13_compositions/PLATE_LP_r139_falls_raise_schematic.png` (e8192982…).
- Builder notes: the proportional stations are flagged placeholders on the plate and in the control; the render
  reused the archived R138 plate code (ArcGIS Pro's bundled Python for numpy/PIL, nothing installed); the
  control schema string was not bumped (not asked). The R144 density-curve regeneration runs as a follow-on pass
  on this delivered copy (the builder deferred it pending re-issue through a verified channel — correct
  procedure — and it was re-issued).
