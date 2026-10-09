# Author ruling R104 (2026-09-27, S12): batch 20's ADQ-129…131 answered (a); the ET v7 unresolved basins are intermountain valleys

Recorded by the integrator (S12, Opus level; R14-5). Chain: … R102 → R103 → **R104**.

## The author, verbatim

> *"Adq 129-131 a. on the Ela_tarem_v7_reference crops those unresolved basin examples are fine, they are intermountain valleys."*

(In the session, 2026-09-27 morning, after the delivery of the rebuilt candidates ET v7 / LP v7 / LP v8 and batch 20
in `AUTHOR_DECISION_QUEUE.md`; audit `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` F43–F50, D28, D29; plates
`Review/overlays and ai output/S12_sheet_build_v6/` and `_v7/`.)

## R104-1 — ADQ-129 (a): specks keep the prominence rule, are exempt from the shape gate

A lone stamp under 5 px keeps R100-5's prominence rule and its cone, but is exempt from the spike/crater/moat GATE and
is listed in the report (`speck_shape_findings`). With it, the reading built in v22 (A6): the shape gate measures
closed depressions in Stage D DOMAIN cells only; a pit in held plain cells beside a lone is Stage F's and the integrity
pass's ground, listed under `held_depressions`. *(impl)* driver v22 → v23 → v24 as built (audit F45); nothing to change.

## R104-2 — ADQ-130 (a): "peak" is the region's summit level

In the regional schedule (R100-2, R102-1) the peak fraction is the level the region's top 1% of cells reach, not a
per-cell ceiling: single cells may stand up to 1.4 × the peak-minus-mean span above the mean, and the transient run's
uplift is scaled to the region's headroom. *(impl)* driver v21's `--upland-u-headroom` (HREF 1,000 m, floor 0.05) and
`--upland-peak-fit` (K 1.4) as built (audit F44, D28 closed on ET v7 and LP v7/v8); the Stage C peak-margin floor is a
rollout item (F44's limits).

## R104-3 — ADQ-131 (a): dissection per region kind, calibrated on windows before the rollout

The rebuilt plates having been judged, the pre-raise fraction and the run time of the transient uplands are to be
calibrated PER REGION KIND on windows before the nine-sheet rollout: plateau kinds keep 25 Myr / 0.75; "hill and
valley" and "rolling" kinds take a smaller pre-raise and a longer run so they read as fully dissected country; the
in-between kinds ("raised ridge and hill", "canyon and hill") in between. *(impl)* a driver flag reading the kinds
from the regions file (region id → kind → q0, T; the defaults = today's values, so the flag off stays bit-exact);
window plates per kind for the author's pick; then a Stage D rerun of ET and LP (a domain change: fresh tiles) before
the rollout. Started 2026-09-27 as a subagent task (audit F51 when delivered).

## R104-4 — The ET v7 "unresolved basin" examples are intermountain valleys: accepted as built

The three WORST-basin crops on the ET v7 review plate (`ela_tarem_v7_review_crops.png`: 32,373 km² / 800 m at y3571
x4028; 7,545 km² / 627 m at y5974 x4212; 7,822 km² / 486 m at y6196 x3728) are intermountain valleys and are fine as
they are. They stay unresolved in the integrity pass (internally drained, sanctioned sinks in the routing), as ADQ-109
(a) already proposed for "the remaining basins". *(impl)* nothing changes in the build; the D16 entries for these three
close as accepted; the corresponding LP crops (9,696 km² / 1,028 m at y4022 x3546; 9,145 / 863 at y3698 x3990;
7,806 / 1,166 at y3426 x4227) are read the same way unless the author says otherwise (a note in ADQ-109).

## R104-5 — After this round, the ROLLOUT to every sheet: no more tuning or corrections

> *"after this round roll to all plates, no more tuning or corrections"* (the author, minutes later)

The current round is the last: what it contains is finished, and then the pipeline rolls to all eleven sheets with
no further tuning or correction rounds. The integrator's reading of "this round", stated so the author can object:
1. the per-kind dissection calibration (R104-3; the window plates come to the author once, with a recommendation
   per kind — if no other pick is given, the recommended variants go into the rollout);
2. the island plateau contract (ADQ-111 (a), R100-3 / R101-3 — ruled but not yet built in Stage C; built now as the
   last item of the round so the rollout carries it, window-proven on three islands with plates);
3. the fjord regions of the other fjord-coast sheets (R95: Kethara, Sironia, Kal Torith, Maris, the south of
   Arisca-Ulthwain) by the LP producer with LP's parameters — checked by dry runs on 2026-09-27: **Kethara** takes its
   confirmed R90-3 zone (land within 200 km of the indented northern sea, the terrain-weighted centre of R89-2; not
   its 6.3 M km² of district blocks); **Kal Torith** its D15 fjord-coast districts (853,000 km², a north–south
   axis); **the south of Arisca-Ulthwain** its three D15 regions (127,000–254,000 km²); **Sironia and Maris have no
   D15 blocks and no confirmed extent → no fjord upland** (the extents that "await confirmation on a regions plate"
   are not built: no correction round; if the author marks them later, a fjord upland is its own tile group and can
   be added by a targeted refit);
4. ADQ-132 taken as (a): the LP v8 ramp is the built state (the author may still say (b) — LP v7 stands as that
   candidate);
5. then the ET and LP Stage D rerun on the final driver (v25 with the kinds, the island field) and the nine-sheet
   rollout, sequentially, each sheet as chain Q6's sequence (Stage C → fjord regions where the sheet has them → Stage D
   → E → F → the integrity pass → the routing QA → plates → the review crops → the hill-cap check).
Not in the round (they stay as listed limits): the family-roughness amplitude lever (the fine band at 0.62 / 0.30 of
Earth on ET's windows), D22, D25, D29, the Stage C peak-margin floor, the smooth pass apron's texture. Nothing is
tuned after the rollout starts; defects found on the rolled sheets are recorded, not fixed, unless the author asks.

## R104-6 — The fjords carved with the Norway reference's character; the calibration pick accepted; PROCEED

> *"when you carve the fjords, make sure to give them character similar to the norway reference, other then that all
> looks good. proceed"* (the author, 2026-09-27, after the per-kind calibration plates)

The per-kind dissection pick (F51: hill and valley + rolling 0.35 / 50 Myr; raised ridge and hill + canyon and hill
0.55 / 35; plateau kinds 0.75 / 25) and the island contract in flight are accepted: **proceed** with the ET/LP reruns
and the rollout. The fjord coasts the rollout raises and carves for the first time (Kethara, Kal Torith, the south
of Arisca-Ulthwain) must carry the Norway reference's character (R94: the three Scandinavia images and the Norway
ETOPO window; the R93-1 fjord calibration — the fjord dissection time of 35 Myr against Norway's bands, the Stage E
trough set w0 2 / wmax 5 km, g0 200 / gmax 1,000 m, rcap 0.5 — as LP carries it). *(impl)* the same producers and
parameters as LP on every fjord sheet; each fjord sheet's plates include the R94 fjord review beside Norway (ETOPO
at the same scale and light, the Sognefjord / Nordfjord / Hardangerfjord transects) and the family band against
Norway is read from the Stage D report; the fjord upland and the trough set must share one extent per sheet.

## R104-7 — The island contract accepted; 20–25% of the islands stay lower-detail, lower-relief (the v17 kind)

> *"island contract looks good, but remember to leave 20-25% as lower detail lower relief similar to v17->stage d v 24
> (group[20006]) in et6_kamsanding.png"* (the author, 2026-09-27, on the plates of `S12_island_contract_v18/`)

The island plateau contract (F52, F53) is accepted. Of the eligible islands, 20–25% are to be left as the lower-detail,
lower-relief islands of the v17 field (the middle panel of `et6_kamsanding.png`: Kamsanding under v17 → Stage D v24,
group 20006 — a gently raised island, mean ~500 m, p99 ~1,100 m), not given a plateau. *(impl)* Stage C v20
`--island-contract-plain-share 0.225`: per sheet a seeded share (largest remainder over every size bin and texture
class alike — a large island may be one of them, as Kamsanding is; bodies with an authored exception or a
mid-mountain-island override are never chosen; the seed follows the inventory's scheme) is left out of the contract
and keeps v17's island treatment bit-exactly; the kept list is reported per sheet. The rollout uses it.

## R104-8 — The rollout pauses after Kethara; Kethara's fjords carved with greater detail than LP, against Norway

> *"pause after this one, make sure that progress is being captured as overnight reboots/crashes have been common"*
> — *"as in, complete all of kethara, then pause before starting kal torith"* — *"with kethara's fjords, attempt
> greater detail carving then was done for LP as a comparitor, make sure to compare to the norway reference, and if to
> flat on the interior of fjord area, take another pass to add multiple levels of detail."* (the author, 2026-09-27,
> 21:05–21:15)

1. Kethara's rollout run completes through its plates; nothing else is launched (Kal Torith waits for the author's
   word); the rollout tiles are archived and the registry refreshed when Kethara lands (top-up 8), so a reboot or
   crash loses nothing that cannot be resumed from the checkpoints.
2. Kethara's fjord upland is the comparator to LP's: its carving is to carry MORE detail than LP's, measured against
   the Norway reference (the ETOPO window and the three Scandinavia images of R94; the band ratios at 2–6 / 6–15 /
   15–40 km, the smooth-remnant share, the relief by scale). If the interior of the fjord area reads too flat (D25's
   smooth level plateau remnants), a second pass adds multiple levels of detail — nested valley orders and ridge
   texture from the landscape model (seeded start relief and erodibility variation at several scales on the fjord
   upland, and a longer fjord dissection time if needed), not noise laid on the surface. *(impl)* driver v28
   `--fjord-detail` window-tested on Kethara's fjord zone against Norway, then a Kethara-only refit of its fjord
   tiles (the other tiles resume) → Kethara `20260927_v2`, with the fjord review plate beside Norway for the author.
   This is the one deliberate exception to R104-5's "no more tuning", asked for by the author.

## R104-9 — The Kethara fjord result accepted; the rollout resumes with Kal Torith; the 8k renders wait for the stitch

> *"Kethara and LP fjord refit look good continue to kal torith"* — *"that's fine wait until stich"* (the author,
> 2026-09-28, the second on where the final 8k renders go)

The fjord detail pass (G5 on driver v30; audit F56, F57) is accepted on the plates. The rollout resumes: Kal Torith
next, then Arisca-Ulthwain, Sironia, Maris, Alturasia, Karas Guran, Kal Ushar, Polnaria, one sheet at a time on the
final producers — Stage C v20 and driver **v30** with the G5 fjord detail on every fjord sheet (Kal Torith, the south
of Arisca-Ulthwain) and the low-headroom fallback everywhere. *(impl)* chain v2 with `ROLLOUT_DRIVER=l3_mountain_lem_v30.py`
and, on fjord sheets, `ROLLOUT_EXTRA_D="--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50"`; each
sheet's tiles archived and the registry refreshed as it lands. LP's own fjords stay as rolled (the comparator of
R104-8; a G5 resume-refit of LP's fjord tiles is available on the author's word, ~2.5 h). ADQ-133's J1 option stays
open; G5 is what rolls. **No per-sheet 8k render is made: the full-resolution renders come with the world map after
the stitch (S11 §4, ADQ-57).** The rolled surfaces are the integrity `.npy` arrays per sheet; the review plates in
`S12_rollout_v1/` are the sheet record until then.

## What stays open

- **ADQ-132** (LP pass complex 14) — not answered in these words; taken as (a) for the rollout under R104-5 (LP v8 =
  the ramp) unless the author says (b).
- ADQ-109's limits themselves (the gorges, the cut/fill/gap numbers) and **D29** (the integrity pass's fill-or-breach
  choice inside a stamp flipping on unrelated changes) — with ADQ-109; not corrected in the rollout.
- ADQ-102…105, 107, 108 (batch 14) as before; none blocks the rollout (their (a) readings are what is built).
