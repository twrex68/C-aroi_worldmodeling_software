# Independent interim check of the S1 registry

**Stop the present extraction method.** Six of 13 current geography decisions in ten previously unaudited source files have no registry row, a strict miss rate of **46.2%** against the 3% stop threshold. Two more decisions have only partial coverage. One older rule has a documented replacement and is excluded from that denominator. The ten-file check was purposive and does not estimate the rate across the project.

**The 60-row check also fails the S1 pass condition.** All 59 populated quotations in the draw occur verbatim in the cited source, allowing file-newline normalization only. One closed question has no quotation. All 21 new LP basin decisions and all four new lake design levels agree with the sources. Current older rows still expose the superseded Arisca closed basin, an unresolved Kal Ushar route that the author already settled, the old single-shield description of Titha, and former lake levels. A filename in the seven-image fjord decision also loses a diacritic.

## What was sampled

I reviewed the working registry with SHA-256 `5063f1f01d9c7883a57dd881fa867410bc8121b8fb46f54ef6fb8b1d288b0bac` against Git base `f50416349756c17e74cc56140642f144ae29046f`. Of 98 changed records, the draw takes all 26 additions, all four pre-existing rows whose decision, status or source file changed, and 30 of 68 with other changes. Within each stratum the key is SHA-256 of the UTF-8 string `20261125-s1-interim|<obligation_id>`. The 60 comprise 58 current, one superseded and one closed question. This concentrates the check on changed content. It is not a random draw of the entire registry.

I did not implement the routes, lake rows, underlying decisions or registry integration. I did prepare quotation repairs for 30 of the sampled records, and I had reviewed seven sampled IDs in the preceding 40-row audit. The source comparisons below are fresh, but those 30 quotation repairs cannot count as independent acceptance of my own transcription work. A fresh reader will be needed for the final S1 second check. The ten files do not overlap either prior full-source sweep (24 November's seven sources or 25 November's six). They also were not sources in the previous 24 November 40-row draw. This check made no registry or production changes.

The JSON records the complete decision, values, quote and cited source for each numbered row below. Run `python checks/draw_interim_sample.py` from this report's folder to verify the saved bytes, stratum counts, rank order and quotations against the pinned sources. A full redraw with `--revision COMMIT` requires a revision with the original registry bytes. Subsequent registry edits fall outside this draw. [Sixty-row sample](INTERIM_SAMPLE_60.json) · [Draw and replay](checks/draw_interim_sample.py)

## Sixty decisions against their sources

**New route decisions.** I read R127 lines 63 to 68 and 77 to 89, R128 lines 8 to 22, the September closed-valley ruling and the 25 November clarification. The retained October file `v3_new_world/modeling/intermediates/rf1/basin_routing_20261004_v1/basin_routing_final.json` in the main checkout hashes to `288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e`. I read its `lp|1|Lishan` and `lp|2|Palantine` records directly. The October ledger identifies the five exemptions individually and provides lake IDs that the brief author reply does not name. A staged endpoint does not establish the geometry of a future carved path.

| Sample numbers | Decision checked against source | Assessment |
|---|---|---|
| 13, 6, 10, 14, 21 | L1 northwest to shore, L2 to L3, L3 west to the closest shore, L4 south to sea and west to shore on opposing sides, L5 southwest to sea | Supported. R128 explicitly replaces the original L2/L4 arrangement. The internal watershed is unspecified |
| 16, 8 | L6 to L7, L7 northeast into the lake | Supported. October terminal is lake ID 3. The named-bed readback identifies that receiver as Saral. I checked the ledger and inspected the earlier named-footprint readback. I did not remeasure raster cells |
| 18, 15, 7 | P1 east to lake ID 4, P2 closed with water balance, P4 north to Carrand | Supported. The November answer specifically reinstates October routing for P1 and P4 |
| 3, 20, 26, 1, 22 | P3, P5, P8, P10, P13 individually carry the Riftlands exemption | Supported. All five have `exempt_riftlands` in the October ledger. This exemption does not assign a physical outlet |
| 12, 9, 17, 5, 4, 11 | P6 east to shore, P7 southeast to bay, P9 east to shore, P11 northeast to lake ID 2, P12 east to shore, P14 northeast to shore | Supported. No specific lake name was added to P1 or P11 |

[R127](../../AUTHOR_RULINGS_2026-10-04_R127.md) · [R128](../../AUTHOR_RULINGS_2026-10-04_R128.md) · [Later answers](../world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md) · [Named footprint evidence](ROUTING_SOURCES.md)

**Lake decisions.** Samples 19, 24, 23 and 2 respectively carry Carrand at 644.5996153878111 m, Wuran at 605.9407663302295 m, Osul at 550.0 m and Saral at 1044.1856313242267 m. These reproduce the four `lakes.<name>.design_surface_m` entries in the approved middle family. The planet mean sea-level datum and separate rounded display values are explicit. Their carrier classification is design payload. [Primary approval](../world_model/profiles/carrand_middle_elevation_approval_v1.json)

| Sample | Decision checked | Source assessment |
|---:|---|---|
| 25 | Undrawn large-lake outlets follow terrain toward the nearest reachable coast while respecting sealed systems and more specific routes | Supported by R35-5, including its legal ports and channel-variance qualifications |
| 27 | Sharing valley crossings between tiles and the network-first plains raise limit | Correctly closed. The decision field preserves the original question. D-95 answers the crossings and D-9 the raise limit. Its empty quotation is appropriate for this historical question |
| 28 | Lishan has no kept closed basin, L2 now routes through L3, and L4 drains both ways | Supported by R127 and the amending R128 |
| 29 | E008 remains a collision range, with the corrected R89 polarity | Supported. The row retains mountain identity and identifies the replacement for the obsolete polarity clause |
| 30 | Mon Alar is W-ISL-05, 192 world cells and about 307,000 square miles, in the Farhold group | Corrected source is R45, especially lines 65 to 70. R107-6 supplies the later plateau design |
| 31 | Option B placed a northern NE-SW ridge, conditional on the current/heat result | Faithful to R47-3. Historical candidate. R117-3 governs any rebuilt bathymetry |
| 32 | E-dipping Lishan slab, west-facing LP-R04 and LP-R05 | Supported by R89-1's direction and its explicit R35 interpretation |
| 33 | Two spaced upper falls and three clustered lower falls | Supported by R139-1. The numeric spacing in the values field is explicitly called proposed |
| 34 | Complete four clipped island coasts, including Larens | Supported by the two author replies in R114-6. Listed sizes and the straight edge are implementation measurements |
| 35 | Ela Tarem lake-feeding chains and no kept closed basin | No false sampled route found. The summary omits individual routes. The verbatim passage carries them. Separate machine route rows are still needed |
| 36 | Kal Torith C22 closed; other basins routed | Consistent with R127. The decision summary omits individual paths. The verbatim passage preserves them |
| 37 | All nine named Palantine conditions plus five exemptions | Supported. Matches individual route rows and the November P1/P4 clarification |
| 38 | Other Kethara lakes drain toward reachable shores | Supported by R140-3 and its dated addendum for lakes 2/4/5/6. The four distances are staged route measurements |
| 39 | Arisca A1+A2 described as presently endorheic | **Wrong as a current decision.** R128 sends A2 to A8 and then to the fjords. The row's `amended_by` records the correction, but its `decision` and `CURRENT` status still expose the obsolete outlet |
| 40 | LP-R03 faces east and keeps the proposed alpine type | Supported by R89-1c |
| 41 | Kal Ushar C6 closed, with C17 described as ambiguous | **Partly stale as a current decision.** R128 confirms C17 east and fills C16's route south. The row records that amendment separately but still calls C17 unresolved |
| 42 | Sil Eterna/Noxa primary and Inferma/Arctinis secondary, with the stated pairing | Supported by R80-2. Pairing is the integrator's revisable parameter |
| 43 | Seven sheets have fjord districts and four named sheets lack them | Supported by R121-1 |
| 44 | Four-lake raise extent is the red circle | Supported by R138-1 and the measured mask in its dated additions. The later lake-country distance rule governs a different feature |
| 45 | Four mid-mountain islands, busy Odar Set, and exceptions for the other three | Supported by R101-3. The 2,500 m class belongs to the staged Odar Set assignment |
| 46 | Titha has only the one shield in R45-5 | **Stale as a current feature description.** R112-1 approves an older second shield 106 km NE, summit 4,009 m. The primary 6,500 m summit, plateau and coast rules survive. The row lacks an amendment |
| 47 | L4's two outlets and the L2/L3 westward chain | Supported by R128, including the direction change |
| 48 | Earlier L2 composition of the Ela Tarem east-side fjords | Correctly historical. The row is marked superseded by R133-1 |
| 49 | Riftlands hard canyon boundary one third of the way between the two marked contours | Supported by R35-1. The floor outline and the canyon boundary have distinct roles |
| 50 | LP-R01 Andean, front WNW, 296 degrees | Supported by R90-4 |
| 51 | R94's fjord-upland pattern extends to the other named fjord coasts | Supported by the two separate replies in R95/R97. Use the later confirmed extents |
| 52 | Karas Guran trench placement is conditional on later climate/current evidence | Faithful to R50-2. R117-3 limits transfer of historical bed geometry |
| 53 | Two northern R13 bodies are open fjords; the row also lists old surviving-lake stages | Fjord decision supported. **Current values mix historical output with operative controls.** They still include 77.1 m for the Carrand and other old stages. The newer specific lake rows carry the selected family |
| 54 | Yellow box locates the falls; the 8 km barrier is artificial | Supported by R138, including its registered coordinates |
| 55 | Three ET intermountain valleys stay closed; on LP only P2 stays closed under this ruling | Supported by R104-4 and the 25 November clarification. The originally proposed extension to P1 and P4 is explicitly limited |
| 56 | Drawn channels establish general directions and natural bends, with authored endpoints | Supported by R25-4 on all sheets |
| 57 | Modest foothill apron and front steepness by type | Supported by R121-2 and the 23 and 25 November answers |
| 58 | Red outlines in seven author images establish fjord districts | Geography supported. **Source filename incorrect.** The row spells the Ela filename `Ela Tarem Fjord district.png`. Both R121-6 and the on-disk image spell it `Ela Tarëm Fjord district.png` |
| 59 | Three assigned deeps, ordinary trenches at island arcs and no canonical deep at B7 | R45-1 supports the delegated assignments. Current use must preserve R117-3's specific retained deeps and fresh-bed requirement |
| 60 | Centre, one-third and end heights along the LP fjord upland | The profile is supported by R94-1. Its decision describes the old D15 footprint whereas its locator uses the later R122 confirmed outline. The newer extent takes precedence |

## Ten-file reverse lookup

I selected ten short files across September and October before checking the registry for their decisions. I read each file in full, then searched the full registry using ruling number, names, quantities, alternative spellings and subject terms. The count treats one independent geographic instruction as one decision, preserving its constituent values. An instruction can therefore contain several numbers. The strict miss column counts only instructions without a decision row. Standing law outside the registry and a name incidentally present in other rows are identified separately.

| Source | Every geographic decision and disposition | Fully covered / partial / missing |
|---|---|---:|
| R18 | R18-1 approves the final ordinal ladder. R17-1 contains the same A/B/C/C2 and D/E ordering and F/G anchors. R18-2's former blanket micro-range treatment is separately excluded as superseded. R22-2 explicitly retires that grouping and classifies the named components | 1 / 0 / 0 |
| R19 | R19-1 makes hills, rough country and badlands vary around the local mean by ±100, ±150 and ±200 m. No decision row carries that rule. R19-2 explains the superseded absolute cap and is counted with the same rule. The example and implementation choice add no separate fixed location | 0 / 0 / 1 |
| R23 | R23-1's 3% default for rounded authored numbers is in AGENTS but lacks a registry row. R23-2's 800 to 1,500 m elevated interior plains lack a decision row. R23-3's ordinary continental cliff share of 3 to 5%, drops of 100 to 300 m and water-feature exclusions lack a row. R96 changes the share only for named exceptions. R23-4 is approval of prior work and existing ADQ-14 numbers | 0 / 0 / 3 |
| R29 | R29-1 district derivation/review, R29-2 six-case comparison, R29-3 provisional pre-climate texture assignment by latitude/altitude, and R29-4 timing of marine proof cases are work-method or stage-specific instructions. No new named place or standing geographic value. The texture instruction deserves a method-history disposition | 0 / 0 / 0 |
| R37 | R37-1 accepts the A2 recipe for the pilot. R37-2 releases a pilot under the existing crest/lone, lake/channel, drainage and review controls. It introduces no new named geographic decision. Historical pilot clamping is not a general height rule | 0 / 0 / 0 |
| R62 | R62-1 releases one friction-sensitivity step. R62-2 records diagnostic, mask and metadata corrections. The ACC section is an observation location, not a newly authored coast or landform | 0 / 0 / 0 |
| R65 | R65-1's three-sector Sea Walls treatment is covered by R65-1. R65-2 and R65-3 report numerical results and R65-4 flags a climate decision. Use R117-3 for subsequent physical construction | 1 / 0 / 0 |
| R76 | R76-1 accepts an existing hydrology pilot conditionally and orders monitoring of numerous large-volume salt basins. R76-2 orders the rollout. No newly fixed basin identity, elevation or route | 0 / 0 / 0 |
| R108 | R108-1's adopted 1,100 m water-facing cliff collapse has no decision row, though root instructions state the ceiling. R108-2's adopted native land-area measure with inland lakes, 155.29 M sq mi or 28.96%, has no row. R108-3's Eversummer spelling appears in R107-12 while R41-3 retains the former spelling. No row carries the explicit group rename. R108-4's three island size-class corrections are present in R108-4 | 1 / 1 / 2 |
| R123 | R123-1 selects the 90th percentile of crests within 40 km with floor 1,250 m at crests ≤3,000 m and 3,000 m at crests ≥4,500 m. R121-2b has the older generic bands only. R123-2's raised Maris lakes and R123-3's Farhold exemption both have rows. R123-4 approves worker scope. Its topological proposal is expressly identified as implementation | 2 / 1 / 0 |

**Denominator.** Five fully covered, two partial and six absent among 13 current geographic decisions. Strict missing is 6/13 (46.2%). Missing or partial is 8/13 (61.5%). Treating the explicitly superseded R18-2 as a fourteenth, successfully classified historical decision still gives 6/14 (42.9%). None of these interpretations approaches the S1 stop threshold.

## Implement the stop at the source

End the present extraction pass. Preserve the reviewed registry as a diagnostic snapshot. Start the replacement method from the ruling file rather than its previously extracted IDs. Record each numbered decision and each subordinate geographic instruction in a source ledger before matching it to rows. Record the exact source range, scope, quantities, later specific amendments, and the reason for excluding historical approvals or implementation. Use the ledger to distinguish missing policy, missing feature geometry, and an incomplete row. Resolve R19, R23, R108 and R123 from their existing records before advancing geographic coverage claims. Reconcile the Titha amendment, old lake values and routing amendments at their operative fields. Use a different reader and ten untouched files for the subsequent check.

The stop concerns the completeness claim and the extraction method. The verified LP route statements, lake design controls and independent S2 software work retain their own evidence.
