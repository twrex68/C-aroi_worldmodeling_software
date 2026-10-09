# Author ruling R135 (2026-10-05): D47 option 3 — summits rise with the base, the ONLY cap is the planetary limit; LP/KT subordinate branching is system-generated (densest LP-F2/3/4); two yellow-square clear-sea corrections

Recorded by the integrator (S13, session ce718594). Chain: … R133 → R134 → **R135**. Source: the author's reply to
the D47 (a)/(b) question and the five confirmation plates.

## The author, verbatim

> *"d47, option 3. to be clear the only authored limit is the one imposed by gravity and then relaxed by 1.10 by
> illiriac rock strength. from there the GENERAL height of ranges was picked based on the type of range and the
> stamp width/intensity/density/height. So if the fix would raise a mountain 500m-2000m as long as that doesn't
> exceed planetary limits then accept the raising of the range. do not squash ranges, if we hit unnautral limits
> present and explain what happened, the implications for terrain and habitability (like pushing an excessive
> amount into a glacial/snow line that isn't inhabitable year round). I am finishing the KT and LP plates now. For
> LP and KT I am NOT drawing secondaries and tertiaries. Please assign them and add organic corrections as before.
> the density of secondaries and tertiaries should be highest on LP-f2,3,4. I also put yellow squares around two
> sections that should be clear sea, the original art was not fine grained enough."*

## R135-1 — D47 "option 3": the cap reading

1. **The only hard limit on summit height is the planetary one**: the gravity relief ceiling relaxed ×1.10 by
   illiriac rock strength — canon **8,424 m max sustainable peak** (`v3_new_world/CEAROI_V3_CONSTANTS.md`,
   "Relief ceiling (v3)", author-locked 2026-09-16).
2. The R22 tiers / range-type heights were the **GENERAL** heights chosen at design time from range type and stamp
   width/intensity/density/height — they are NOT caps for this fix.
3. **When the D47 base-rise lifts a range 500–2,000 m, the summits rise with it** as long as the planetary limit is
   not exceeded. **Do not squash ranges** (the v24 compress-only behaviour is rejected).
4. **If the planetary limit binds ("unnatural limits")**: present and explain — what happened, and the implications
   for terrain and habitability (e.g., an excessive share of a range pushed above the glacial/snow line into
   year-round uninhabitable ground).

*(impl)* Stage C **v25**: `--stamp-base-rise` raises the stamp's target/ceiling fields WITH the base rise, clipped
only at 8,424 m; binds reported per component with: cells clipped, the forgone metres, and a habitability note —
area newly above [PROPOSED] 2,500 m / 3,000 m (the R112 ice-line band) by latitude, flagged where large. Null path
bit-exact to v24-off; v24's start-only behaviour retired.

## R135-2 — LP and Kal Torith: the author draws trunks and main branches ONLY

- The author is finishing the KT and LP plates now, **without secondaries and tertiaries**.
- **The system assigns the secondaries and tertiaries and adds the organic corrections, as before** (the L2-a2 /
  R131 method: Norway-calibrated spacing and lengths, terrain-guided bends, deterministic seeds, all tiered
  `generated_*`).
- **Density gradient: generated secondaries/tertiaries are DENSEST on LP-F2, LP-F3, LP-F4** (the central north
  coast), sparser elsewhere on LP and on KT [PROPOSED: a per-segment density multiplier, reported with the build].
- Note: the fixed-band shortcut used in the ET/KE/AU round (tertiaries skipped, fixed 12–28 km bands) is NOT
  acceptable here — the generation IS the subordinate structure for LP/KT, so the Norway calibration must be
  implemented properly this round.

## R135-3 — the yellow squares: two sections become CLEAR SEA

- The author has put **yellow squares around two sections that should be clear sea** — the original art was not
  fine-grained enough there.
- Reading: within each yellow box, the land is an art-resolution artifact; those sections are **open water** in the
  final terrain.

*(impl)* The yellow rectangles are extracted from the returned plates like the other ink (yellow hue band), inverted
to native cells, and recorded as `clear_sea` region objects in the affected controls. Downstream this is a LAND-MASK
correction, not just a carve: the pilot/rollout chain applies sea level + ocean class inside the boxes (coastline,
partition and masks update), flagged in the plan as a required chain input. Confirmation plates show the boxes and
the resulting coastline for the author's check before anything is applied.

## Delivered (2026-10-05, builder RET round 2: KT-F1 + LP-F1…F5 processed; integrator-checked and staged)

- **Extraction**: red coverage 98.0–98.6%, orange 91.0–92.2% (component-aware measure); LP-F3/F4/F5 carry the same
  harmless export ghost as ET-F2 (excluded). LP five-plate merge: 1,239 trunks, 137 seam dedups logged. LP-F6 not
  returned (no fjords in the LP-3 extension assumed, per R133's delivery note).
- **The Norway branching statistics were actually MEASURED this round** (25 fjord systems from the ETOPO window;
  `norway_branching_stats.json`): secondary length median 4.78 km, tertiary 6.14 km, spacing-derived constants
  [PROPOSED] 4.5 / 5.5 km. (Recorded: round 1's "Norway-calibrated" label was aspirational; this is the first real
  measurement.) Density multipliers [PROPOSED]: LP-F2/F3/F4 ×1.0 (densest), LP-F1/F5 ×2.5, KT ×3.3 (KT's authored
  density is already high; flagged as a judgment call).
- **Controls**: `control_LPF-b1_full.json` — **146,885 features** (1,239 authored trunks, 21,944 authored
  tributaries, 24,689 generated secondaries, 99,013 generated tertiaries; the literal Norway-rate result, flagged
  as likely needing a cap before it feeds forward) and `control_KTF-b1_full.json` — 4,545 features.
- **LP lake handling per R135 (R134 does not apply)**: 24 tiny overshoots (≤4.24 km) trimmed and labelled; **13
  flag-only — 12 of them generated features** (lake-unaware generation wandering into lakes; to be fixed by making
  generation lake-aware, no ruling needed) **and 1 authored stroke** (needs the author's word: drainage or trim).
  - **The author (2026-10-05, verbatim): "what do you mean one stroke? there should be over two dozen on the
    northern lake and several on both the fresh and salt water side of the waterfall channel."** Reading: the
    lake-touching strokes are DELIBERATE — over two dozen authored fjord/valley strokes drain INTO the northern
    lake, and several flank the waterfall channel on both its freshwater (lake) and saltwater (sea) sides. The
    intersection-only accounting under-stated this: strokes terminating at the shore (the correct final form of a
    lake-draining valley) mostly never overlapped lake pixels, and the 24 trimmed "overshoots" were largely these
    strokes being correctly cut back to the shoreline. They are lake-draining valleys, not collisions. A per-lake
    verification (counts of authored strokes terminating at each lake and on both banks of the channel, with a
    dedicated zoom plate of the northern lake + waterfall channel) confirms every drawn stroke is present and
    carved to the shore; the one deep-crossing authored stroke is read the same way (carved as a valley to the
    shore) unless the verification shows something odd.
- **Clear-sea boxes: THREE distinct sections found, not two** — Box A (LP-F2, native y926–980 × x1766–1813), Box B
  (the F4/F5 seam, y260–366 × x6337–6433), Box C (LP-F5, y989–1026 × x6666–6698). Flagged for the author, nothing
  guessed; record-only on the control, previewed as open sea on the plates.
  - **The author's answer (2026-10-05, verbatim): "sis three boxes marking two spots, I copied a section from one
    too the other to line up fjords at the plate cross over."** Reading: TWO real clear-sea spots; one detected box
    is residue of the author's own copy-paste used to align fjords across the F4/F5 seam (the same operation that
    left the ghost fragments in the F3/F4/F5 margins). The residue box is identified by image forensics
    (correlating each box's surrounding marked-image content), not by guessing; expected outcome A + B real, C the
    pasted residue — confirmed back to the author on the updated plate before the land-mask change goes anywhere.
- **Carves**: KT exhaustive — ALL 91 trunks + tributaries (182 runs, 0 failures, ~13 s/run on the new cropped-LEM
  window); LP sampled (70 runs, 0 failures, ~38 s/run — its fjord zone spans nearly the whole sheet, so the crop
  helps less). Both batches survived the 30-min cap via checkpoint resume.
- **Staged in `S13_compositions/`**: `PLATE_KT_confirmation.png` (cc4707ec…), `PLATE_LP_west_confirmation.png`
  (9bbbaf28…), `PLATE_LP_east_confirmation.png` (64a58797…), both controls.
- **Awaiting the author**: LP and KT — "carve this in the pilot?"; the three-vs-two clear-sea read; the one
  authored lake-touching LP stroke; the KT ×3.3 density judgment.
