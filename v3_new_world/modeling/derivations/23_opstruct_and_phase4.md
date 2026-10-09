# Derivation 23 — Phase 4: OP-STRUCT fabric, OP-NOISE, drainage graph

**2026-09-20 (S8). Scripts: `l3_opstruct_v1.py`, `cearoi_noise_v1.py` (+4
fixtures), `l3_drainage_graph_v1.py`, `l3_boundary_contracts_v3.py`.
Authority: R34-2 (Phase 3/4) under R32-2; audit "shared structure and
drainage first" rule.**

## OP-STRUCT v1 (structural direction fields)

**Target:** ridge/fabric orientation everywhere on land, measured from the
frozen v13 terrain, in the tensor representation the audit requires (never
raw angle averaging).

**Method:** native elevation gradients → per-block (96 px) gradient outer
products weighted by structure evidence (treatment classes 4/5/6 =
range/lone/hill) → metric correction by per-block step lengths
(NativeTransform / PolnariaAzeq) → evidence-weighted 3×3 tensor smoothing →
ridge orientation = minor eigenvector (mod 180°), coherence =
(λ1−λ2)/(λ1+λ2). Blocks below the evidence floor inherit the nearest
measured block on the same landmass (`source=transferred`) — the fabric-
transfer rule for hinterlands and basin floors (fault trends parallel the
adjacent front). `north_offset_deg` gives per-block compass rotation.

**Constants:** evidence floor 0.05 block fraction (plates confirm whiskers
appear exactly on drawn structure); scarp support threshold **300 m = 2× the
R19 hill-variance amplitude (±150 m)** — an uplift step ambient variance
cannot explain; no other new constants.

**Recorded approximation:** orientations live in the scale-corrected native
frame; rotated sheets carry a few degrees of skew. OP-CARVE consumes fabric
locally; exact world bearing is not load-bearing. Exact skew-free bearings
would come from the engine-v4 G-frame if ever needed.

**Results:** 11 sheets; 7,487 measured + 16,346 transferred blocks; per-
instance fabric for all structure classes; boundary-band evidence for all
106 pending pairs (no `pending_no_evidence`). AU triangle + Y-system canon
carried as data. Plates published (D04? candidates outlined — author
confirmations, R31).

## Contracts v3 (evidence resolution)

Scarp pairs: 3 sharp (real built uplift steps: ≥300 m), 74 ramps. Fault
pairs: 21 resolved with boundary strikes + continuity. D04 pairs: 8 →
`pending_author_d04` (nothing mechanical closes an author decision).
**568/576 resolved**; OP-CARVE remains blocked on the 8 + instance recipes.

## OP-NOISE v1

Fractal value noise (Gaussian lattice per octave, cubic zoom interpolation,
seeded via cearoi_seeds_v1 with the octave in the key) and
`smooth_upsample` — the C1 replacement for `np.kron` block upsampling.
Fixture n2: max pixel step 23× smaller than the kron step on the same
field; determinism bit-exact. Debt: no longitude-wrap variant yet (world
grid stage).

## Drainage graph v1

Extracted (not re-derived) from the v13 reach tables + partition lakes +
authored drainage: 15 edges, 6 lake ports (all verified within 6 px of
their bodies), 1 recorded pit, ET-61 carries its R22-2 authored-route
provenance, LP edges cross 4 boundary contracts (native-precision
confirmation of the block-face evidence). Every edge ships
`required_connection` flat indices for the engine v4 DT-04 gate. Lakes
without drawn outlets are honestly portless — their connections arrive at
L8 under R15-7. Plates published.

## Reproducibility

All outputs under `rf1/{opstruct,drainage_graph}_20260920_v1/` +
`boundary_contracts_20260920_v3.json`, hashed in
`detail_stage_freeze_20260920_v3.json` (166 files; supersedes freeze v1/v2,
both preserved). Loader gates: freeze verification + contracts-v3 pair gate
+ the DT-01/02 refusals — 6 fixtures green.
