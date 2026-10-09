# Author rulings — 2026-09-22 (R62)

Recorded by the integrator (S10). Chain: R51 → … → R61 → **R62**.

> *"release gate proceed"*

## R62-1 — GATE A RELEASED: the R47 ocean-solve hold is lifted

The hold R47-5 placed on the ocean solve (*"re point the chain, do not run
yet"*) is **released by the author**, on the repair package presented at
R61: F03/F10/D13 (bed v7, gate 10 signed at R56), F01 + F01-ORIENT, F02, F08,
D01 + F09 (winds v3), D03/D04, and the greenhouse locked at 1.05 (R55).

**What is authorized:** plan step 6 — the **(a) friction-sensitivity** solve
of R51-4, on the repaired port. **What is not:** nothing downstream of it is
released by this ruling; the thermal chain (step 7) and the ridge experiment
(step 8) are separate steps.

## R62-2 — Three pre-run corrections, made before anything executes

Checking the run path before executing found three things that would have
produced a result the audit specifically warned against:

1. **F01's second half was never done.** Audit F01: the port *"reports the
   global range of ψ, but drops the old residual diagnostic and does not
   implement named ACC/gyre sections."* A ψ range is not a result. Port v5
   adds: solve residual and finiteness, per-island constraint residuals, a
   **physically defined ACC section** at the southern gate R47 located near
   339°E, and **gyre transports as Δψ along zonal ocean segments** by band.
2. **D03's physics mask was built but not consumed.** The solver still
   thresholded the dilated stitch. Not consuming it would repeat the F02
   failure one more time. v5 takes its wet/dry test from `f_dry + f_lake`.
3. **The report metadata was four generations stale** — "bed v5", "zonal
   wind broadcast", "contracts loaded (not applied)", and the legacy numbers
   recorded as a benchmark. Rewritten.

**Discipline for the experiment (the handoff's warning):** one corrected
BASELINE with every repair in, then **friction varied alone**. The mask is part
of the baseline, not a lever being tested.
