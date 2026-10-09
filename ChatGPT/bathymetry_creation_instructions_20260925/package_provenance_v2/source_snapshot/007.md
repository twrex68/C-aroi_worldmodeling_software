# Author ruling R106 (2026-09-29, S12): ADQ-135 (a) — the hill regions fixed at source on every sheet; a new rule for graded seams (plateaus and cliffs joining the land); the fixes roll to the remaining plates and are re-run on the finished ones without discarding their compute

Recorded by the integrator (S12, Opus level; R14-5). Chain: … R104 → R105 → **R106**.

## The author, verbatim

> *"lets do a, point 1 is accepted. We also need to add a rule to naturally grade certain cliffs and plateaus, when
> created they tend to have a sharp 'jump' from the surrounding terrain on all sides. There should be at least some areas
> where the raised plateau or cliffs on islands grade naturally back into the surrounding land, leaving some portion of
> the plateaus/cliffs as sharp drops is fine (especially on the cliff meets water boundary) but we should have interior
> joins on other terrain types smoothed with only a few (say 10-15% of the meeting interior edges AT MOST) of the seams
> being extreme transitions. A prime example of a fix is Sironias large island Pantal, the raised plateaus on the north
> and south ends should have a smoother grade on the interior side where they meet the central plain. In general terrain
> features should not have excessively sharp transitions between them where it 'jumps' from one height to another or one
> type to another. Aside from that existing work is very good, so lets aim to introduce these fixes and roll them to
> remaining plates, and then have a method to re-run the new driver on existing data/plates to fix them, but keep the
> bulk of the good work so we don't throw out days of compute."*

(In the session, 2026-09-29 morning, on the ADQ-135 print-out: audit `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md`
F58 / F59, D31 / D33; the F55 rows for Kal Torith, Arisca-Ulthwain and Sironia.)

## R106-1 — ADQ-135 RESOLVED (a): the hill regions are fixed at source, on every sheet

The "hill and valley" and "rolling" regions are to be carved as real hill country wherever the ruled band is too thin
for it (KE-2, KT-1, UA-4, SI-1 / SI-1c / SI-2a so far), on every sheet — not only the small-cell ones. **Point 1 is
accepted as written:** driver **v32** (a new script version from a patcher; off = v31 bit-exact) with (i) the run
uplift of the hill kinds scaled to a real margin (~150 m over the mean) so the model carves valleys at that amplitude
instead of a huge uplift squashed afterwards, (ii) the lone stamps' surroundings excluded from each region's fit
statistics, and (iii) one fit for every hill-kind group — the symmetric scale about the mean on the widened margin, no
adjustment passes — which is what stops the SI-2a pinning (D33). Window-proven on KT-1, SI-2a, UA-4 and KE-2 before it
rolls; the affected regions of the finished sheets are refit afterwards (R106-3).

## R106-2 — THE SEAM RULE: plateaus and cliffs grade into the land; at most 10–15% of an interior join stays extreme

Raised plateaus (the island contract's, the canyon plateaus, the plateau stamps, the raised-plateau regions) and cliffs
are built with a sharp jump on all sides. From now on **every interior join** — a feature edge meeting other land, not
water — is graded naturally back into the surrounding terrain, with **at most 10–15% of its length left as an extreme
transition**; sharp drops stay where a cliff meets water, and some sharp stretches are fine elsewhere within that share.
The example to fix: Pantal (Sironia's large island) — its northern and southern raised plateaus get a smoother grade on
the interior side where they meet the central plain. The general principle: **no terrain feature jumps excessively
from one height to another or from one type to another.** *(impl, the integrator's reading, stated so the author can
object:)* a new post-Stage-D producer, `l3_seam_grade_v1` (between D and E in the chain; its own null path: no
qualifying seam → the surface bit-exact; protections, holds, lakes and the ceiling respected): it labels the feature
units (island plateau, canyon plateau, plateau stamp, raised-plateau region, range with its margin, hills, plain),
measures the step across every unit boundary, calls a seam stretch *extreme* when the step exceeds what an Earth
escarpment shows at the same scale (calibrated on the ETOPO Colorado Plateau edges), keeps a seeded 10–15% of each
interior join's length sharp (contiguous stretches) and grades the rest as a dissected escarpment — a ramp whose
width follows the step, with an irregular front and the drainage continued down it, not a smooth chamfer. Water-facing
edges are exempt. Gates: the extreme share of the interior joins ≤ 15% per sheet and per feature class; protections
bit-exact; the ceiling never exceeded; the drainage still outlet-connected. Plates: Pantal's two seams before | after |
the Earth escarpment, with profiles; an Ela Tarëm canyon plateau; an LP island; the sheet-wide seam map.

## R106-3 — Roll the fixes to the remaining plates; re-run them on the finished plates, keeping the compute

1. **The remaining sheets** (Alturasia, Karas Guran, Kal Ushar, Polnaria) WAIT for v32 and the seam producer: the v31
   sequence waiter was stopped at 09:1x (Maris, in Stage D since 06:38 on v31, finishes as it is; nothing launches after
   it). They then roll on the chain v3 order: Stage C → [fjord regions] → D (v32, + the small-cell case where the cells
   are small) → **seam grade** → E → F → integrity → QA → plates → review → hill-cap check.
2. **The finished sheets** (Ela Tarëm, LP, Kethara, Kal Torith, Arisca-Ulthwain, Sironia, Maris) are REFIT by a refit
   chain that keeps the bulk of the compute: Stage D v32 resumes from the ARCHIVED tiles (copied to a fresh work
   folder, never `--work` at the archive) — only the tiles whose signature changed re-run (the tiles holding hill-kind
   regions; the range-only tiles resume in seconds), then the seam grade and Stages E … hill-cap check (~20–30 min per
   sheet). Kal Torith's group tile holds both its ranges and KT-1, so its refit is the same ~11.5 h run as the
   ADQ-134 one and covers both. Each refit is a new generation tag; the rolled generations stay as the record.
3. The order of the refits and the remaining sheets is the integrator's, one tracked run at a time; each sheet is
   reported with its plates as before.

## R106-4 — Correction to the seam rule: long water-facing cliffs also get graded portions

> *"one correction for the seam rule, all water facing edges do not NEED to be sharp. adding random patches where it
> gently grades down, or has canyons that grade down, adds realism especially on large cliffs. If the water facing
> cliff is longer then 50km, there should be some portions that add variety and realism, so ~5% that grade on
> 50-250km cliffs, and 10% on 250km+ cliff lengths"* (the author, 2026-09-29, minutes after R106-1…3)

Water-facing edges are not all sharp. A water-facing cliff whose continuous length exceeds 50 km gets graded portions
— gentle grades down to the water, or canyons grading down through the cliff — as seeded patches: **about 5% of the
length on cliffs of 50–250 km, about 10% on cliffs of 250 km and longer**; cliffs under 50 km stay as built.
*(impl)* the same mechanism as the interior joins in `l3_seam_grade_v1` (contiguous seeded stretches; the cliff's
continuous length measured along its edge in physical km; the two shares as constants), reported per sheet with each
long cliff's length and graded share; at least one graded stretch on a long coast in the plates.

## R106-5 — Maris runs at the coarser-axis isotropic resample (0.63 km)

> *"lets do that and run the .63 isotropic"* (the author, 2026-09-29 ~15:00, on the integrator's report that Maris's giant
> group tile — about 90 M model cells under the driver's finer-axis resample of its 0.26 × 0.63 km cells — had run 8.5 h
> without its first 50-step checkpoint, a ~4-day run; the coarser-axis mode gives 0.63 km isotropic, still finer than Kal
> Torith, in about a day, and the driver's own note says the coarser axis is the physical resolution anyway)

Maris's v31 rollout run (Stage D from 06:38, driver v31, `--iso-mode fine`) is STOPPED and superseded before it produced a
generation (no Stage D folder was written; its Stage C field `uplift_field_20260927_v1_maris` stands and is reused). Maris
rolls once, on chain v3m (chain v3 + the `ROLLOUT_ISO` override, a separate file because v3 was in use by running chains)
with `--iso-mode coarse`: driver v32 (the hill headroom), the small-cell case, the seam grade v3, then Stages E … the plates
— tag `20260929_v1`, log `logs/rollout_maris_20260929_v1.log`, work `<scratchpad>/_work_rollout_maris_c`. R93-4's
"maximum native detail" stands for every other sheet (the finer-axis resample); Maris is the one exception, recorded here.

## R106-6 — Kal Ushar also runs at the coarser-axis isotropic resample

> *"lets also add kal ushar to the .63 isotropic list, it's a border case on feature scale"* (the author, 2026-09-29 ~17:45)

Kal Ushar (cells 1.43 km N-S × 1.05 km E-W) runs with `--iso-mode coarse` like Maris — its tiles resampled to the coarser
axis (1.43 km isotropic) instead of the finer (1.05 km). *(impl)* the orchestrator was relaunched at 17:5x: Karas Guran
(already in Stage D on the finer axis) finishes as it is and continues through the seam grade; then Kal Ushar on chain v3m
with `ROLLOUT_ISO=coarse`, Polnaria on v3m at the default (fine), then the six refits. The coarse-mode list is therefore
Maris and Kal Ushar; every other sheet keeps R93-4's finer axis.

## What stays open

- ADQ-134 (Kal Torith's passes; its ranges are covered by the R106-3 refit), ADQ-136 (the Kal Torith fjord strip),
  ADQ-132, ADQ-133 (J1), ADQ-109 / D29, ADQ-102…105, 107, 108 as before.
