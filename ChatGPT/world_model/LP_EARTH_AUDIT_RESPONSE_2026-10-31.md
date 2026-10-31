# Earth-reference audit incorporation and 250 m resolution decision

Status: audit incorporated into the repair plan; immediate pre-compute mitigation verified; substantive workflow/shaping repairs remain open. No terrain producer launched. The consultant audit remains unchanged at `consulting - claude/2026-10-31_earth_reference_terrain_update_audit.md`.

## Author decisions

The author instructed: “analyze and incorporate the findings from this audit first. Raising number of reference images is approved.” The prepared cumulative comparison-image allowance is therefore **18**, replacing seven; six were already charged.

The author then instructed: “we will update fine resolution of the maps from 2km down to 250m to preserve detail that is being lost at the 2km scale. increased compute and file size approved”. **250 m means retained terrain/map data through shaping, hydrology, assembly and export, not a display overlay or interpolation of the 2 km result.** Compute and storage increases are authorized. The enlarged execution envelopes will be stated from measured tile costs; this is not an unlimited compute launch. Existing 32 GiB memory, four CPUs, 64 GiB free floor and 1,200 cumulative path-event safeguards remain. Preserve coarse arrays as historical constraints/evidence, accepted carving/outlet, source controls, checkpoints and failures.

## Immediate bounded audit work

Reuse the installed geometry adapter, consultant's read-only sample measurement and runner v43. Reproduce the measurement without overwriting its source; calculate physical-area-equivalent 250 m storage from the actual LP geometry; inspect the F15/F16 kernel differences; add a versioned pre-compute hold to the existing runner line. Maximum 300 seconds of local checks, 15 new files / 20 path events, 64 MiB durable output, no DEM downloads, no terrain compute, no comparison images. All attempts count. This is the already requested audit/code correction, below Operating Law §3-G4 thresholds, not the larger terrain pilot. The runner hold is an interim mitigation, not a completed comparator or enforcement on every historical command.

## Findings and disposition

| Audit finding | Disposition and required implementation |
|---|---|
| F1: missing post-comparison producer | Accepted. Hold the next runner before compute. Then implement producer → PENDING_COMPARISON → real versioned comparator → independent saved readback → COMPLETE. Exercise the real CLI, interruption and resume paths. Never manufacture an after-receipt. Interim hold does not close F1. |
| F2: references never seed shaping | Accepted, open. The next opt-in producer must consume hash-bound donor networks, divide/valley relationships and multiscale structure, transform them to authored geography, and record the actual transforms. No exact copies, generic noise substitute or scalar-only recipe qualification. |
| F3: legacy/direct bypass | Accepted, open. Bind the active profile and shaping registry to an admitted runner/tracker lineage; qualify direct and legacy launch rejection. Preserve historical code and results. A hold in the new runner alone does not establish universal enforcement. |
| F4: metadata assertions masquerade as evidence | Accepted, open. Parse usage ledgers, inspect actual raster/image headers, geometry, masks, datum and source identities; calculate metrics and overlap/repetition evidence from bytes. Reconcile declared subclasses with the actual changed footprint. Mock branch tests are not scientific or end-to-end qualification. |
| F5: unknown fallback and mixed taxonomy | Accepted, open. Typed, versioned form/subclass × geological setting × process-history mapping, actual district bindings and multi-class area shares. Drainage pattern is a property. Unknown classes fail; legitimate explicitly mapped neutral class zero is not automatically invalid. |
| F6: unqualified DSM and clipped context | Accepted, open. Qualify bare-earth or explicitly limited DSM data, land cover, imagery, full drainage context, effective scale and datum per example. The ten discovery tiles are not qualified subclass banks. The author subsequently removes ETOPO expectations entirely: use fine-resolution GIS sources with multiple independent lineages; older ETOPO evidence is historical only. |
| F7: image roles/provenance | Accepted as a registration gap. Register author art-direction images separately from scientific imagery and DEM evidence. Unknown exaggeration or provenance must be marked unknown; do not dismiss the author's requested structure as merely exaggeration or assert AI origin without evidence. |
| F8: inappropriate amplitude comparator | Accepted. No universal Appalachian amplitude target. Use 6–12 qualified varied examples for each affected subclass and match physical support, resolution, masks and rendering. Being inside a heterogeneous plains RMS range is not acceptance. |
| F9: remote course changes | Accepted as unresolved causal attribution. Inspect same-version baseline-share null behavior and save per-operation routing/cut fields. The v15/v16 version difference alone does not demonstrate changed scientific kernels; qualify the actual diff before attributing it. |
| F10: acquisition/bookkeeping | Accepted. Record latitude coverage and grid registration; extend polar acquisition only when required by the chosen bank. For PixelIsPoint, distinguish sample-centre bounds from cell footprints; do not introduce an automatic half-cell shift. Count all attempts and read-only qualification work. |

## Measurement qualifications

The audit's `band_2p5_6km_rms` uses Gaussian **sigma** values of 2.5 and 6 km. It is a difference of smoothing scales, not a measured 2.5–6 km wavelength band. Its `hp_lt6km_rms` similarly is not a sharp spectral cutoff. These values must not be compared directly with the installed F5 wavelength convention. Audit LP slopes are measured on the native anisotropic sample, with a different mask/support from the Earth samples; they are not a matched-resolution Earth acceptance result.

The claimed Earth channel-density deficit needs measured subclass banks, a common channel definition and consistent physical edge lengths. Stage F's accumulation is runoff-weighted area, not automatically geometric drainage area. The selected-channel accumulation multiplier saturates, but width, recipe and downstream/profile constraints still vary; this does not prove every final incision has identical depth.

Four continents per subclass and 300 km minimum separation are audit suggestions, not author rulings or universal rules for rare terrain. The standing requirement is 6–12 meaningfully varied qualified Earth examples per affected subclass, with geographic diversity and measured donor reuse. No arbitrary percentage of Earth detail is an acceptance target.

## Repair order after incorporation

1. Qualify the actual comparator lifecycle and tracker/profile admission before terrain compute; bind 250 m physical geometry and output requirements in that lifecycle.
2. Inventory the complete pilot footprint and typed subclasses. Include fans/bajadas, pediments/inselbergs, structural plateaus/cuestas, glacial forms, ice terrain, estuaries/dune coasts and authored passes/lake steps/cliffs/aprons/rift anomalies when present; the list remains non-exhaustive. No arbitrary four-class limit may exclude real affected terrain.
3. Qualify distinct subclass banks and scientific imagery; pre-comparison at matched physical scales plus native fine-scale inspection. Resolve F15/F16 attribution before inherited full-sheet routing is replayed.
4. Implement Earth-conditioned structure and physical-unit incision/transport in the existing producer line. Benchmark a complete 250 m domain, including halo and receiving path, before sizing a larger run.
5. Retain and independently check fine data, networks and prescribed water connections through downstream stages and GIS export. Downsampled previews are secondary artifacts, never the sole final terrain.
6. Deliver readable comparisons after both numerical and visual checks. Broader propagation follows visual disposition. No further approval is needed for the already accepted resolution, image-cap or compute/storage direction; remaining source ambiguities and a concrete larger-run manifest are resolved before launch.

## Verification and accounting

Receipt: `evidence/LP_R04_20261025/earth_audit_incorporation_20261031.json`. The consultant's saved Stage F measurement reproduces exactly; its script/JSON and audit are hash-bound and unchanged. F15/F16 non-main function ASTs are identical; this limits the version-confound claim but does not close the same-binary null or remote-change attribution.

Actual installed LP geometry was summed in 32-row strips, including latitude variation: 62,029,824 native cells, 229,677,608.67 km² full-frame area; at 250 m this is approximately **3,674,841,739 area-equivalent cells / 59.24× / 13.69 GiB per float32 field**. This is neither land-only area nor a selected projection's rectangular allocation. It excludes halo duplication, intermediate fields and recovery copies. Full-native LP cannot be budgeted as a 4 GB single field. Runtime still requires a measured complete tile.

Runner **v44**, generated reproducibly from hash-pinned frozen v43, rejects before local project imports/producer work. Three real subprocess checks (help, nominal dry/main arguments, downstream arguments with an absent contract) all return the explicit hold without a traceback or creating the supplied output sentinel. Imported `main` and `_downstream_review` also begin with the hold. There is no enable flag. This is deliberately an audit-hold runner, not a functional production release; even help/dry CLI calls report the hold. Its SHA256 is `80857cb22656cf7f400072a9fe8ca75e6005040df622fcdb066c17a6abd47483`.

No new terrain, DEM downloads or comparison plates. No claim that legacy/direct bypass is fixed, that reference banks are qualified or that the 250 m terrain integration exists yet. Those are explicit next implementation tasks, not satisfied checkboxes.

Wall-clock spent: audit-incorporation continuation on 31 October; conversational/research start was not timed.
Compute and disk consumed: bounded checks 3.231 s internally / 4.216 s process wall plus patcher; conservative cumulative reserve raised to 10,900 s / 2,900 s follow-on, below 16 GiB active output. Small code/doc/evidence edits only.
Files added: five durable files (response, patcher, generated runner, check script and receipt); reserve twenty path events, conservative cumulative 995/1,200; six comparison images remain charged against the approved 18.
Product value: the plan now requires actual 250 m terrain through export and fixes the audit's pre-compute failure risk, with measured LP sizing and explicit remaining scientific work.
