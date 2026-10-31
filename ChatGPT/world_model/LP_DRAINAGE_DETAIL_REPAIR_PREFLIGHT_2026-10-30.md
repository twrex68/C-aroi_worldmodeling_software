# LP drainage, seam-depth and lowland-detail repair — bounded proposal

**Status: APPROVED.** Author answered the explicit resource/preflight question: **“Approve amended limits and bounded plan”**. Cumulative limits are now 18,000 s, 1,200 path events, 40 GiB output and seven comparison plates; memory/four CPUs/free floor unchanged. Starting conservative use remains 8,000 s, 750 paths, 13 GiB and four plates. The new-work allocation is at most 7,200 s, all attempts counted. Implement and qualify the single candidate/pilot below without another permission request inside this scope.

Author direction, verbatim: “Proceed with fixing the drainage regressions and the seam-created depression, keeping the improved carving and accepted outlet. Prepare the bounded repair plan and flag any limits that need approval. compare downstream land carving to etopo, it is still showing as virtually featureless comparatively.”

## Evidence and scope

Preserve the accepted local carving/outlet array (`drainage_integrity_20261030_lone225_local_v7_lp`, SHA `cfae6f438fc2205a4bf3cea35632a38fd579846a574f50bfea88464f544b46b1`), all 153 erosion checkpoints and original v63 metadata. Reuse the completed 456-cell fit-floor correction (`downstream_review_20261030_fit_floor_lp_r3/fit_floor_20261030_v64_lp`, SHA `596a155923492525fd5051501875948abfd751e963997eab6d71a9631d69b686`). The failed-hydrology review terrain is retained, SHA `352257bd2b430e8cc414a6b03680b60a798a9a0577da030e09c6c3894d5702d3`. C35 source remains SHA `0de6ac955544b6fc5702b98d54f0a47f23febbca79b91fac584a1a21c863016f`.

Three related but distinct repairs/checks:

1. **Seam-created deepening.** Existing depression `[3734,3768]` has 311.840 m incoming closure and 839.680 m after seam, while its floor rises only 0.008 m. Its complete 52-cell final component contacts no prescribed water, valley or outlet; results agree in 48/96/128-cell contexts. Installed seam v13 `_new_basins` explicitly omits every output basin overlapping an input depression. Thus “no new basin” never tested whether an existing basin's exit was raised. Correct that operation/gate, preserving the pre-existing depression rather than filling it flat or arbitrarily breaching its original rim.
2. **Prescribed approaches.** Ten source dry-valley cells that previously reached unchanged water now terminate in closed basins requiring 113.326 or approximately 328.964 m QA conditioning. Two first regress in F; eight in interior outlet pass B. The complete paths are recorded per stage in `evidence/LP_R04_20261025/downstream_saved_route_trace_20261030/DIAGNOSIS.json`, and match independent full-sheet endpoints. Exact source-cell preservation alone is insufficient. Repair the operation bounds that divert their approaches; do not alter water features 1036/1023 or their physical levels.
3. **Lowland detail.** The author's visual concern is supported in the selected inland sample, but is not a blanket lack of relief across LP. Compare/repair eligible downstream terrain separately from the accepted mountain carving and prescribed Riftlands. No global amplitude multiplier, new mountain erosion run or protected-geography release is proposed.

## Matched ETOPO comparison completed for this preflight

Saved-model and cached NOAA ETOPO 2022 crops use the same physical extent, 2 km sampling, antialiasing, a 5 km land inset and 16 km frame inset. Values below use the installed `c1_dem_anchors_v1`/F5 instruments. The 6–15 km number is RMS height variation in that wavelength band, not summit height. These are detail samples, not complete-region acceptance tests. The 2–6 km band is resolution-limited and is not used to choose a repair.

| Sample / surface | 6–15 km RMS, m | 15–40 km RMS, m | Median 30 km local relief, m |
|---|---:|---:|---:|
| Inland shown in final plate, accepted input | 17.16 | 35.32 | 95.8 |
| Same inland, completed downstream | 17.40 | 35.26 | 127.3 |
| Same inland, F80 | 27.42 | 51.12 | 106.2 |
| Matched ETOPO Basin and Range | 61.76 | 115.09 | 871.6 |
| Smaller inland inset, downstream | 18.60 | 37.31 | 134.0 |
| Matched ETOPO Allegheny Plateau | 24.17 | 31.85 | 304.0 |
| Matched ETOPO Appalachian Valley and Ridge | 27.35 | 36.59 | 355.9 |
| Lone-225 context, downstream | 146.43 | 285.88 | 2,131.3 |
| Matched ETOPO Alps | 156.64 | 179.15 | 1,824.8 |
| Northern fjord detail, downstream | 223.02 | 258.25 | 2,150.7 |
| Matched ETOPO Norway | 104.35 | 107.47 | 1,416.2 |

The displayed inland crop `[3300,5300,3440,5440]` has 19,600 cells: 11,037 class-10 Riftlands and 8,563 class-12 plains; 10,787 cells carry source protection. No Stage D domain or glacial-touched cells occur there. The simple protection union leaves at most 8,813 eligible cells, before full pass/special-release accounting. F changes 8,793 cells, but 6–15 km relief rises only 17.16→17.40 m. Later interiors/integrity do not explain that weakness. Global F did execute three dissection scales and plains variety; the detail was not omitted because F never ran. Attribution among recipe, mask, broad transition, mean conservation and held restoration remains to be qualified. The mask count is deliberately a bound: special Riftlands releases must be evaluated through the actual producer before claiming exact eligibility.

At 6–15 km the displayed sample is 28.2% of Basin and Range and 63.5% of F80. But on the smaller matched inset it is 77.0% of Allegheny and 68.0% of Appalachian Valley and Ridge, with comparable 15–40 km band amplitude. Basin and Range alone therefore overstates the required amplitude change. The broad relief and its organization matter; adding generic roughness is not a justified solution. The lone's 6–15 km relief is already 93.5% of the Alpine sample; the fjord crop exceeds Norway in both bands. Neither finding proves realistic morphology or excuses regular forms.

Evidence is the `RESULT_JSON` entry in `evidence/LP_R04_20261025/_work_downstream_detail_preflight_20261030/comparison.log`. The read-only analysis script is `_scratch/downstream_detail_preflight_20261030.py`; source/reference/script hashes and all saved-stage metrics are embedded. One 5.976 s attempt stopped before publishing results because the Allegheny cache could not cover the original 314 km north–south frame. The retained failure was not waived: a separately named smaller inland inset fits that reference. The successful owner took 7.390 s, appending a distinctly labelled result to the preserved log. No image or terrain array was created. The existing four-plate limit remains respected.

## Reuse and implementation plan

**REUSE CHECK:** searched installed scripts by receiver preservation, input descent/spill, plain dissection/variety and existing basin repair; read seam v13 `_new_basins`/`repair_drainage`, plains v13 native masks/recipe/dissection/conservation sequence, interior v12/v13 `basin_outlets`, source support v15, the v39 runner and final raw-network survey. Existing final plate and `c1_dem_anchors_v1` supply the ETOPO compositor/sampling/metrics. Those assets are extended through parent-pinned patchers; no second pipeline, runner, framework or imported scratch implementation.

**A — qualify source-operation repairs before a replay.** Next seam version must detect operation-created increases in existing basin spill/closure, not just newly disjoint basin labels. Reuse its accepted-input receiver/spill support and existing repair path to keep the former spill accessible, constrained to cells the operation may change. Keep the original depression's geometry and natural closure; do not raise its floor to conceal a raised exit. Test complete affected basin and exit support, then widen until stable; the old 52-cell footprint alone is not the whole support. Hold the original accepted outlet at zero closure. Keep the 15% join gate and source floors; if these cannot coexist, stop with the conflict rather than relaxing either.

Next plains/interior versions must check and preserve actual downstream reachability from prescribed approaches during cutting/filling, including competing lower receivers, not only freeze their center cells or restore them afterward. Reuse E4 receiver calculations and the installed source support/checker line. Establish the pre-operation paths and receiving-water identities, bound proposed changes to avoid diverting them into unresolved sinks, and verify the saved output after each operation. Qualify against all initially connected prescribed valley/outlet cells on LP, not a hard-coded list of these ten. Include flat/gently descending/held-cell and multiple-water-body controls. A scientific change to notch level, lake datum or prescribed geography is a stop, not an automatic implementation choice.

**B — one downstream-detail pilot.** Instrument the existing F sequence at pre-relief, dissection, mean conservation and held restore to attribute the deficient detail; stratify source-protected Riftlands, eligible Riftlands, plains, margins and mountain/glacial ownership. Keep exact input/control geography. Use the existing district recipes and physical wavelengths; do not re-enable withdrawn erodibility bands. Correct a demonstrated mask/order/unit problem first. If the recipe itself needs tuning, test one explicit configuration on eligible downstream terrain, with all numeric settings and their basis frozen before that trial. Measure valley spacing, local relief and band relief beside F80 and more than one suitable ETOPO morphology; no automatic requirement to match Basin and Range's relief.

The first test must retain complete drainage and operation support. A cropped execution is permitted only after demonstrating it reproduces the current full-sheet baseline on the subject: F has global routing/noise normalization/means, so an arbitrary crop is not equivalent. If equivalent cropped execution cannot be established, use one full-context F execution with a narrowly bounded change domain; historical cost is 644 s. This is included in the budget. Show before/after/ETOPO with actual changed/eligible/held coverage. Keep accepted lone-225 carving and the accepted outlet invariant. No further terrain variant search; if this candidate lacks credible improvement, deliver the evidence and stop for visual disposition.

**C — one sequential downstream candidate, then independent checks.** Reuse the verified fit-floor artifact. Rebuild seam → E → F → interior A → integrity A → B → integrity B → B2 → spike → collapse → final integrity → QA through the next version of installed runner v39. Do not reuse an old output merely because its filename matches when its input signature changed. Fresh tracked outputs, COMPLETE only after saved readback, source/code/command hashes and cumulative owner accounting throughout. The detail pilot may enter the candidate only if its declared invariants and morphology checks pass; full visual acceptance remains the author's. At most one corrected retry is reserved for a diagnosed failure of this same candidate; no second carving concept or resumed Stage D compute.

**D — deliver at most three review plates:** (1) complete seam basin/exit and accepted outlet with before/after support, (2) prescribed approach paths and receiving-water context for all ten flagged cells, (3) eligible downstream detail versus retained baseline and matched ETOPO. Each has locator, scale, legend, coverage and one review question. Separate actual raw connectivity from conditioned QA. Retain the wider 0.6348% unresolved-basin screen and unresolved inherited routes unless this scope demonstrably changes them; no full-network certification by implication.

## Acceptance and stop gates

### Implementation qualification, 31 October

Route support uses the installed physical-metric E4 steepest receiver. For each prescribed dry valley/outlet already reaching selected water, retain its incoming path and the eight-neighbor stencil of every path cell, including the terminal. Each D8 choice depends only on these nine heights, unchanged metric and tie order. Excluding this dependency union from each operation therefore preserves the exact path; it does not impose a new channel width, depth, relief or datum. LP's incoming qualification has 349 connected approaches and 788 dependency cells. Source support v16 supplies the bound; F14/interiors14/integrity9 opt into it before operations, and independent checker v3 derives the dependency and tests actual receiving-water identity again. Unconnected inherited approaches remain reported, not silently certified.

Seam v15 compares incoming/output epsilon-filled spill elevations and closure depths. An existing basin qualifies only when incoming closure, spill rise and closure increase all exceed the inherited 0.5 m screen. Reuse the current basin-component/receiver support and existing smoothstep restoration ring, restoring only mutable operation-changed cells toward their original heights; frozen heights and source minima remain fixed. This restores access to the original spill instead of filling an old basin or cutting a new arbitrary outlet. v14's overly broad test also flagged removed depressions; that retained failed qualification motivated v15's closure-increase condition. Default repair arithmetic reconstructs v13 exactly. Independent wider contexts remain required because local seeds can truncate support.

Full seam qualification completed in a 401.081 s owner, all processes stopped, 1.063 GB output and 8.627 GB peak reported job memory. Producer and independent saved readback pass: no new qualifying basin, no existing spill regression, no receiving-water regression among 349 approaches; accepted outlet closure zero. Island/range extreme-join shares 14.85%/12.09%, within the unchanged 15% gate. The seam is reusable with its COMPLETE/provenance, not terrain visual acceptance.

F15 adds optional observational sample copies at recipe base, variety, pre-relief, each dissection scale, mean conservation, held restoration and final output. All existing arithmetic is unchanged and the reverse patch reconstructs F14 exactly. Runner v41 binds the inline sample specification in the command signature. Full-context E/F baseline stops after independently verified F; the single changed-detail pilot is still unrun. Current frozen baseline retry profile is `evidence/LP_R04_20261025/downstream_detail_baseline_20261031_r2.contract.json`. The first owner stopped in 6.5 s before any producer because selector metadata digests were accidentally included in the file-only freeze map; the retry removes only those known non-file keys, preserving all file hashes and the retained failure.

Conservative charge before that owner is 8,600 s / 850 paths. Inventory `downstream_repair_inventory_20261031.json` observes 67 retained new paths plus the seam COMPLETE temporary event from the 750-path baseline, with reserve to 850. Three hundred remaining path events are reserved, fitting 1,200. Free disk 624.8 GB; new output approximately 1.064 GB plus prior 13 GiB charge. All new-work time still counts within 7,200 s.

- Default/off paths match parent producers; real-input null cases and multiple-feature/held-boundary cases pass. Qualify the checker against the retained failures before spending on terrain.
- All ten demonstrated regressions reach their original prescribed receiving-water systems again, and no initially connected prescribed approach becomes disconnected. Verify on whole-sheet raw receivers; a crop edge, filled QA route or unchanged source-cell height is not success.
- Seam-created extra closure is removed without flattening the original basin, reopening source geography or blocking the accepted outlet. Independent broad-context spill checks agree; join gate remains ≤15%.
- Original source water, physical surface/bed/depth, islands, banks, shaped passes, minimum heights and accepted carving/outlet are preserved under their effective operation contracts. No nonfinite heights, planetary cap violation or renewed dry-land undershoot.
- Detail pilot genuinely increases appropriate valley/ridge organization on eligible land without new geometric banding, artificial pits, prohibited mask release or drainage regression. Band amplitude alone is insufficient. A required change to an authored relief/mean/protection rule needs explicit disposition before use.
- Stop on an unbounded affected component, extra variant, changed source semantics, resource limit, missing provenance, host recovery uncertainty, or conflict between these requirements. No downstream/global/final release, P3 authored fjord branch rollout, marine work, GIS conversion or remote publication.

## Measured cost, requested limits and recovery

Prior successful producer times in seconds: seam 330, E 78, F 644, A 99, integrity A 138, B 56, integrity B 119, B2 53, spike 31, collapse 37, final integrity 119, QA 642. Sum **2,346 s (39.1 min)**; with repeated saved-output/hash checks, reserve **2,700 s** per full downstream pass. Existing fit-floor 15 s and all original erosion are reused. Author-facing implementation/review time is additional and unmeasured.

**Requested amendment, keeping one cumulative ledger:**

| Resource | Existing cap | Proposed cap | Added allowance / basis |
|---|---:|---:|---|
| Aggregate compute/owner time | 10,800 s | **18,000 s (5 h)** | +7,200 s: two passes at 2,700 s, up to 900 s detail pilot, 900 s qualification/final checks/failures |
| Created path events | 750 | **1,200** | +450: versions/patchers/contracts 50; pilot/check evidence 60; two stage-pass output/provenance/temp/check groups 260; plates 8; accounting/docs 12; reserve 60 |
| New active output, cumulative | 24 GiB | **40 GiB** | +16 GiB; retain prior approximately 12.22 GB plus two fresh downstream passes and diagnostics |
| Author comparison plates, cumulative | 4 | **7** | Three additional focused plates above; failed layout attempts still count as files/compute |
| Owned memory / CPUs | 32 GiB / 4 | **unchanged** | Sequential owners, no fan-out |
| Minimum free disk | 64 GiB | **unchanged** | Last measured approximately 626 GB free; recheck at every launch |

Preparation retains the previous charge and consumes its remaining path allowance: conservative **8,000 s and 750 path events**, including both comparison attempts and this preflight. The previous 13 GiB output charge remains sufficient. These are consumption updates, not clock resets or a claim that the resource amendment is approved. Exact producer file manifests must fit the 450-event plan before release; any further cap change requires approval first. No duplicate or active job exists.

The 7,200-second new-work allocation is separately bounded even though unused old compute allowance also exists; do not quietly treat that as permission for more variants. All retries, qualification, failed launches, rendering and readback count. If the premise is wrong, at most two new downstream review passes plus a pilot are spent; the accepted carving/source/checkpoints remain reusable. Preserve every failed attempt and never overwrite an earlier candidate. Existing owner v3/tracker v4/completion v5 supply containment, provenance and verified stage reuse. On host interruption, require stopped-owner reconciliation and frozen command/input/environment revalidation; no unknown-failure relabelling or time reset.

**Approval requested:** raise the four caps above and execute this single bounded repair/detail cycle under those gates. Direction is already authorized. Operating Law §3-G4 requires the written preflight for this >15-file cycle, and §8 explicitly requires approval for changing an author-set limit. No automatic approval review rejected an action.

Wall-clock spent: preparation and source review following the 23:42 MDT closure; exact start not captured.
Compute and disk consumed: two saved-data owners 13.365 s plus small inspection/analysis overhead, conservatively cumulative 8,000 s; no new terrain arrays.
Files added: ten conservatively charged preparation paths including failed/success owner records, retained log, analysis and this plan; cumulative 750/750, no additional plates.
Product value: measured the missing inland detail, identified the seam gate omission and staged a single source-preserving repair plan with explicit resource decisions.
