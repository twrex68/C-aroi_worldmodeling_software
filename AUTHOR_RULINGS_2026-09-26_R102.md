# Author ruling R102 (2026-09-26, S12): batches 16 and 17 answered — the rough-country height rule, the bindings' readings, the pass shape and proof, the LP wind gaps, the lone rule

Recorded by the integrator (S12, Opus level; R14-5). Chain: … R100 → R101 → **R102**.

## The author, verbatim

> *"ADQ117 through 123, option a"*

(In the session, 2026-09-26, after the delivery of `CEAROI_S12_HANDOFF_2026-09-26b.md` §10.2 with batches 16 and 17
in `AUTHOR_DECISION_QUEUE.md`.)

## R102-1 — ADQ-117 (a): the regional envelope is the height rule for bound rough country

The targets of a bound region (Stage C v16, `--regions`) come from the **regional summit envelope**: the lone-and-hill
summit level averaged over the region's support at 60 km (`--region-env-sigma-km 60`), so hill country between the
massifs stands at the region's level rather than in halos around each lone stamp (on the ET-1 window: the median
region cell rises 78–143 m instead of 14–30 m, the p90 unchanged). The per-kind mean/peak fractions of the proposal
table (Agent C, handoff §10.2: raised plateau / canyonlands 0.35 / 0.55; high plateau canyon and valley 0.35 / 0.55;
raised plateau 0.35 / 0.55; raised ridge and hill 0.25 / 0.45; canyon and hill 0.25 / 0.45; hill and valley 0.18 /
0.35; rolling 0.18 / 0.35) stand as the implementation values, judged on the plates.

## R102-2 — ADQ-118 (a): the three readings of the bindings confirmed

- ET-RC11 belongs to **ET-3** (not ET-2).
- "South is a raised plateau" (ET-3) = its four southernmost provinces, **ET-RC29, 11, 18, 36**.
- "Sloping down / fading to the western plains" (ET-1, ET-3) = a **westward tilt** of the target (270°; drop 0.6 on
  ET-1, 0.5 on ET-3). The same reading applies where another region's description says so.

## R102-3 — ADQ-119 (a): the two 1 m-relief lone specks stay lones

ET lones at y2816 x3327 (19 px) and y3136 x3201 (23 px) keep their identity and stand as knobs of at least 100 m above
their ring (the R100-5 rule); no reclassification.

## R102-4 — ADQ-120 (a): the pass shape as built (driver v19 `--pass-saddles`)

Col tolerance 2% of the control (at least 10 m); detail carving at most min(80 m, 35% of the drop); the whole
authored gap usable; enclosed margin pockets absorbed into the pass; the R91 foothill growth faded to nothing beside
the pass; the approaches released to the landscape model on a ≥ 1% ramp; the crest held at the authored height.

## R102-5 — ADQ-121 (a): the route proof's thresholds are FROZEN

Route steps ≤ 25%; usable crest share ≥ 50%; counter-climb ≤ max(20 m, 10% of the drop); a drop ≥ 10 m to each
side; flat share ≤ 25%; **no lower crossing through any land within 15 km of the crest.** The author gave no
climb-angle number for R15-8, so the 25% step stands as the passability limit until one is given.

## R102-6 — ADQ-122 (a): the LP wind gaps are fixed in a driver v20, then re-proven

v20: the held divide spur runs along the whole mountain boundary out to the 15 km foot distance, and the approach
drop is capped so the released approaches no longer act as low base levels that cut wind gaps through the
neighbouring range; the LP pass window (2050/5400/400×550) and the ET corridor window are re-proven under R102-5.
v20 also carries the two v19 limits the report named for it: the masked flatness test (L3) and the lone cone centred
on the stamp core when the raise exceeds the modelled relief (L8).

## R102-7 — ADQ-123 (a): the lone rule as built (driver v19 `--lone-prominence`)

Every lone is checked; P_min = min(200 m, 15% of the lone's equivalent radius); "above its surroundings" = above the
ring's 90th percentile within 5 km; a submerged lone is RAISED by default (its record relief, at least P_min, above the
new base), capped at the lowest R22 tier cap above its summit; the lowering of the upland is the fallback where the
cap bites and is reported where infeasible; the R22 tier caps are the only absolute summits the driver knows; **the
R94 fjord lones stay under R94's rule** (they already stand 600–1,600 m above their plateau).

## R102-8 — What follows (the order of work, R100-7)

1. v20 (Agent A resumed) and the all-sheet region bindings in Stage C v16's format with the regional envelope
   (Agent C resumed), both window-proven; then tracked Stage C v16 fields for ET and LP.
2. The ET and LP REBUILD as complete candidates on the v16 fields with v20 (the tiles will not resume: the fields
   change) — wide compute, pre-flighted in the handoff for the author's go.
3. The remaining proofs (the island plateau contract, the canyon margin, KE-1), then D22, D16, D25, then the rollout.
