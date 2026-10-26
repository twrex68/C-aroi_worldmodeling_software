# LP lone local-ceiling repair: bounded result, 25 October 2026 MDT

**Status: same-line code-path proof passed; physical adoption held.** This record closes the [authorized bounded preflight](LP_LONE_LOCAL_CEILING_REPAIR_PREFLIGHT_2026-10-25.md). It does not accept terrain, promote the held runner, or authorize a 300/600-step or whole-LP build. The author ruled **“Keep each summit tied to its local base and height limit (recommended)”**, confirmed **“Yes, points exhausted for this bounded cycle (recommended)”**, and chose the priced patcher-anchor correction **“Correct now and continue (recommended)”**. The approved Carry and independently verified full-native Stage C field were not changed.

## Reuse and exact change

**REUSE CHECK:** the code inventory, generation registry, LP handoff, saved source and installed Stage D v54 were reviewed before creation. Stage D v54 owns the plateau-lone cone, the R135 source fields and the v43 summit gate; v55 and v56 extend that same driver through parent-hash-pinned patchers. The independent H7 v4 assessor, Windows job owner and existing saved-file contracts were reused. No alternate terrain model, source producer or runner was created.

- v55, SHA-256 `0c7cb5e10f26637596acf9e18fdfbf5c922170894370add10af6b5637a454d9b`, adds an **opt-in** pointwise ceiling to the existing class-5 cone and a prepared-start assertion. The option off is the v54 null path. Only tiles with changed starts receive the added resume signature. The source local targets and heights are untouched.
- v56, SHA-256 `59379198413ad1664b56a9ade3d4024f8e72c31e3070e99fa7305dbbf5f88f7e`, changes only the compact-lone height gate: it compares the realized summit with the target at that summit, preserving the acted-on rebase override. A source-derived nonuniform positive, under-target negative, uniform-target regression and override control passed. Its terrain arrays and checkpoint are byte-identical to v55 with the option on.
- The first v55 generator invocation stopped on an incorrect exact comment anchor before writing driver or terrain. Under §2.5 the author chose the correction above. The fixed parent-pinned generator compiled v55 and v56. This reopened generator text and seconds of syntax checking; zero approved source or terrain was invalidated.

## Four owned real-source runs and independent readback

All runs used the verified full-native LP Stage C source, SHA-256 `2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98`, and native crop `[3008,4152,192,192]`. The crop contains one complete 4,946-cell lone. Each run used one worker, five steps on the unchanged 600/300-step clock, a ten-minute wall stop, 24 GiB job-memory cap, 2 GiB active-output cap and 64 GiB disk floor. Every Windows job owner returned worker exit 0 with no active process. Each run saved four arrays and one checkpoint. No result was marked complete or accepted.

| Run | Wall seconds | Peak GiB | Outcome |
|---|---:|---:|---|
| v54 parent | 26.270 | 7.19 | Baseline saved. |
| v55 option off | 26.786 | 7.19 | Four arrays and checkpoint byte-identical to v54; physical gates equal. |
| v55 option on | 28.304 | 7.19 | 1,266 lone prepared-start cells changed; zero above local ceiling; old global-target gate red as expected. |
| v56 option on | 26.586 | 7.19 | Arrays and checkpoint byte-identical to v55-on; local-target height gate green. |

Separate-process [readback receipt](evidence/LP_R04_20261025/lcc_focus_four_run_readback_v1.json), SHA-256 `be6ef157974f39501c7299e9106585d3ead88d1683a5c30fe0255b64d787918b`, reopened all starts, outputs, reports and checkpoints. It verified source identity, 17,703 growth-domain cells, five executed steps, checkpoint-owned raw cells, held/protected identity, water/floor constraints and incomplete status. The corrected option changes 1,266 prepared-start, 3,768 raw and 16,162 fitted cells in the 36,864-cell crop. These are diagnostic differences, not approved physical improvement.

## Independent H7 shape screen and G2 hold

The installed H7 v4 assessor measured the same complete lone and its 20 km collar on parent and corrected saved start/raw/fitted arrays. Its reports are under [the R04 evidence folder](evidence/LP_R04_20261025/). It makes **no** natural/artificial classification and records `h7_acceptance_status=not_assessed` throughout. Physical cell area at the summit is approximately 3.656 km².

| Surface | Parent closed cells / aggregate km² / maximum depth m | Corrected closed cells / aggregate km² / maximum depth m |
|---|---:|---:|
| Prepared start | 162 / 594.02 / 280.88 | 162 / 592.81 / 280.88 |
| Raw after five steps | 111 / 406.93 / 495.90 | 114 / 417.25 / 434.65 |
| Fitted after five steps | 103 / 376.99 / 494.26 | 49 / 179.16 / **650.09** |

In the corrected fitted result, the 49 closed cells form 12 patches; the largest is 15 cells, approximately **55 km²**, below the author's 250 km² small-basin threshold. In the parent, 103 cells form 24 patches; the largest is 21 cells, approximately 77 km². The 179.16/376.99 km² figures are **aggregate** closed-cell areas, not areas of single basins. The corrected maximum depth is higher by 155.83 m even though its closed-cell count and aggregate area are lower. The two-cell ring depth stays about 159 m. H7 still says `unresolved` and `shape_status=hold` for both. No geology/snowline/drainage corroboration has yet classified any patch as natural, artificial, cirque or true sink. Record these small patches for the later hydrology step, as the author directed; do not silently fill or remove them. Under §3-G2, the increased depth and unresolved morphology block promotion and wider terrain work until the saved-site physical review establishes whether a specific adjustment is needed. The author-approved Carry remains definitive.

## What remains

1. Make a focused, scale-correct comparison of the parent and corrected saved terrain at the detected lows, using the bound source geology, snowline, drainage, relief and the existing natural reference. Verify the outlet boundary and distinguish one small natural basin from a circular artifact; preserve all exact source and output identities.
2. If a genuine artificial shape is demonstrated, price a **separate** same-line model correction under §2.5/§2.3 and repeat the bounded null/physical proof. If the patches are credible small basins, keep them registered for hydrology and review this physical reading with the author before promoting the option.
3. Only after that G2 disposition, qualify the corrected code on the complete R04 growth context, then the outstanding west-front, full R04 and other LP facet gates. Full-duration R04, all-LP generation and GIS remain separately gated.

**§7 wall-clock spent:** four owned runs 107.946 seconds total; readback, H7 scans, code review and documentation took additional minutes (exact session start was not captured).
**§7 compute and disk consumed:** four peak job memories approximately 7.19 GiB each; 32 durable terrain/checkpoint files total 2,679,552 bytes, plus small owner and H7 reports; no full-sheet producer.
**§7 files added:** two generated drivers, two hash-pinned patchers, one independent scratch readback, four run output sets, eight owner start/result records, one receipt, six H7 reports, this record and the preflight/assessment; below the preflight's 120-path cap.
**§7 product value:** the approved local-height rule is now represented in a null-proven, saved-file-verified Stage D candidate, and the remaining physical blocker is quantified before a costly continent run.
