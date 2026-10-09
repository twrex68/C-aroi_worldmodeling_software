# Author ruling R136 (2026-10-05): every stroke terminates ON the shoreline; mouth widths 1–15 km correlated with length/drainage; branching scales with stroke length

Recorded by the integrator (S13, session ce718594). Chain: … R134 → R135 → **R136**. Source: the author's reply in
the LP lake-stroke discussion (after the R135 per-lake verification was ordered).

## The author, verbatim

> *"all the strokes made should be terminating on the shore line. vary the mouths between 1km and 15km in width,
> somewhat correlated with length and drainage size of system. the longer the stroke the more it should have in
> terms of secondaries and tertiaries."*

## R136-1 — the rules

1. **Shoreline termination (universal)**: every authored stroke terminates exactly ON the shoreline of the water
   body it addresses — sea coast, lake shore, or channel bank. Strokes falling short are extended to the shore;
   overshoots are cut back to it. (Generalizes the R131 artifact-fix mouth extensions and the R135 lake trims into
   one normalization rule.)
2. **Mouth widths vary 1–15 km**, somewhat correlated with the stroke's length and the drainage size of its system
   (trunk length + attached tributary network) — bigger systems get wider mouths, with natural scatter, never
   outside the band.
3. **Branching scales with stroke length**: the longer the stroke, the more secondaries and tertiaries it carries.

*(impl)*
- Applies to ALL district controls (-b1 lineage: ET, KE, AU×3, LP, KT), not only LP/KT — the pilot input is
  uniform. LP/KT take it in the currently open update round; ET/KE/AU in a follow-up uniformity pass on their
  controls (no re-extraction — geometry normalization + width restationing + generation top-up only).
- [PROPOSED] mouth width: W = 1 + 14·s^γ km, where s is the stroke's normalized rank by (length + attached-network
  total length) within its district and γ gives a natural skew toward narrow mouths; ±20% seeded scatter;
  monotone-tapered along the final reach so the widening is confined to the mouth zone.
- [PROPOSED] branching: the measured-Norway spacing generation already yields count ∝ length; retained, with the
  per-segment density multipliers (R135-2) ON TOP, and verified per-stroke in the report (count vs length table).
- Shoreline snap tolerance [PROPOSED]: endpoints within 25 km of a shore snap along the stroke's own bearing /
  least-cost path; beyond that a stroke is NOT silently extended — flagged (it may be a hanging valley by intent).

## R136-2 — depth at mouth and backgrading (the author, same exchange)

> *"all of these obey the rule on depth at mouth and backgrading through channels"*

**The author (same exchange): "the rule for the channel depth is the fjord rule." = R117-1's AUTHORED numbers,
amended by the author for these features:**

> *"for the mouth add a range, 100m-125m correlating with drainage size for the max depth at the mouth."*

- Mouth centre max depth **100–125 m below the receiving water level, correlating with drainage size** (the
  largest systems reach 125 m; sea level at sea mouths, the lake's surface at a lake-draining mouth — *(impl
  reading)*). R117-1's flat 100 m stands for its original computed-canyon fjords; these drawn trend-line features
  take the range.

> *"for computed canyon fjords, only snap to 100m if it is a primary at the sea. for the secondaries and
> tertiaries they should be as deep at the mouth as the deepest point of where they connect. eg if the primary is
> 80m deep where a secondary connects the secondary starts 80m deep."*

- **The junction-continuity rule (all fjord populations, drawn and computed):** only a PRIMARY meeting the SEA
  takes the mouth snap (computed canyons: 100 m; drawn trend lines: the 100–125 m drainage-correlated range). A
  secondary's or tertiary's mouth depth = **the parent's depth at the junction point** — if the primary is 80 m
  deep where a secondary connects, the secondary starts at 80 m there — then backgrades inland by the same 5 m per
  8–15 km. This supersedes any reading of R117-1's "all-branch treatment" that would give every branch its own
  −100 m mouth. *(impl: applies to the -b1 controls now, and binds the final chain's computed-canyon fjord step
  (the R117-1 producer) when it runs — carried as a chain-build requirement.)*
- **U-shaped cross-section with a sharp floor**; from each shore the depth increases by 10% of the local maximum
  per 10 m, reaching the maximum 100 m from the shore (narrow shores dropping quickly).
- **Backgrading 5 m per 8–15 km** along the channel inland; all branches take the same treatment (R117-1's
  all-branch rule).
- Mouth WIDTH for these drawn features comes from R136-1(2) (1–15 km, correlated) — R117-1's "canyon width" clause
  applied to its computed canyons, not to drawn trend lines.
- v7's monotonic floor control stays on; a feature meets its receiving water AT that water's level at the junction
  (lake-draining valleys bottom relative to LAKE level; the waterfall channel keeps its stepped R12 staircase).

## R136-3 — the freedom boundary (the author, same exchange)

> *"where you have freedom is number and placement of secondary and tertiaries, and the specific shapes and carve
> along the trend lines."*

The system's creative latitude is exactly: **(a) the number and placement of secondaries and tertiaries**, and
**(b) the specific shapes and the carve along the trend lines** (the author's drawn strokes are trend lines —
sinuosity, local geometry, cross-profile, depth detail within the rules above). Everything else is bound: trunk
count and placement, mouth locations, shoreline terminations, the width/depth/backgrading rules, and the drawn
network's topology are the author's. No new trunk-level features; no re-routing a drawn trend beyond the organic
corridor.

## Status (2026-10-05, builder RET sub-round; integrator-checked and staged)

- **Clear-sea RESOLVED by forensics (R135-3)**: Box A (LP-F2) and Box B (authored on LP-F4; its LP-F5 appearance
  is the author's alignment paste — pixel-level match to F4's pristine at the same native coordinates) are the
  TWO real sections; Box C excluded as paste residue (matches no pristine anywhere; author's count = 2). LP
  control updated (A+B only, forensic numbers in `r135_clear_sea_note`); both LP plates re-rendered.
- **Lake accounting (R135)**: 30 distinct authored features terminate (≤3 km) at **Lake 1, the Carrand Sea
  system — all at its NORTHERN ARM** ("over two dozen" confirmed; read as the author's "northern lake", pending
  one-word confirmation). All other LP lakes: zero. The 5 lake-touching authored features reclassified
  `lake_draining: true` (lake 1); 12 generated features water-fixed (2 dropped, 10 trimmed); a self-caught bug
  (9 generated features wrongly tagged lake_draining) fixed. Zoom plate `PLATE_LP_lake1_zoom.png` carves ALL 30
  (30/30 green).
- **THE WATERFALL CHANNEL WAS NOT FOUND**: no partition channel (cls 3) component lies within 1,730 km of any
  authored stroke endpoint; Lake 1's northern arm touches no sea/fjord/channel class directly. Flagged, not
  guessed — awaiting the author's word on where the channel is / which strokes flank it.
- **R136 diagnostics (read-only)**: branching already scales with length (r = 0.84 LP / 0.99 KT for secondaries
  per trunk); mouth-width formula computed (γ=1.5 [PROPOSED], median 5.95 km); shoreline-termination flags being
  recounted with either-end logic before presentation. **The full R136 geometric implementation (shoreline snap,
  mouth stations, parent-first depth propagation, proof plates) is a dedicated follow-up round now that the depth
  rule is stable** — deferred deliberately by the builder mid-rule-churn, endorsed by the integrator.
- Staged: `control_LPF-b1_full.json` (3fb5fc10…), `PLATE_LP_west/east_confirmation.png` (bb1bf7ca…/34e3d098…),
  `PLATE_LP_lake1_zoom.png` (b49cff10…). Host note: the 221 MB control file intermittently mis-reads on this CPU
  (known instability); all scripts now retry reads.

## The geometric round COMPLETE (2026-10-05 late; builder RET; integrator-checked and staged)

- **2a orientation**: 178/1,239 LP and 33/91 KT trunks had reversed point order — fixed. **2b snap**: every mouth
  now ≤~2 km from a mapped shore (LP 1,010 snapped + the 34 R137-2 extensions; KT 55). **2c width/depth**: mouth
  widths 1–15 km and primary depths 100–125 m below receiving level, both rank-correlated with system size; the 30
  unattached-orange strokes promoted to their own primaries (orphan branches 294 → 0); parent-first inheritance
  wired through all 146,883 + 4,545 features — branch mouth depths form the intended continuum (LP median 146 m,
  p90 193 m), not a 100 m spike. **2d**: demonstration carves through the installed glacial v7, U cross-section
  confirmed empirically.
- **The corrected waterfall channel**: the real crossing is **8.18 km** at the pinch (lake y1546/x4560 → sea
  y1546/x4564), width 4.0 km [PROPOSED], carrying the full **84.5 m** lake-to-sea drop (the waterfall itself; the
  R12 staircase stays between the system's internal lakes). `r137_channel_create` updated; narrows zoom rebuilt.
- **Two engine findings (honest, from the proofs):** (A) v7's relief-capped carving (`control_rcap × relief10`)
  places the deepest cut somewhat inland of a flat coastal mouth — engine physics, visible on the proof plates.
  (B) **a datum mismatch**: v7's depth field means "below the 30 km-smoothed LOCAL UPLAND", while R136-2 means
  "below the RECEIVING WATER level" — equivalent near low-relief sea coasts, broken for lake-draining systems
  ringed by mountains (LP_trunk_771's −35.2 m absolute target is never approached). The rule and the data are
  correct; the engine needs a variant: **glacial v8 with a per-feature receiving-level datum mode** (null path
  bit-exact) before the pilot carves lake-draining fjords — build ordered 2026-10-05.
- Final controls `control_LPF-b1_full.json` (41f7f87b…, 321 MB) and `control_KTF-b1_full.json` (00190d2e…); all
  stage backups kept; plates incl. the three profile proofs staged in `S13_compositions/`.

## Glacial v8 → v9 (2026-10-05/06; the engine-side completion of the R136-2 depth contract)

- **v8 BUILT AND PROVEN, not installed** (builder GV8): `datum: "receiving"` + `receiving_level_m` per feature —
  the floor target becomes absolute (receiving − depth) instead of below-smoothed-upland. Null paths bit-exact
  both ways (no control; control without datum — report byte-identical). Patcher `make_glacial_v8.py`
  (66c6664e…), producer `l3_glacial_v8.py` (33602419…). Acceptance on real LP features confirmed the formula
  (the −35.2 m target computes exactly) and exposed the REAL limiter:
- **The `sculpt` carve domain excludes the shore zone** — ~88% of the lake-draining test feature's centreline,
  including its mouth, is outside the carvable domain in v7 AND v8 identically; the authored mouth depths
  (R117-1 / R136-2, 100–125 m below receiving water) are architecturally unreachable there regardless of datum.
  Migration note: v8's correct datum also diverges from v7 from ~10–25 km inland of sea mouths (one feature:
  166 m by 36 km) — the intended fix, to be quantified on a ~30-feature sample before rollout.
- **v9 BUILT, PROVEN AND INSTALLED (2026-10-06)**: `l3_glacial_v9.py` (sha 384ffd33…0250) + `l3_glacial_v8.py`
  (33602419…) and both patchers in `_s12_patchers/` (chain v7→v8→v9). Null chain bit-exact both ways (schema
  v2→v3 the one documented report difference). **Acceptance: the authored depths now land bit-for-bit** —
  LP_trunk_771's lake mouth exactly −35.2 m and LP_trunk_1's sea mouth exactly −108.9 m with the
  `authored_floor_zone_km` flag on; within-feature backgrade (0.43 m/km) and junction inheritance proven on the
  long-profiles. Sculpt-domain admission is per-feature-local (its own corridor at/below its receiving level +5 m
  [PROPOSED]); `prot`/lone_top/other features never overridden. A self-found double-cap bug (`cap_allow` using the
  un-exempted cap) was fixed pre-acceptance and null-reproven. **30-feature migration sample (60 runs green):
  divergence vs v7 is front-loaded at mouths (p90 242 m in 0–10 km, tapering inland; median 0 everywhere)** —
  i.e. the fix carves the mouths v7 couldn't reach, converging to v7 far inland. Open knobs for the eyes-on pick
  at the pilot previews: `mouth_admit_margin_m` (5 m too tight for cliff-ringed lake edges, fine for sea coasts)
  and `authored_floor_zone_km`. Architectural note for the author: the literal water-surface pixel at a mouth is
  frozen (correctly) and never carves — the authored depth appears from the first unprotected cell. Bookkeeping:
  LP_branch_LP_trunk_771_r1's receiving level still carries the numeric 84.5 pending the R138 re-propagation.
