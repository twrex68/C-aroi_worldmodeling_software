# Cëaroi height calibration proposal — Phase B.3 (ADQ-11, awaiting author sign-off)

**Date:** 2026-09-19 (S6). **Revision 2** — rough-country section corrected per **R19**
(roughness = variance on the local mean: hills ±100 / rough ±150 / badlands ±200 m).
**Status:** PROPOSAL. Nothing here runs until you approve; then a v12 pilot on LP renders
real cross-sections at your anchor sites for visual sign-off (ADQ-3) before any wider run.
Companion figure: `Review/overlays and ai output/calibration_cross_sections_v2.png`.

**Authority consumed:** your confirmed anchor ladder (R18-1), the micro-range ruling
(R18-2), the stamp-extent semantics (R15-1), the authorized relief-band table
(`CEAROI_V3_CONSTANTS.md`, author-locked 2026-09-16), R7/R10 classification, and the
formula-authority reset of R14-3. The old `8424·clip(w/6,…)^0.55` power law is discarded.

## 1. The mapping (monotone, anchored — no free power law)

### Circled ranges (R7) — crest envelope from width-in-stamps

Piecewise-LINEAR interpolation through your anchors, each pinned to an authorized band:

| knot | your anchor | width (stamps) | crest envelope |
|---|---|---|---|
| A | Kethara r4 — largest/most imposing | 4.51 | **8,424 m** (major collision; the ceiling) |
| B | LP r6 — ordinary major | 3.74 | **6,740 m** (typical collision) |
| C | Karas Guran r5 — substantially smaller | 0.91 | **4,640 m** (secondary) |
| floor | tiny circled ranges (LP-R10/R13, 0.2) | 0.20 | **~3,300 m** (between secondary and dissected-upland) |

Above 4.51 stamps: clamped at the ceiling. Between knots: linear. The envelope is per-range;
the crest *profile* inside it keeps derivation 11's shape, and **density keeps its
ridge-spacing role only** (R7-3). Width is measured in art space per R15-1 (stamp width =
mountainous extent). Wider comparable ranges always receive the greater envelope — monotone
by construction.

### Micro-ranges (R18-2) — uncircled multi-stamp clusters

**Clustering criterion (explicit):** lone components whose ink, dilated by half a
characteristic stamp width, merges into a group carrying ≥ 2 stamps of total ink. Singles
stay true lones. Clusters take a connected modest crest at the **dissected-upland band
~2,950 m** (±10% by cluster size), ridge-linked like a small range — your "modest range"
reading of LP cluster 252 (= ANCHOR-C2).

### True lone mountains (R7-2) — prominence-forward, ceiling-proof

Summit = local terrain + prominence; prominence grows with stamp size and isolation
("the farther from the range, the more dramatically they rise"):

| anchor | summit scale |
|---|---|
| D — dramatic far lone (your Ela Tarëm circle) | **~6,200 m**, hard cap 6,740 m |
| E — modest lone (LP lone 98) | **~2,250 m** |

**The change that matters: lone summits can never reach the 8,424 m ceiling.** In v7–v11
every sheet maximum was a lone peak at or near the ceiling — the audit's F03 finding. Under
this proposal the ceiling is reachable only by A-class range crests. **Titha's authored
6,500 m peak (R15-5) is an explicit exception**, carried as authored data, not formula
output.

### Hills, rough country, badlands — REVISED per R19 (2026-09-19, author correction)

Roughness is **variance on the local mean elevation**, not an absolute band: hills **±100 m**,
rough country **±150 m**, badlands **±200 m**, random and varied off the local mean (R7-6's
continuum maps onto the 100→150→200 amplitude scale; stamp density keeps shaping texture
character). The author's example: plains rising to ~1,500 m against a 5,000 m-ridge range
give foothills at 1,400–1,600 m abutting the true mountains. Consequence: the base-mean
field's mountain-approach rise scales with the adjoining range's magnitude (the old
plain+800 m apron clip is superseded), and the old `plain + (1680−plain)·hill_density`
relation is retired for v12. The constants table's "~1,680 m foothills" line is superseded
as a cap.

### Unchanged, restated for completeness

- Plains: `90 + 240(1 − e^(−D/450 km))`, D now from the metric library (great-circle).
- Passes: saddle = `approach_p40 + 0.35·(flank_p90 − approach_p40)`, wide saddles ×0.80 —
  applied ONLY on the partition's persisted corridors and authored passes; margins are
  protected (the F02 repair).
- Valleys: lowered toward the range's own plain, only on persisted valley masks.
- R8 northern taper, R15-4 southern taper (15% at 75°S → 0 at 60°S), Polnaria ×0.80 (R6-1):
  applied after, unchanged. The retired 2,950 m northern *hard cap* stays retired — the
  2,950 band above is a *class height* for dissected uplands, not a regional cap.

## 2. What you are approving (and what you are not)

Approving: the **magnitudes in the two tables** and the lone-ceiling rule. Not approving:
implementation constants (profile exponents, blend radii) — those remain implementation,
reviewed visually. Airship-pass implications (R15-8) are respected downstream: authored
passes keep crossable saddle floors; other separations may be high or narrow.

## 3. Validation sequence after your yes

1. v12 heights on **LP only**, consuming `lp_partition.npz` (never re-deriving gaps).
2. Real cross-sections rendered at all seven anchor sites + LP profile panels → your visual
   sign-off (ADQ-3).
3. Coverage invariants re-run on the v12 field (crest ordering matches R18-1; no lone above
   6,740 except authored exceptions; margins untouched).
4. Then the remaining ten sheets, then the R8/R15-4/R6-1 tapers, then handoff rebuild.

**One-word "approved" starts step 1. Any knot you'd move: name the anchor and the height.**
