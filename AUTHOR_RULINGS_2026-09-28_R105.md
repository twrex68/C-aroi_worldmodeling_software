# Author ruling R105 (2026-09-28, S12): the small-cell sheets get a correction before they roll — a case in the driver that adds detail on small cells without over-carving the large-cell sheets

Recorded by the integrator (S12, Opus level; R14-5). Chain: … R103 → R104 → **R105**.

## The author, verbatim

> *"correct the issues found with kal toriths lesser variety on the smaller cells for maris and sironia, they will likely
> have similar issues and we should add a case in the driver that can add details to those smaller cells without
> overcarving the bigger ones like Karas Guran"*

(In the session, 2026-09-28 evening, on the Kal Torith `20260927_v1` report: audit
`CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` F58, defects D30–D32, batch 21 ADQ-134…136; plates
`Review/overlays and ai output/S12_rollout_v1/kal_torith_20260927_v1_review_crops.png` and `_fjord_review.png`.)

## R105-1 — The rollout's "no more tuning" (R104-5) is amended for the small-cell sheets

The issues Kal Torith showed on its 0.56 × 0.90 km cells — the largest ranges capped on the ceiling (D30: the fit of the
model's free relief to the envelope floored at 0.2, the overshoot clipped), the "hill and valley" region KT-1 left as a
featureless plain (D31: a ruled peak margin of 33 m), and the fine texture at 2–6 km at 0.32 of Earth against 0.58 on
Ela Tarëm — are to be **corrected before Sironia and Maris roll**, since their cells are as small or smaller. This is the
author's second deliberate exception to R104-5 (the first was R104-8, Kethara's fjord detail).

## R105-2 — A CASE in the driver, keyed on the cell size, not a new global tuning

The correction is a **case** in the Stage D driver that triggers on small cells and adds detail there, and leaves the
large-cell sheets (Karas Guran named) exactly as the rollout treats them now — no over-carving of the sheets whose
cells are the size the pipeline was calibrated on (Ela Tarëm, LP, Kethara: 1.8–2.0 km). *(impl)* driver **v31**
(patcher `_s12_patchers/make_mountain_lem_v31.py`, a new script version; v30 untouched) with one flag, off = v30
bit-exact; on, the case applies only where the cell step is under a threshold set between Kal Torith's 0.73 km and the
large-cell sheets' ≥ 1.5 km (per tile, from the tile's own cell geometry — a large-cell sheet with the flag on is v30
bit-exact by construction). The integrator's reading of "add details … without overcarving", stated so the author can
object:
1. **the texture-preserving envelope fit (D30):** a range component whose fit to its envelope would need a scale under
   the 0.2 floor is fitted as two parts — the broad shape (a physical-km low-pass of the free relief) scaled to the
   envelope with no floor, the texture (the remainder) kept at the relative amplitude the calibrated sheets got
   (their fit scales 0.3–0.6), the composite's p99 solved onto the envelope so the soft ceiling has nothing to clip;
2. **the hill-kind peak margin floor (D31):** a bound region of the "hill and valley" or "rolling" kind whose ruled peak
   margin over its mean is under ~150 m (the least relief that reads as hill country at 1 km) is fitted, capped and
   ceilinged as if the margin were 150 m — the mean is kept exactly; the ruled band of R102-1 is widened only there and
   only on the small-cell sheets, and every widened region is reported;
3. **finer detail on the small cells (optional, decided on the window plates):** the model's own dissection at the
   1–3 km scales the small cells resolve is what part 1 restores; if the window plates still fall short of the
   calibrated sheets' fine band (2–6 km against Earth), the v28 mechanism (seeded erodibility variation at 4–16 km,
   `kvar`) is enabled on the case's tiles at the level that reaches it — no noise laid on the surface.
Window-proven on Kal Torith (a range window in the largest range system, the KT-1 window) against the v30 result and the
Ela Tarëm / Norway references, plus the null proofs (flag off = v30 bit-exact; flag on, a large-cell window = v30
bit-exact). Plates for the author in `Review/overlays and ai output/S12_small_cell_v31/`.

## R105-3 — The rollout order after this

Arisca-Ulthwain (running on v30 since 21:05; cells 2.4 × 0.98 km — a large-cell sheet) finishes as it is; its archive
top-up and registry refresh follow; **nothing launches after it** (the v30 sequence waiter was stopped at 21:2x).
Then, on driver v31 with the case: **Sironia, Maris**, and the large-cell sheets Alturasia, Karas Guran, Kal Ushar,
Polnaria in the R104-9 order (the case inactive on them by construction; the report shows the trigger's evidence per
tile). Kal Torith itself is NOT refit by this ruling — the author has not asked; ADQ-134/135 now carry "a Kal Torith
refit on v31 (~11.5 h, the group tile)" as their recommended option, on the author's word. D32 (the taper-bound fjord
strip; Sironia and Maris have no fjord regions) is not in this ruling — ADQ-136 stays open.

## Delivered (integrator's record, 2026-09-28 23:55 — audit F59)

Driver v31 built, null-proven and installed (patcher `_s12_patchers/make_mountain_lem_v31.py`; sha256 fc9ff4e8…f339). What
differs from the reading above: the literal two-part split sank valleys below the base, so the built fit keeps the texture's
positive half (`split=pos`) with a 4 km low-pass and the full texture amplitude (`rtex=1.0`); `kvar` was rejected (it
crumples), the finer detail comes from a lower channel-initiation area on the small cells (`acc=6` km²) — the pick for
Sironia and Maris is `--small-cell-case "split=pos;lo=4;rtex=1.0;acc=6"` (the range bands at 2–6 / 6–15 km reach 0.63 /
1.05 of Earth against Ela Tarëm's 0.58 / 0.65; the ceiling gate green; plates `S12_small_cell_v31/`). Part 2 (the hill
regions) is built as a headroom floor plus a "keep" fit and lifts KT-1 from flat to 47 m of relief, but the result is
HUMMOCKY, not dendritic — the real fix (the run uplift scaled to a widened margin, the lone cones' skirts excluded from the
region fit) is a model change proposed under ADQ-135 for every sheet's low-margin hill regions (KE-2, KT-1, UA-4). The
rollout resumed 2026-09-29 00:0x with Sironia on v31.

## What stays open

- ADQ-134…136 as amended above; ADQ-132, ADQ-133 (J1), ADQ-109 / D29, ADQ-102…105, 107, 108 as before.
