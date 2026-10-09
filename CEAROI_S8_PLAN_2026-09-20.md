# Cëaroi S8 plan — 2026-09-20

Incorporates `CEAROI_S8_HANDOFF_2026-09-20.md` §4 and the ADOPTED
district-transition readiness audit
(`ChatGPT/CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md`, R32-1).
Step order per **R32-2**. The manifest remains the only current-build pointer.

## Phase 0 — adoption records (DONE this session)

All eight DT findings verified at source against the live scripts (R32-1 lists
the exact lines). R32 written; manifest + AGENTS.md updated; this plan written.

## Phase 1 — districts v7: mapping repairs (DT-02/06/07/08/09)

New generation `rf1/districts_20260920_v7/` via a NEW script
(`l3_districts_v7_v1.py`), consuming v6 as the author-reviewed candidate and
changing only what the fixes require. All authored placements preserved.

1. **Provenance first (DT-09):** sha256 of every input (partition v3 npz, v13
   aux, v1/v3/v4/v5/v6 rasters, corrections JSON, the generator source itself);
   HARD REFUSAL if any mandatory correction input is missing; full parent chain
   per instance (v1→…→v7 by max overlap); stable feature IDs distinct from
   display numbering.
2. **Complete coverage (DT-02):** every classified block gets an instance —
   tiny (<4-block) components become records (parent-linked where they are
   split pieces); ceil-division grid so no native pixels lie beyond the coarse
   extent; a persisted native-domain coverage policy giving every `land_final`
   pixel an explicit identity (district instance / lake surface / sub-block
   coastal fringe linked along land connectivity — never nearest-filled across
   water / flagged artifact). Polnaria's circular uncovered traces investigated
   against source + partition (likely the ADQ-12 disc-rim family) and flagged,
   not labeled.
3. **Connectedness (DT-06):** instances relabeled by 8-neighbour components;
   former multipart instances become explicit records sharing a
   `multipart_group` with the v6 display ID; splits stay geographic but
   connected. Native treatment/protection masks remain the authority for where
   recipes may act (recorded in the records as a standing constraint).
4. **Cold/glacial selector (DT-07):** true per-block latitude via
   `NativeTransform.latlon` (full affine, both axes) and `PolnariaAzeq.lat`;
   glacial as an area-weighted overlay honoring author designations first, then
   closest-feasible ~50% share of genuinely cold lake area. KG-E031 drops the
   erroneous default (diff-plate item); LP-E036's genuinely cold portion gains
   it.
5. **Arc note (DT-08):** blanket Kethara note removed; arc status becomes
   `arc_evidence: pending L2 footprint` — D03 authorizes a cordillera recipe
   only. No volcanic construction authority without an explicit tectonic
   feature ID + footprint.
6. **No-default loading (toward DT-01):** null contract fields become explicit
   `contract_status: "pending"`; a shared loader
   (`cearoi_districts_loader_v1.py`) REFUSES to serve instances with pending
   contracts to terrain consumers (review/analysis callers must opt in).
7. **Deliverables:** eleven sheets, coverage report per sheet, v6→v7 diff
   plates published to `Review/overlays and ai output/` for the author
   (round-6-style review; R31-5 silence rule).

## Phase 2 — engine repairs (DT-03/04/05) → `cearoi_erosion_v4.py`

- **DT-03:** full local metric — per-cell directional edge lengths and areas
  for all 8 directions including BOTH diagonal families, from the native
  affine (and azeq for Polnaria); diffusion face geometry reviewed alongside
  routing; tested against independent great-circle edges on rotated sheets +
  the polar transform. No `dx*dy` area on skew grids.
- **DT-04:** end-of-step actual-bed drainage reassessment after the LAST
  height-changing operation; required endpoints and body connections checked
  (not the conditioned flood surface, not mass balance); failed connections
  rejected or explicitly reconciled — never silently clipped back.
- **DT-05:** deliberate scalar/field `K` (and diffusion-coefficient) handling
  in a SHARED routing solve — never per-district closed catchments.
- Fixtures: retain the 15 v3 groups; add the audit's three counterexamples
  (Sironia (10,65) diagonal, the 30/29.9999 diffusion inversion, array-K
  probe); run compiled (numba) on this host for actual-JIT parity.

## Phase 3 — boundary contracts + freeze (DT-01)

Resolve the 552-pair worklist
(`.../district_transition_audit_20260920_01/boundary_worklist.csv`) into
pair-owned contracts: physical relationship, permitted support mask, metric
width or justified sharp structure, shared ridge/drainage crossings, tests.
One record per pair; same-class subdivisions share continuous fields. The
worklist's suggested relation is a review category, not geology. Then freeze:
input hashes, no-default loader checks, and the R32-3 exception ledger +
rejection gate policy — all before OP-CARVE.

## Phase 4 — OP-STRUCT, OP-NOISE, drainage graph (handoff §4.1-4.2)

Structural direction fields (fold/trellis orientations for D04? candidates,
fault-block trends for the D06 districts, KG rift + AU hinterland fabric,
Kethara arc trend — line/tensor smoothed, never raw angle averaging); OP-NOISE
with proper interpolation (kills the kron checkerboard); drainage-graph
extraction from v13 + water ports through the 3-px lake seals (catalogue
F8/annex contract) as inspectable intermediates. D04 confirmations go to the
author with these plates (open author item).

## Phase 5 — six frozen A/B/C cases, WITH joins (R29-2 + audit §sequence 5)

The existing six cases (alpine D01/D02, folded trellis D04, plateau edge D08 —
AU hinterland, quiet plain D09, volcanic cone, lake/coastal margin
D13/D15/D16 + the D06 variant), crops positioned to include representative
joins: mountain→piedmont/plain, D04→neighbour, AU front→high plain,
same-family quiet-plain split (must show NO seam), volcano→surroundings,
fjord/lake/coastal margins. Judged at 1:1 (R28 addendum) with the F5-corrected
metric suite; identical-recipe artificial-split and no-op controls; real sharp
structures included so the tests do not reward smoothing. **Continent-wide
rollout HELD until these pass** (R32-2). No silent budget growth beyond six.

## Phase 6 — marine proofs P1-P3 (R30 annex)

Minith profile on real controls; margin (shelf→canyon→fan) and
ridge/transform/abyssal on honest synthetic grids, through the SAME repaired
kernels (preserve mode, wrap, separate water/bed/material semantics).
Prerequisite: reconcile the L2 province registry (arc/hotspot inventories
disagree) — stage-A author choices when real geography is needed.

## Phase 7 — LP re-pilot → sheets → stitch (handoff §4.5-4.6)

Full new gate suite → author sign-off → ten sheets → Sil craters (R8-3) →
post-erosion drainage/partition rechecks → the stitch (eleven sheets + island
ledger S7-08 + polar handoff v3 → world grid; lake/marine topology as
connectivity; bathymetry after, under the annex). Districts G9 fine-detail
pass stays reserved post-climate; all intermediates persist for it.

## Open author items (unchanged from handoff §5 + new)

ADQ-9 (rift plate glance), ADQ-15 (lost LP drainage overlay), ADQ-16 (ET-61
route glance), ADQ-6/7/8; D04 confirmations at Phase 4 plates; KG-E031 glacial
question surfaces on the Phase 1 diff plates; district rounds continue at the
author's pace (R31-5); marine stage-A registry choices at Phase 6.
