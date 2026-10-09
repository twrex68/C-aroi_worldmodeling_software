# Cëaroi — handoff to session S7, written 2026-09-19 (end of S6)

For whoever picks this up next. Read this first. It supersedes
`CEAROI_S6_HANDOFF_2026-09-19.md` (whose defect list is now HEALED — see §2) and is the
current session handoff. `CEAROI_CURRENT_STATE_MANIFEST.md` remains the only current-build
pointer; trust it over any prose, including this file's.

## 0. The one-paragraph version

S6 took the project from "v11 candidate-defective, eleven P1 defects, do not erode" to
**v12.4: eleven clean sheets on a canonical, invariant-guarded partition, under an
author-approved and author-corrected calibration (rulings R14–R24 in one day), with every
audit P1 healed, the erosion kernels repaired and fixture-proven, numba installed, and the
erosion pilot authorized at moderate magnitude.** The author's live corrections (anchor D,
the lone-tier system, the 65-component classification, ±3% naturalness, plateaus, cliffs,
the blue-speck catch) are all canon and all implemented. Erosion has NOT run yet — the next
session starts there.

## 1. Read in this order

1. `AGENTS.md` → `CEAROI_CURRENT_STATE_MANIFEST.md` (the pointer; v12.4 + partition v2).
2. Ruling chain R14–R24 (all root, all 2026-09-19) — the day's canon. Highlights:
   R14/R15 (proposal ratification, map-authority tiers, Minith, Riftlands, illiriac
   airships), R16 (flat sheets canonical, world waters named), R17/R18 (anchor ladder
   FINAL), R19 (roughness = variance on local mean), R20/R21 (calibration + LP sign-off),
   R22 (four lone tiers + the 65 components), R23 (±3%, plateaus, cliffs), R24 (erosion:
   moderate, numba).
3. `CEAROI_S6_PLAN_2026-09-19.md` — the approved plan (Codex-proposal assessment + phases
   + the Opus worker template with its escalation lanes).
4. `CEAROI_CALIBRATION_PROPOSAL_2026-09-19.md` (rev 2, approved) and
   `CEAROI_EROSION_PROPOSAL_2026-09-19.md` (approved: moderate, R24).
5. `AUTHOR_DECISION_QUEUE.md` — what's open (very little) and the resolved log.

## 2. What S6 built (chronological)

1. **Phase 0 hygiene:** R9 written; the five stale S5 statements corrected in place
   (derivations 17/18, session record, R6-2, two metadata strings); two crashing c1
   scripts fixed; manifest v0 created.
2. **Plan:** Codex L3–L9 proposal assessed (adopted with ten changes), phases 0–C
   defined, author approved (R14-6).
3. **Gazetteer machinery:** review plates for all sheets + world + anchors; author
   replies by ID gave: world waters named (R16-4), lakes named (R16-3), peninsulas +
   Titha (R17-2), pass sets, and the full 65-component classification (R22-2).
4. **Metric library** `cearoi_metric_v1.py` — 9 fixtures green, including exact
   reproduction of the audit's polar-fill spherical mean and the R10-4 fit's overlay
   counts. All scales derive from R=10,509.0 km (the doc's 66,030 is a rounding).
5. **Canonical partition** `l3_partition_v1.py` → `partition_20260919_v2`: every pixel
   exactly one class; invariants as publish gates. Healed F01 (380,008 clipped px
   world-wide; LP's 69,340 exactly matches the audit), F02 (hills stay hills; margins
   protected), 4.3 (valleys + corridors persisted), part of 4.6 (land/lake IDs + fjord
   provenance persisted). v2 fills sub-2,000-px land pinholes (the author-spotted "blue
   specks" = crevice shading read as water); the Palan Sea guard keeps real enclosed seas.
6. **Heights v12** `l3_heights_v12_v1.py` → `heights_v12_20260919_v4` (v12.0 pilot →
   v12.2 R22 → v12.3 R23 → v12.4 pinhole fix), consuming the partition, never re-deriving
   gaps. Implements: anchored monotone range envelopes (knots 0.20→3,300 / 0.91→4,640 /
   3.74→6,740 / 4.51→8,424), authored uncircled ranges with segment-varying envelopes
   (ET-61 ~7,800 etc.), four lone tiers (60/25/10/5 → 3,185/3,800/4,300/5,000; percentile
   thresholds 0.93/1.49/1.73 stamps over 760 singles), R19 hills ±100 on the local base,
   range-scaled base approach (supersedes plain+800), R23 ±3% jitter + interior plateaus
   (800–1,500 m) + coastal cliffs (3–5%, 100–300 m), metric-true distances, along-channel
   (graph) falls grading (4.7 pilot fix), 4.4 shore-constrained lake levels, R9 fractal
   rift with badlands floor, per-sheet tapers (R8 north / R15-4 south / Polnaria ×0.80).
   Seven field invariants per sheet, publish refused on failure. Kethara is the only
   ceiling sheet; the F03 lone-peak-ceiling era is over.
7. **Erosion groundwork:** kernels repaired in `cearoi_erosion_v1.py` (epsilon
   priority-flood → flats route; deposition cannot write protected cells, blocked mass
   returned; energy-consistent droplet speed) — six fixtures green against the audit's
   synthetic basins, numba-optional. **numba 0.67.0 installed (R24), fixtures green under
   JIT.** No erosion has RUN.
8. **Polnaria world handoff v2** (heals F09/4.9): from v12.4 + partition v2 + the fitted
   projection; off-grid 29.41% native-px (audit: 29.26%).
9. **Docs/plates published** to `Review/overlays and ai output/` (R16-6); author's files
   live in `Review/Cearoi reference images/`.

**Audit scoreboard: every F01–F11 P1 is healed or gated** (F10 kernels fixed, run
pending; F12 island inventory regenerated; F14/F15 metadata + script fixes done).

## 3. Lessons learned (add these to your reflexes)

1. **The author's eye beats heuristics — three times today.** ANCHOR-D ("that's a modest
   range"), the Polnaria off-land "finding" (rim + speckle artifacts, not coastal stamps),
   and the blue specks (land pinholes). Always render, always show, never argue with the
   drawing.
2. **Measure before asserting — and beware your own crop.** The speck "still there" false
   alarm came from including real sea in the comparison window. Define the metric
   (ocean-px-near-ink), then measure.
3. **Invariants as publish gates work.** Not one silent regression all session; the run
   refuses to write, so bad fields cannot propagate. Extend this pattern to erosion.
4. **Exact audit numbers make the best fixtures.** 69,340; 151.5433 m; 11,105/2,231/1,440;
   the 7×7 basin. Reproduce the evidence, then never lose it again.
5. **Plate-and-reply-by-ID has extreme throughput.** ~15 ADQ items closed in a day; the
   author classified 65 components in one message. Prepare plates; ask by ID; record as
   R-rulings immediately.
6. **Two-exemplar rules are traps.** LP-252 vs ET-67 defeated every geometric criterion;
   the right move was a plate, not a threshold. When authored semantics diverge from
   geometry, ask.
7. **±3% naturalness (R23-1) is standing law** — in the master prompt now. No authored
   magnitude ships exact.
8. **Background batches: count outputs, grep invariants, then believe.** 33-stage chains
   ran clean, but each was verified by count + per-sheet JSON, never by the final log line.
9. **This host:** numba NOW INSTALLED (0.67.0); numpy 2.5.3/scipy 1.18.1/pillow; OpenCV
   still banned (R10). Coarse EDT (`edt_km_coarse`) avoids the full-frame float64 crash
   class. Sheets live in `Review/Cearoi reference images/` — scripts have a fallback.
10. **Generation discipline paid off** — v1→v12.4 all preserved; every rollback and
    comparison this session was possible because nothing was overwritten.

## 4. Next steps, in order (S7 starts here)

1. **Erosion benchmark:** one representative LP tile (e.g. 2048² around LP-R05) through
   fill/route/incise/diffuse with numba; measure runtime + memory; state the full-sheet
   estimate BEFORE the wide run (master prompt preflight).
2. **LP erosion pilot** at moderate magnitude (R24) with the R24 illiriac constants
   (K×0.75, S_c 45°, both ±3%): protected classes untouched (invariant), pre/post
   reports, renders + cross-sections at the SAME anchor sites → author visual sign-off.
3. **Remaining ten sheets** after the yes; then **Sil craters** (R8-3, after erosion,
   drainage recheck), then re-run the partition-consistency checks post-erosion.
4. **Stitch + world grid:** eleven sheets + islands (inventory exists) + Polnaria handoff
   v2 → composite; carry lake/marine topology as connectivity, not averaged elevation
   (handoff 4.5/4.6 world-grid half is still the open engineering); bathymetry from L2
   constraints (Minith depth profile per R15-3: deepens east, 1,000 m+ deeps).
5. **Downstream contracts:** manifest-only inputs for L4/L6/L7 (no `OCEAN = elev < 0`).
6. **Then Phase D** (climate) per the frozen register in the plan — nothing before C
   completes.

## 5. Open author items (tiny)

- Erosion pilot visual sign-off (comes with S7's step 2).
- The illiriac erosion constants are implementation-status (R24) — flag at the pilot.
- Long-standing parked: ADQ-7 (Titha layout, author-initiated), ADQ-8 (fertile-plains
  check at L6/L7), ADQ-9 (rift-mask full-basin re-extraction per R16-2 — fold into the
  stitch), the L2 hotspot note (R15-5 recorded; L2 doc update pending).

## 6. Backups

`backups/S6_2026-09-19/S6_docs_scripts_snapshot.zip` — all root docs, rulings, prompts,
scripts, derivations and run reports (192 files). Data generations are NOT in the zip:
they are preserved in place, immutable, under `v3_new_world/modeling/intermediates/rf1/`
(partitions v1/v2, heights v1–v11 and v12.0–v12.4, plates v1–v3, handoffs v1/v2) — do not
overwrite any of them; write new generations.
