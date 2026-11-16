# rd15 request-datum test under the comparator decision, 15 November 2026

Advisory work by Claude. Serves S1. Follows [the er14 bound-source diagnosis](2026-11-15_er14_bound_source_diagnosis.md). Evidence-only: no production code, manifest, control, limit, range, shared ledger or commit.

## Author decision recorded

Question: "Make error against the original request a reported comparator instead of an acceptance gate on this fixture?" Author: "Yes, comparator".

Read as applying to the frozen 177,317-cell fixture only. Controls, drainage, physical limits, the drop law, seed, targets and the four morphology ranges are unchanged. The integrator should enter this decision in AGENTS.md; I have not.

## Result

**No candidate passes all gates. The best one fails one range by 1.4 percent.**

| Final field | Median slope (1.085 to 3.507) | Slope p90 (3.066 to 9.332) | 1 km relief (18.785 to 54) | Hurst (0.421 to 0.730) | Fails |
|---|---:|---:|---:|---:|---|
| Existing v147 (cg14) | 0.190 | 4.560 | 14.71 | 0.350 | three |
| hg14 `probe_r1`, re-scored | 1.451 | 3.173 | **18.519** | 0.462 | relief, by 0.266 m |
| rd15 new variant | **4.900** | **12.886** | 20.905 | **0.015** | three |

Both hg14 and rd15 keep all 34,273 controls exactly, drain every cell by strict raw descent in both stages, stay inside the tapered adjustment and cut limits, have no final raises and keep every witness drop. An independent readback (no `drainage_contracts`, no producer) confirms controls, drainage, scalar limits, metrics and comparators for both.

Status: experimental scripts, tested and read back. No scientific validation, no author acceptance of terrain, nothing adopted.

## 1. hg14 re-scored

hg14 `probe_r1` already mapped the request into drainage headroom on this fixture and was refused only on the original errors. With those as comparators it passes every gate except relief.

Comparators, reported only: initial SSE 39.02 M against 21.97 M; initial maximum 66.172 m, equal to the old cap; final SSE 20.06 M against 3.59 M; final maximum 46.72 m against 16.56 m. Mean final height is 11.83 m above the baseline on measured cells. Straight-run p99 is 0.500 km, maximum 3.597 km.

## 2. The one new run, and why it failed

Rule fixed in `RUNBOOK.md` before running: hg14's mapping with the error box and the error-cap rejection removed, floor and ceiling taken in the physical box only. No tunable parameter. One run.

It is worse than hg14. The cause is my choice of ceiling: the physical upper limit closed on the floor's own tree. That tree is one arbitrary member of a nearly flat family, and closing the upper limit on it pinches most cells. The guidance band has a median width of 0.90 m and a mean of 13.71 m on measured cells, so the mapped request is close to two-valued. The result is cell-scale spikes: initial median slope 8.03 degrees, Hurst -0.04.

hg14 took its ceiling from the prior ceiling-guided witness, which does not pinch. So the removal of the error box was not tested cleanly; the ceiling witness changed too. That was my design error. Under the runbook I ran no second rule.

What the run does show: relief above the range minimum (20.9 m) is reachable inside the unchanged limits with complete drainage. It does not show that it is reachable with acceptable structure.

## 3. Correction to the earlier diagnosis

I wrote that the Hurst failure is a property of the carve request, independent of drainage. hg14 contradicts the second half: its carve request measures 0.404, outside the range, and its final field 0.462, inside. The carve request does lose Hurst, but the projection onto a drainable band can restore it. Hurst is not an independent blocker.

## 4. Why relief is short

- The adjustment limit is plus or minus 30.13 m about the baseline, a 60.26 m band. The relief target is 30.13 m.
- The collar is fixed at the baseline, and the lowest inner collar cell is the sill. The half of the band below the baseline cannot drain. Only about 30 m above it is usable.
- hg14 maps the 60 m request band into that usable band. Initial relief is 15.02 m, half of the requested 29.91 m. Carving raises it to 18.52 m. The range minimum is 18.78 m.
- The same mechanism is visible on the real frame: attempt 19 recorded a mean initial displacement of +19.375 m, and attempt 20 still had +3.565 m.

So the remaining shortfall is not a routing or fitting defect. It is the ratio of the usable band to the relief target, set by where the fixed boundary sits relative to the terrain.

## 5. Continuation

I stopped here: one predeclared run, failed for a diagnosed reason, no second variant.

There are two different ways forward, and they are not equivalent.

**A. Keep the boundary as it is and use the upper band better.** Smallest test: the hg14 mapping exactly as retained, changing only the error box to the physical box and keeping its ceiling witness. That is the clean version of what I intended. It may or may not gain 0.27 m. If it does not, the next lever is the compression itself, which starts to become amplitude tuning.

**B. Decide what the fixed boundary height means.** The generation record marks the collar `context_boundary_is_authored_geography: false`. It is fixed at the coarse height, which is an area mean. In real dissected plains the valleys that leave a district sit below the mean, and the interfluves above it. Fixing every exit at the mean forces all relief upward, which is the measured upward bias. Letting declared exit cells sit below the coarse mean by a bounded amount would return the lower half of the band. This changes a control convention, so it is the author's decision and needs a concrete overlap statement before any test: which cells, how far, and what it does to the neighbouring tile join.

I recommend deciding B before spending more on A. A can at best scrape past one range on this fixture; B addresses the cause that also appears on the real frame. The single authored anchor at 308.086 m is not affected by either.

## Resources and evidence

| Job | Expected | Actual | Outcome |
|---|---:|---:|---|
| `probe_r1` | 60 s | 20.80 s | passed (completed its checks; the candidate fails morphology) |
| `verify_r1` | 30 s | 4.37 s | passed |

25.17 owned test seconds and 13,612,454 bytes. **Not in the shared ledger.** No failed or pre-owner launch. No full suite, since no tested source changed. The hg14 generic transfer cases were not rerun for the new variant, so its portability is not claimed.

`ChatGPT/world_model/evidence/rd15/`: `RUNBOOK.md`, `prototype.py`, `probe.py`, `verify.py`, `run_job.ps1`; `probe_r1/out/REPORT.json`, `FIELDS.npz`, `GUIDANCE.npz`; `verify_r1/out/VERIFY.json`; two owner receipts. Untracked; nothing committed or pushed.

## 6. Option B overlap measurement (added after the author chose B)

Read-only. Two more owner jobs, no terrain generated, no control changed. Method: plain zero-drop priority flood of the retained original requests, which is optimistic because it ignores the minimum-grade drops.

**Lowering collar exit cells does nothing by itself.**

| Boundary treatment | Cells lowered | Final request ponded (share of measured cells) | Initial request ponded |
|---|---:|---:|---:|
| Collar as it is | 0 | 50.65 percent | 54.31 percent |
| Whole south and east collar strips lower by 5.25 m | 17,577, all 857 ports | 50.40 percent | 54.20 percent |
| Same, lower by 16.57 m (the cut limit) | 17,577, all 857 ports | 50.40 percent | 54.20 percent |
| Corridors at the 19 places the request reaches the collar below baseline | 1,113, 53 ports | 50.41 percent | 54.26 percent |
| No barrier at all: collar and the 1 km taper zone both free outlets | n/a | 4.54 percent | 26.42 percent |

- The dam is not the collar. It is the 1 km taper zone inside it, about 20 cells wide and 30,636 editable cells, where the request is tapered back to the baseline. The request arrives at the collar at most 0.32 m below the baseline, so there is nothing for a lowered collar to receive.
- With no barrier, the final request ponds on only 4.5 percent of measured cells. So about 46 of the 50.65 percentage points are caused by the rim at baseline height, and 4.5 are closed basins of the request itself.
- The initial request is different: 26.4 percent of it is closed basins regardless of any boundary, mean depth 4.8 m. That is a property of the noise field and no boundary rule removes it.
- The authored anchor at (192, 141) is in none of the lowered cells.

**What B would really require.** Not a few lowered exit cells, but requested valleys that keep their depth across both the taper zone and the collar, about 41 cells or 2 km, and reach the outer edge below the coarse height. At full depth that is up to 16.57 m below the coarse height at each exit on the outer edge. A neighbouring tile would have to carry the same exit heights. I have not designed which valleys or how many; that is a larger change than I described when I recommended B, and it touches the join on every side that has exits.

**Revised recommendation.** I recommended B first. The measurement does not support B in the simple form I offered. hg14 is 0.27 m short on one range with no control change at all, so the clean version of test A (hg14's mapping, physical box, hg14's own ceiling witness) is now the cheaper and better-founded next step. B in its real form, valleys continuing through the tile edge, remains the physically correct long-term answer for the upward bias and belongs with the tile-mechanics work in the handoff sequence, not with this fixture repair.

Jobs: `overlap_r1` 9.64 s, `intrinsic_r1` 4.59 s. rd15 total is now 39.40 owned test seconds and 13,634,000 bytes approximately (see folder); bs14 plus rd15 is 612.78 seconds. Not in the shared ledger.
