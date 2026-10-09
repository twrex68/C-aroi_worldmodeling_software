# Topography audit and diagnosis

Prepared 3 October 2026. This reviews the latest medium update in the context of the S12 land build, its earlier failures, the author's rulings and the existing reference collection. ArcGIS translation is outside scope.

## Finding

The project has a capable terrain pipeline, a substantial provenance record and many useful local repairs. Its disappointing outcomes are primarily an **architecture and verification problem**: terrain structure, height fitting, surface processes and drainage repair make competing changes in sequence, while the acceptance checks do not consistently test the final physical surface or the intended landscape character.

The latest work is still trying to recover natural structure from a constrained initial surface using erosion, then recover the specified heights through fitting, then recover drainage through repeated filling and cutting. Each operation can remove what the previous one established. More iterations or finer noise alone will not settle that conflict.

The user's proposed extra height and artistic input are appropriate. They should enter before carving as a designed landform scaffold and a bounded allowance for erosion. They should not become another global uplift followed by clipping, or a decorative pass over a defective river network.

## Evidence and limits

Evidence types in this report:

- **Measured:** independently recomputed from saved arrays with the audit's NumPy scripts.
- **Recorded:** extracted from production JSON reports, author rulings or the historical audit; not independently rerun.
- **Source-confirmed:** directly visible in snapshotted implementation.
- **Inference / proposed test:** a causal explanation supported by those observations but requiring a controlled experiment.

The inventory contains 34,271 files, with the audit folder and the GIS pilot excluded. The package snapshots 41 selected source/governing files and extracts 112 JSON reports. All twelve F80/F81 candidate surfaces were located and inspected for shape and sampled values; their integrity reports were reviewed. Full-array, row-chunked measurements cover the Ela Tarëm baseline and saved medium stages. Four equal-footprint diagnostic plates, a locator, selected existing review plates, and three author reference images were visually inspected. This is a broad project audit with a deep audit of the most recent pilot, not a claim that every script, pixel or reference image was exhaustively inspected.

No landscape evolution was rerun. There was no independent whole-world flood solve, final lake water-balance solve, or new software benchmark. The report distinguishes these missing proofs from observed failures. One exceptionally long reference-image pathname failed ordinary inventory stat; it is recorded as an inventory limitation, not missing terrain data. The source and input hashes make the analysis reproducible despite concurrent project activity. See [evidence guide](EVIDENCE_GUIDE.md).

## 1. Which work is actually current?

The existing root audit's F123 rejects the two ET medium pilots `20261003_m1` and `20261003_m2`. The second is primarily a fit/guard correction using the first's grown tiles, not an independent new erosion experiment. These are the latest complete medium surfaces measured here.

**Late reconciliation: F124 landed during this audit.** The integrator withdrew the erodibility bands after two-window tests, installed chain v3 on driver v41 with the bands disabled, and launched ET `20261003_m3`. Its final surface was not present at the late snapshot. Chain v3 moves spike/collapse after interiors B2 but still before final integrity. Its source retains directory-exists skipping, return-code success, pre-integrity-height/report pairing, and the old fjord review renderer. The related findings below therefore remain applicable. Do not rerun the already completed band experiment or launch a duplicate m3. [Captured F124](evidence/F124_late_update.md), [late snapshot](evidence/late_status_snapshot.json).

The F80/F81 baseline surface pointers are:

| Sheet | Integrity generation suffix |
|---|---|
| Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Torith | `20261001_c2_<slug>` |
| Karas Guran, Kethara | `20261001_r2_<slug>` |
| Kal Ushar, Maris | `20261001_c1_<slug>` |
| Sironia | `20260929_r1_sironia` |
| Polnaria | `20260929_v1_polnaria` |
| Farhold group | `20261001_v2_farhold_group` |

Each is under `v3_new_world/modeling/intermediates/rf1/drainage_integrity_<suffix>/<slug>_elev_integrity.npy`. These are preserved candidate baselines, not a declaration that all current author requirements are satisfied. Exact paths are in [baseline_candidates.json](evidence/baseline_candidates.json).

The governing sequence is **medium repair → selected fjords opened → terrain-derived rivers → bathymetry → GIS-standard conversion → final layers/tuning**. The later combined climate pass follows R121, including the deferred wind work and subsequent L8 updates. Do not follow the older bathymetry-first order from R114. R125 governs district extent/profile; it does not authorize a repeated valley pattern. R124's accepted interior extent takes precedence over proposals to redesign that extent.

## 2. The latest height loss is real

Independent measurements on ET's same class-4 range mask (1,415,335 cells; unweighted cell means):

| Saved stage | Mean elevation, m | Interpretation |
|---|---:|---|
| Baseline Stage D | 2,379.82 | Reference for a like-stage comparison |
| m2 raw Stage D | 5,327.91 | Internal grown surface, not a candidate |
| m2 fitted Stage D | 2,061.05 | 13.39% below baseline D |
| m2 after glacial | 2,049.09 | Further lowering |
| m2 interiors A | 2,112.69 | Later floor repair restores some height |
| m2 final | 2,109.01 | Still 10.80% below baseline final |
| Baseline final | 2,364.42 | Final-to-final comparator |

The raw range maximum is 28,039 m. Fitting removes as much as 22,377 m at a land cell, yet the final range maximum remains approximately 5,662 m, almost identical to baseline. A retained highest summit is therefore poor evidence that range mass, valley relief or the middle of the elevation distribution has survived.

Across all ET land cells, final-to-final mean absolute change is 157.91 m; 3,470,058 cells, about 20.96% of land, change by more than 100 m. Some broad changes are intended by the new districts/interiors, so this is **not** a blanket defect count. It does establish that this is a substantial terrain change requiring more than a few summit checks. Nonland elevations are exactly unchanged in these comparisons, which supports the recorded finding that the apparent new sea streaks were not new ocean elevation changes.

Evidence: [exact class statistics](evidence/et_exact_class_statistics.json), [stage deltas](evidence/et_exact_stage_deltas.json), [input hashes](evidence/measured_input_hashes.json). These measurements do not isolate the effect of one parameter; old/new district and other changes are confounded.

### A1 — erosion and fitting are working against each other. High priority.

The driver already implements transient raise-then-carve uplands, followed by mean/peak/envelope fits and later texture restoration. The v38 texture fit takes the fitted low-pass surface and restores normalized high-frequency structure from the raw surface. Its local amplitude ratio cannot guarantee crest constraints, drainage topology, a monotone thalweg or the desired mean elevation. v40 then protects lones/passes and clamps excess heights. This explains why a height cap can turn green while the terrain still fails visually or hydrologically.

Source: `l3_mountain_lem_v41.py`, `texture_preserving_fit`, lines 1091 onward, and its late application around 4040; v40 guard and F123. **Recommendation:** define final crest/floor/profile constraints first; bound the amount and location of erosional overshoot; solve modest grading within those constraints. See the recovery plan's explicit build-above method.

### A2 — the erodibility change has a mean bias, but normalizing it is not a full cure. High priority.

For zero-mean unit Gaussian noise η, `E[exp(0.9 η)] = exp(0.9²/2) ≈ 1.499`. The implemented noise is spatially correlated/clipped, so the exact mean must be measured on its actual domain. An independent million-sample clipped arithmetic probe gives 1.473, median 0.999. Thus “median multiplier one” does not mean unchanged mean erosion forcing.

v41 lines 2531–2536 divides the multiplier by the arithmetic mean over the current growth mask. That is a sensible experiment, not proof of height recovery. Erosion depends on spatial correlations among K, contributing area and slope; in a stream-power approximation `E = K A^m S^n`. Preserving mean K does not preserve mean E. The unweighted mean also changes when the processing domain changes, coupling otherwise unrelated cells. Window-normalized and full-sheet-normalized experiments can therefore differ before the erosion solver even runs.

**Late corroboration:** F124's controlled eastern-belt window records range means of 2,833 m without bands, 2,352 m with bands, and 2,621 m with normalized bands. Normalization restored mean K to one but not the terrain. Its visual review rejected the elongated smooth ridges and withdrew the bands. These are recorded production experiments, not independently rerun by this audit.

**Recommendation:** retain the band withdrawal; use the completed experiment as evidence. If geological variation is revisited later, report area-weighted K, incision and deposition by fixed process unit and freeze the same field for calibration and production. Treat the present 13% whole-sheet height loss as a measured combined effect, not an exact attribution to this one mechanism. [Arithmetic proof](evidence/erodibility_arithmetic_probe.json).

## 3. Artificial carving originates upstream

![Fjord district stage comparison](figures/01_fjord_stages.png)

The ET southeast district gains repeated, closely spaced grooves at Stage D. Later glacial and outlet stages preserve much of this pattern. The comparison uses the same 480 km physical footprint and 2 km sampling for each panel; Norway is shown for branching and valley organization, not as a requirement to copy its absolute heights. The future R117 sea-opening pass has not yet been completed here: absence of the final fjord inundation is expected at this phase, while the combed upland skeleton is already a present design problem.

### A3 — a restricted starting scaffold limits what erosion can invent. High priority.

The source builds fjord relief using coast/distance-based broad uplift and fast/slow scales, and grows connected mountain/rough-country domains with held surrounds. Erosion preferentially follows those slopes and available exits. A smooth band or dome with distributed edge exits naturally offers many similar downhill paths. D8 routing and spatial anisotropy can reinforce them. More time can deepen this organization rather than replace it with an irregular hierarchy of large trunk valleys, unequal tributaries, hanging valleys and quiet interfluves.

The historical audit already distinguishes D40 (rectangular family-field imprints), D41 (routing/deposition fans) and D42 (domain/corridor structure). The C23 warped/blended family fields address one source of tiling; they do not remove every cause of combs. The v39 local erodibility bands are oriented using a structure tensor of the starting relief. If that relief already contains the wrong organizing lines, “local geological variation” can inherit them. The along/across correlation scales and orientation bins are also deliberate directional biases, not neutral randomness.

**Inference to test:** the combined uplift shape, held boundaries and outlet allocation are more important to the remaining district comb than routing choice alone. F124 now reports that all three band settings preserve the straight parallel fjord valleys in another ET district window, supporting an upstream-regime cause. Run a scaffold-only ablation with the same erosion parameters. Keep R125's approved longitudinal base profile, but design a varied valley graph within it.

### A4 — replacing D8 alone cannot create organic valleys. High priority.

D8 restricts each cell to one of eight receivers and can cause angular direction peaks. D-infinity or multiple-flow methods are useful controls, especially for hillslope convergence. They cannot independently choose beautiful catchment proportions, geological bends, asymmetric valley sides, lake placement or a convincing main stem. The earlier routing experiments reportedly changed less than hoped; this is consistent with the structure already being constrained upstream.

The glacial producer follows a routed trunk network and applies area-based widths/depths and nearest-trunk cross-sections. It is a parameterized glacial landform treatment, not a full ice-flow simulation. If given a comb network it can turn it into U-shaped combs. Preserve that efficient stylization, but supply a better glacial network and longitudinal profile.

**Recommendation:** editable continuous valley centerlines + a drainage graph + process-specific cross-sections, rasterized with subcell coverage and then refined by a compatible process solver. Separate hillslope routing, channel topology and river rendering. Validate each representation and their connections. [TauDEM D-infinity](https://hydrology.usu.edu/taudem/taudem5/help/DInfinityFlowDirections.html) describes flow partitioning; it is not an artistic valley-design system.

## 4. Drainage success is being overstated by local gates

### A5 — large residual basins remain after “outlets complete.” Critical to promotion.

For m2, the final integrity report lists an unresolved class-4 basin centered at `(2201,4241)`, area 4,934.2 km², maximum fill depth 1,598.4 m. Its top-40 list contains at least sixteen unresolved components larger than 1,000 km². These are reported depression components, not necessarily whole catchments. Not all sixteen are mountain basins under the authored definition; the first is explicitly class 4 at its representative point and requires full-boundary classification. The current evidence does not support an all-outlets-complete conclusion.

`l3_mountain_interiors_v11.py:1524` defines completion from its own `unoutleted` list. The subsequent integrity pass can reveal a different basin set. Chain v2 also deliberately supplies B/B2 with pre-integrity heights while using the preceding integrity output as the basin report. That dual-surface design may preserve unconditioned terrain intentionally, but it needs explicit surface identities and a proof that reported components/outlets remain valid on the surface being edited. It cannot be assumed from filenames.

**Recommendation:** after the last elevation edit, independently recompute a complete depression inventory on that exact surface. Identify mountain membership from the complete basin footprint, distinguish cells from catchments, and track exemptions by basin ID and continent. A local stage flag must not substitute for this final check.

### A6 — correction cuts are becoming larger and more numerous. High priority.

| ET integrity result | Cells cut >150 m, independently counted | Largest listed connected >150 m cut, km³ | Unresolved land share, recorded |
|---|---:|---:|---:|
| Baseline c2 | 2,450 | 24.972 | 0.3535% |
| m1 | 14,265 | 168.445 | 0.3873% |
| m2 | 13,996 | 168.445 | 0.3605% |

The deep-cut count rises 5.71× in m2 and the largest listed deep-cut component rises 6.75×, while unresolved land share does not materially improve over baseline. This is the final integrity pass alone, not the total incision across all earlier passes. Its total reported cut volume includes broad shallow corrections and must not be confused with the listed deep-gorge component volume.

Source: [integrity comparison](evidence/et_integrity_comparison.json). Integrity v5 describes a **one flood-path cell** notch, with a generic 150 m cap and a separate 800 m mountain cap per application. Interiors have separate valley/fill/col logic; bounding only the col notch does not bound all side cuts, and successive stages need a cumulative budget. A routing repair can therefore produce an implausible slot while honoring its local cap.

**Recommendation:** for a large defect, select among a designed outlet valley, a depositional basin adjustment, or an explicitly sanctioned endorheic lake after feasibility review. Constrain length, profile, excavation volume, bank width and total change against one fixed baseline. Do not repeatedly ratchet an arbitrary flood path down until a Boolean turns green.

### A7 — sanctioning and routing conceal distinctions that matter. High priority.

Integrity v5 line 380 classifies a residual connected component as sanctioned if it overlaps any existing sanctioned-basin cell. Partial overlap is not proof that the entire component is a legitimate endorheic basin. Its `worst` report is truncated to forty components; it is unsuitable as the sole inventory for a universal requirement.

The current chain passes `--keep-endorheic 1` per sheet (Alturasia differs), but R117 requires the quota at the **continent** level. LP spans more than one continent; other sheets/exemptions also need explicit mapping. An older L8 terminal destination is not sufficient authority to sanction every new terrain depression.

Routing QA v4 operates on a flood-conditioned routing surface and accumulates signed P−AET runoff. The historical 365.25-versus-620-day error was corrected; negative runoff and missing explicit lake storage/evaporation accounting remain separate concerns. Do not “fix” conservation by casually clipping all local negative values or by dividing discharge using 620 local 28-hour days: the year is 620 **Earth** days, 53,568,000 seconds.

**Recommendation:** retain separate bed elevation, water-surface elevation and routing potential fields; quantify every artificial conditioning increment. Route runoff with a declared nonnegative yield/storage interpretation and a lake balance. Prove physical outlets, water levels and flow continuity rather than only successful accumulation on a filled DEM.

### Baseline coverage beyond Ela Tarëm

The existing final integrity reports show that drainage problems are not unique to the new pilot:

| Sheet | Recorded unresolved land % | Unresolved >1,000 km² among top forty | Red ancestor Stage-D gates in recorded chain |
|---|---:|---:|---|
| ET | 0.3535 | 23 | None |
| LP | 0.3288 | 23 | None |
| Arisca-Ulthwain | 0.5149 | 28 | Pass proof |
| Alturasia | 1.7247 | 38 | Pass proof; lone shape |
| Kal Torith | 1.0510 | 25 | Pass proof |
| Karas Guran | 0.2173 | 15 | None |
| Kethara | 0.3914 | 12 | None |
| Kal Ushar | 1.1700 | 21 | None |
| Maris | 0.9888 | 9 | Pass proof; lone shape |
| Sironia | 0.1962 | 3 | Pass proof |
| Polnaria | 0.0944 | 4 | Pass proof |
| Farhold | 0.0026 | 0 | Not extracted in this table |

These are **recorded** results, not new whole-sheet flood calculations. The counts are lower bounds from truncated reports, include nonmountain components, and do not independently establish violations of each later ruling. Ancestor Stage-D gates are historical and may precede downstream changes or changed requirements. They demonstrate why old “all green” summaries cannot be used as current final acceptance. Full evidence: [all-sheet reports](evidence/all_sheet_report_summary.json).

An additional contract gap: Karas Guran's frozen Stage-F arguments request one super river, and its report records one constructed candidate, whereas R97 requires at least two. Natural rivers may exist elsewhere; the present report does not prove the required two. Count successful final connected systems, not requested candidates or skipped mouths, after the ordered terrain-derived rerouting.

## 5. References are present but incompletely operationalized

### A8 — reference coverage and scale are insufficient. High priority.

The active ETOPO cache has sixteen named windows. It includes Norway, Alps, central Andes, Himalayan front, Tibetan interior, Ethiopian rift, Iceland, volcanic islands and several American plateau/coast analogues. It lacks dedicated windows named for the Rockies, Serengeti, Kilimanjaro, Greenland, Pacific Northwest and Great Lakes. This is a statement about the active numerical cache, not a claim that those subjects are absent from the image collection.

The cache is **ETOPO 2022 30 arc-second surface data**, although ETOPO also offers 15 arc-second and bedrock products. Half-kilometre resampling does not add information to a roughly 0.93 km north–south Earth sample. The calibration's high-relief-core masking, changing physical footprint, ridge filters expressed in pixels, and small-scale bands close to the native sampling limit can make scalar matches misleading. The old fjord review renderer still resizes each whole panel independently to 460 pixels (`plates_fjord_review_v1.py:214–218`), and chain v2 still invokes it. Same starting km/pixel does not survive independent fit-to-width resizing as a common displayed scale.

**Recommendation:** a stratified reference atlas with fixed physical footprint, effective resolution, masks and landform role; a displayed scale bar computed after all resizing; common-scale morphology metrics plus a separate artistic plate. The [NOAA ETOPO product documentation](https://www.ncei.noaa.gov/products/etopo-global-relief-model) distinguishes its resolutions and surface/bedrock variants.

### A9 — artistic reference and geometric truth need separate roles. High priority.

The inspected `scandinavia 1.jpg` conveys varied nested fjords and a strong contrast between the dissected west and quieter interior. `washington-topographic-map-1302098401.jpg` conveys grouped mountains, broad lowlands, isolated volcanic forms and drainage hierarchy. Those compositional relationships are valuable design guidance.

`Himalayas.jpg` is a stylized oblique miniature-like illustration, with strong exaggeration and repeated ridge teeth. It is useful for visual emphasis, but cannot supply trustworthy slopes, distances or a DEM target. Matching its shading/teeth numerically could reproduce exactly the artificial pattern the user dislikes. Do not infer metric height from image brightness, or treat a rendered artistic map as independent measured terrain. Preserve the author's chosen aesthetic while using DEMs for the quantities those images cannot supply.

**Recommendation:** annotate each reference with “take this,” “do not transfer this,” viewpoint/lighting, measured versus illustrative status, and matched Cëaroi region. The atlas includes every requested family and permits additional ones.

## 6. The pipeline can finish without producing an acceptable result

### A10 — stage success and cache validity are too weak. Critical to promotion.

Chain v2 lines 70–84 skips a stage when its output directory exists and otherwise treats return code zero as success. It does not require a completed artifact manifest matching input/code hashes or inspect semantic gates before continuing. There is no final fail-closed aggregate acceptance record for the exact final DEM hash. A killed or partial run can leave a directory; a successful process can report red terrain gates. These are distinct states.

**Recommendation:** atomic completion markers; content-addressed dependencies; statuses `RUNNING`, `INCOMPLETE`, `COMPUTED_FAILED_QA`, `REVIEW_PENDING`, `ACCEPTED`; separate infrastructure retries from deterministic scientific failures. Never delete or overwrite failed generations to make resuming convenient.

### A11 — later stages can invalidate earlier proofs. High priority.

The sea-cliff collapse precedes interiors and final integrity. F123 records a final sea-cliff check failure: 576 cells, approximately 917 km of sampled coast, maximum 1,173 m against the 1,100 m rule. Merely moving collapse before final integrity still leaves an elevation-changing stage afterward. A cliff change can also alter an outlet or water adjacency.

Likewise, a Stage-D lone or pass test is not final proof after seam, glacial, plains, interior and drainage changes. The recorded seam extreme-share 0.224 is for a broader range/margin measurement; it must not be mislabeled as an automatic breach of R106's specific plateau/cliff join rule. Gates need the exact authored domain.

**Recommendation:** dependency-aware invalidation and a complete final check. If constraints conflict, repair the shared local design and run affected checks together; do not install an endless sequence of “last” corrections.

### A12 — numerical and visual failures need different diagnostic tests. Medium/high priority.

D46/F118 show real terrain patterns in some places; F122 shows a particular LP lattice caused by displaying approximately 2.25 km native data at 0.4 km. Increasing output image size is not increased terrain resolution. At ET's roughly 1.6–1.9 km cell dimensions, an R117 maximum-depth transition within 100 m of shore is subcell. A broad valley can be represented, but that near-shore profile cannot be geometrically demonstrated on the coarse height raster alone.

**Recommendation:** native-cell diagnostic render and physical cross-sections; optional vector/subgrid geometry for narrow features; local refinement only where the deliverable actually needs it. Keep the current global terrain useful for climate and large-scale hydrology. Do not promise subcell canyon walls by producing a 32k image.

## 7. What should be preserved?

- The authored geography, approved extents and explicit exceptions, especially R124/R125. Improving texture is not authority to redraw continents or shrink districts.
- Existing generation archives, per-stage outputs, frozen arguments, geometry adapters, null-path proofs, checkpoints, region bindings, and the historical defect log. They are unusually useful for diagnosis.
- The distinction between landform families, small-cell and polar geometry handling, and the successful improvements to envelope fitting and seam grading. These should be consolidated after the next accepted pilot, not discarded in a total rewrite.
- The sensible policy of one heavy tracked run at a time and using scoped runners/checkers. Improve the runbook and final acceptance rather than increasing agent count.
- The principle in `CEAROI_PROJECT_AND_GOALS.md`: defensible terrain in service of a world and its stories. This does not require a research-grade global tectonic/glacial model.

## 8. Recommended decision

Keep the latest medium rollout on hold pending its existing blockers. First establish an honest final-surface acceptance record and trustworthy reference plates. Then run a bounded experiment on the ET failed fjord district, one mountain/interior/outlet window and one canyon/lowland window. Compare normalized procedural erosion with a designed ridge/valley scaffold under identical height and drainage constraints. Include an untouched holdout and a small-cell case before promoting a full-sheet pilot.

Give the author an actual design choice—two or three legible valley layouts with distinct composition—rather than another long list of scalar erosion parameters. Once the chosen method passes, finish the remaining medium work in the ruled order, then fjords and rivers. The following documents specify the implementation, references and task prompts.
