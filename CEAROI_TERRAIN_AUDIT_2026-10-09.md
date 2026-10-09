# CËAROI TERRAIN AUDIT — 2026-10-09

Written by the integrator at the author's order: *"write a full audit and explanation of what's occurred and the
failures, both real host and your own mistakes that cost excessive compute time. I also want a detailed breakdown
of why we are still failing to hit terrain rules and goals after ~1.5 months of work. Include an output of all
terrain design rules, goals, and author directions."*

Sources: the ruling chain R2–R147 (the files remain authoritative; §4 is a consolidated index, not a replacement),
the S10–S13 handoffs, `CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md`, the S12 build audit, the Windows event logs
(crash forensics), and the run records of 2026-10-06 → 10-09. Where this document says "my" it means the
integrator role across sessions, including work I delegated to builders and reviewed — the review failures are
mine even where the keystrokes were a builder's.

---

## §1. WHAT HAS OCCURRED — the compressed timeline

**Era 0 — pre-ruling terrain (through ~mid-Sep).** Early generated terrain ("Claude v6") was rejected outright
(R3: "Claude v6 terrain is not approved"). The lesson that still governs: generated terrain that does not read
the author's drawn art is worthless regardless of internal quality.

**Era 1 — reading the drawn map (Sep 18–21, R5–R40).** Extraction of the author's sheets into masks, the
stamp/circle/hill rules (R7), heights v12 → v14 built, reviewed, **and approved on all eleven sheets (R40)** —
the first and only full terrain sign-off to date — followed by Sil craters (v15) and **the world stitch**
(`world_stitch_20260921_v1`).

**Era 2 — the fidelity escalation (Sep 24–25, R82–R99).** The author judged the approved mountains "blobs": the
goal moved from *heights that read the map* to **reference-grade, Earth-comparable terrain at continent scale**
(the 14-point fidelity specification, R93-era; the measured gap: 5–10× too little texture, dome-shaped ranges,
soft-brush lakes). This triggered the S11/S12 architecture: a real landscape-evolution model (LEM) with uplift,
glacial, plains and integrity stages, calibrated against ETOPO Earth references (Norway for fjords). v14's
approval became a historical waypoint, not the product.

**Era 3 — the S12 LEM campaign (Sep 24 – Oct 1, R85–R116).** Stages A–I built from nothing: ~45 producer
versions (Stage C v1→v23, driver v1→v41, glacial v1→v5, seam, interiors, QA), eleven sheets built, REBUILT after
the critical review (ET v4/LP v5 → v7/v8), ROLLED OUT sheet by sheet, REFIT twice (v32+seam; small-cell v31/v33),
collapsed at the 1,100 m sea-cliff constant, spike-graded, the three wrong-class islands rebuilt, Stage H (the
world islands) and the base stitch run. Output: the **F80 candidate table + F81**, all gates green *as then
defined*. Defects D1–D46 were found, fixed or recorded along the way.

**Era 4 — the medium update / S13 pivot (Oct 1–6, R117–R137).** R117 re-scoped (fjords before bathymetry; the
old sea floor discarded); R120 set the standing order of work; the medium-update producers were installed; the
ET pilot m1/m2 ran, m3 was stopped by the author; the S13 final-terrain plan was written and reviewed. Then the
host crashed and Claude had to be reinstalled (Oct 6), costing the session, the handoff, and — discovered later —
the production Python's compiled packages. S13 proper: W0.5 proofs, the glacial-stage control mechanism
(v6→v7→v8→v9), **D47** (the stamp-moat, R129) diagnosed as structural on 82–95% of all stamps and fixed at
source (Stage C v25, seam v7, driver v43), basins routed (R127/R128/R130), continents split (R126), and the
author hand-drew the fjord compositions for all five fjord sheets (R133), which became the `-b1` controls.

**Era 5 — the incident window this audit was ordered over (Oct 6–9, R138–R147).** The LP falls/raise and
mouth-recompute rounds (R138/R139/R144/R145), the KE bay/drainage and KT subordinate rounds (R140/R141/R143),
and the **KT exhaustive re-carve**: a 9,406-feature per-feature engine run that took ~63 hours of wall clock
across seven host crashes, completed all features green, and then **lost its merged output to crash-induced
file corruption** — before the diagnosis of that failure yielded glacial **v10**, which re-ran the entire thing
correctly in **17.3 seconds**. §2 itemizes every failure in this window on both sides of the ledger.

---

## §2. THE FAILURE LEDGER

### 2.1 Real host/hardware failures (evidence-backed)

| # | failure | evidence |
|---|---|---|
| H1 | **Twelve unclean full-system crashes in 14 days** (Sep 25; Oct 5 ×2; Oct 6 ×2; Oct 7; Oct 8 ×5; Oct 9) | Kernel-Power 41 events, System log. User-mode code cannot cause these. Several occurred on light-load days (Oct 5: JSON editing; Oct 6 11:07 killed the original session before any S13 compute). Frequency clearly rises under sustained load (Oct 8: six). |
| H2 | **Corrected hardware errors logged by the firmware** — PCI Express Root Port 0:0x1C, Advanced Error Reporting, Oct 5 and Oct 6 — **before the re-carve existed** | WHEA-Logger id 17 warnings. Candidate devices on that port: Wi-Fi AX210, Killer NIC, or the Kingston NVMe behind Intel VMD. If executable pages page in over a marginal link, it directly explains H3's signature. |
| H3 | **~800 transient process deaths during the re-carve**, dying 0.5–4.5 s into process life (during import, before engine code runs), with faults scattered across core system DLLs (python313.dll ×397, ucrtbase ×144, ntdll ×27, "unknown" ×187) and almost never in the compute libraries (numpy ×8, llvmlite ×2, scipy ×0) | Application Error 1000 records. 100% of retried features eventually passed; re-runs are bit-identical where checked (shim vs JIT proven `array_equal`). Transient, import-phase, module-scattered = data corrupted in transit, not a software defect. |
| H4 | **The Oct 6 crash destroyed the production Python's compiled packages** (numpy, scipy, numba, llvmlite, PIL vanished from site-packages; pure-Python survivors remained) | Verified against the Oct 4 PROVENANCE (which records numba 0.67.0 et al. present). Restored with the author's approval (R146). |
| H5 | Hard crashes also **zero-filled unflushed file extents** (NTFS metadata committed, data pages lost) — the mechanism behind the combine poisoning (M2 below) and at least one zero-length result file | Classic power-cut semantics; the empty result JSON and the 5.0 M-pixel zero region are the artifacts. |

Platform context: the CPU is an i9-14900F (Raptor Lake). Current microcode prevents *further* Vmin degradation
but does not repair silicon already degraded before it was applied. The project memory records random crashes on
this host from September, predating all of this work. **Verdict: the crashes are the host's.** Open hardware
checks the author can run: identify/reseat the device at PCIe 0:0x1C, an overnight memtest86 (and an XMP-off
pass), and if instability persists on clean memory, Intel RMA.

### 2.2 My failures (each: what, what it cost, root cause, status)

| # | failure | cost | root cause | status |
|---|---|---|---|---|
| M1 | **The per-feature re-carve architecture.** 9,406 engine invocations, each re-paying the ~10 s fixed-cost native pipeline for ~308 px of unique corridor work. The ~10.7 s/run "fixed cost" was measured and recorded before launch — the clue was on the table and neither the builder nor I asked what the marginal feature cost. | **~26–30 h of CPU, ~63 h of wall clock**, where 17.3 s sufficed (a ~5,000× waste). Also multiplied crash exposure (9,406 process starts = 9,406 chances for H3). | Inherited the prior round's per-feature preview pattern without analyzing the cost structure; treated checkpointability as the only architecture question. | Fixed: glacial v10 one-run contract installed, null-proven; per-feature harness retired to diagnostics. |
| M2 | **The non-crash-durable combine + deletion of its only recovery inputs.** The running merge was rewritten per feature via atomic-rename *without fsync* on a host whose crash habit was in the project memory; the fold-then-delete design erased the per-feature arrays that could have rebuilt it. Seven hard crashes zero-filled extents; min-fold preserved the zeros permanently. | The merged output of the entire 63-hour run — **100% of its final artifact** (the 9,406 per-feature JSON reports survive as audit; the carve knowledge survived; the array did not). | My own pre-launch review added the atomic-rename fix and explicitly reasoned about process kills — and did not reason about power-cut semantics, on a machine with twelve of them in a fortnight. | Fixed in process: fsync-before-replace rule recorded; "never delete sole recovery inputs while the fold is unverified" recorded; moot for KT (v10 regenerates in seconds). |
| M3 | **Launching 40 hours of compute with an unverified fold and an unchased anomaly.** The 3-feature validation showed `max_deepening ≈ 2,988 m`; the builder flagged it; I deferred it to "the merge review" and launched. The anomaly was in fact benign — but proving that *before* committing the compute was the correct order, and would also have surfaced M1 (the diagnosis that explained the anomaly is the same one that found the 308-px marginal cost). | The launch decision that exposed M1+M2. | Schedule pressure after the author's sign-offs; treating a flagged anomaly as a review item rather than a launch gate. | Recorded as a standing rule: flagged anomalies are launch blockers, not review items. |
| M4 | **The nested-launch reaping confusion (Oct 9 morning).** Relaunches made through a nested shell were reaped within a minute by process-tree cleanup; I read five of these as host crashes, burned ~2 h of the morning diagnosing "worsening hardware," and the watchdog's auto-relaunches were useless by construction. | ~2 h wall clock + a wrong interim signal to the author about the host degrading. | Didn't verify that the relaunch path produced processes with the same lifetime semantics as the direct path that had worked for days. | Fixed: direct-launch rule; watchdog converted to notify-only. |
| M5 | **The false `LOOP_DONE` marker.** My wrapper wrote its completion marker unconditionally at exit; a dry test invocation created a false "complete" signal that could have stopped the watchdog mid-run. | Minutes (caught immediately), but it was live for a window. | Sloppy exit-path design in a file I wrote quickly. | Fixed: marker written only on true completion. |
| M6 | **The depth-scatter over-specification (R145).** My brief told the builder to apply the width formula's γ-skew + ±20% *relative* scatter "to both bands." On depth's 25 m band, ±20% of the value is ±20–25 m — noise larger than the whole band: 43.5% of trunks pinned to the band edges, correlation 0.85 → 0.37. The first correction (drop γ) treated the wrong variable; the builder's isolation test found scatter was the culprit; pass three (linear, no scatter, per R136-2's own text) fixed it. | Two rejected full recomputes of the 118,580-feature LP control (~2–3 h of builder compute + review cycles). | I specified mechanism ("same as width") instead of intent ("correlate with length"); the ruling text itself only ever put scatter on width. | Fixed in r145c (staged); the isolation diagnostic preserved as a script. |
| M7 | **Review misses in the KE/KT rounds** (builder errors that passed my review): the confirmation-plate renderer had *no draw branch for tertiaries* — 72% of KT's generated content was invisible on every plate the author judged — and the carve-sampler could never select a tertiary. The author's "you didn't add secondaries or tertiaries" was the detection event. Related: R138's marker sweep matched only 37 of 4,441 stale numerics (the generated descendants were missed) until the R139 sweep caught the systemic gap. | One full correction round (R140-4/R141) and an author review spent on materially incomplete plates. | Plate review checked presence/legibility of what was drawn, not coverage of what *should* have been drawn; sweep review accepted the named-straggler framing instead of demanding an exhaustive query. | Both fixed (renderer, sampler, exhaustive join-chain sweep); "coverage, not just correctness" recorded. |
| M8 | **The L2-a2 extraction defect (R132).** The stroke extractor reduced each drawn component to its longest path, silently dropping the author's drawn branches; the author caught it ("you seem to have lost much of the branching structure"). | The ET sketch lineage (L2-a1/a2/a3) was discarded; though the author's chosen replacement (fresh marking plates, R133) proved the better workflow, the detection cost an author review cycle. | Extraction validated against coverage of ink *area*, not topology. | Fixed: full skeleton-graph decomposition + coverage audit (R132-2), used for all subsequent extractions. |
| M9 | **Environment trust after the reinstall.** No post-crash preflight of the production environment; the numba/numpy loss was discovered mid-task by a builder days later, after plates had been rendered through a borrowed ArcGIS Python and an identity-decorator shim. | A builder round partially blocked; the 53×-slow shim path; the discovery cost. | The post-crash catch-up verified files and hashes but not the runtime environment. | Fixed (R146 restore + verification); "preflight the interpreter after any host event" recorded. |
| M10 | **Latent engine contract bug shipped in v9 (caught in v10 review):** control npz keys were per-kind, so any future multi-feature control would have silently given every same-kind feature the same centreline. Not exercised in production (all v9 runs were single-feature), but it was headed straight for the production chain. | None realized; high potential. | The v9 review focused on datum/admission semantics, not the key contract's plurality. | Fixed in v10 (fid-keyed, with an explicit refusal path), null-proven. |

**Honest netting of the incident window:** the 63-hour run produced no usable array (M1+M2+M3), but its
diagnosis produced glacial v10, the 5,000× architecture correction, the junction-blending validation, the
hardware forensics, and the knob evidence — assets the project keeps. That does not excuse the losses; it bounds
them.

### 2.3 Compute accounting (the incident window)

| item | wall clock | outcome |
|---|---|---|
| KT per-feature re-carve (Oct 6 21:48 → Oct 9 12:35) | ~63 h elapsed; ~26–30 h actual compute; ~33 h crash/idle gaps (incl. ~16 h idle Oct 7 because nothing auto-resumed) | All 9,406 features green; merged array lost (M2); reports kept |
| The v10 replacement run | **17.3 s** | The usable KT carve, validated |
| r145 + r145b rejected passes | ~2–3 h builder compute | Rejected readings, kept as records; r145c staged |
| Morning-of-Oct-9 diagnosis of phantom crashes | ~2 h | M4 found and fixed |
| Environment restore + verification | ~0.5 h | R146 |

---

## §3. WHY THE TERRAIN STILL ISN'T DONE AFTER ~1.5 MONTHS

### 3.1 The target has moved — deliberately, and by roughly an order of magnitude

The uncomfortable core fact: **terrain WAS "done" once.** Heights v14 passed every then-existing gate and was
approved by the author on all eleven sheets on Sep 21 (R40), and the world was stitched. Then the author looked
at it at reference scale and raised the bar (R82/R93): from *reads-the-drawn-map heights* to
*Earth-reference-grade landscape built by real process models*. Everything since is the project attempting a
target ~10× harder than the one it hit — with the definition of done itself growing as the author sees builds:
the gate count went from a handful of invariants (v14 era) to the H1–H13 acceptance contract plus nine per-sheet
chain gates; the ruling count went from R40 to R147; the defect taxonomy from zero to D47. **This is not scope
creep by negligence — it is the chosen workflow (R29: derive-and-correct; the author art-directs by reviewing
builds). But its cost structure must be named: every "final" build is actually a probe that elicits the next
rules, so wall-clock-to-done scales with rule-discovery rate, not with compute.**

### 3.2 The seven structural causes, ranked by cost

1. **Late-arriving global rules invalidate finished work.** The fidelity spec (Sep 25) invalidated approved
   v14/v15. R94 (fjord uplands) rebuilt every fjord coast. R104-5 ordered "roll out, no more tuning" — and was
   followed, correctly, by R104-8, R105, R106, R106-2, R106-4, R107/R108 (the 1,100 m collapse re-ran nine
   sheets), each requiring refits of sheets already "final." **D47 (Oct 4) is the current instance: a structural
   artifact on 82–95% of all stamps means the F80 "final candidates" cannot pass the current acceptance contract
   (H13) at all — the eleven sheets must rebuild again** (with fixes that are now installed). Each global rule
   that arrives after a rollout costs roughly one full rebuild cycle (1–3 days of compute + review).
2. **Engine capability gaps are discovered experimentally.** The design-carry mechanism took four attempts
   (z_start seeding — dead; driver-stage forcing v42 — rejected on scale; glacial v6/v7 — right mechanism;
   v8/v9 — right datum). The W0.5 proof discipline (S13 plan) now front-loads these discoveries on windows; in
   S12 they surfaced after full-sheet runs.
3. **Validation is asymmetric: the author's eye is the real gate, and it fires late.** Combing, moats, "lightly
   and illogically carved," invisible tertiaries — all were caught by the author on plates after compute, not by
   the automated gates before it. Every such catch is correct and valuable; every one also means the compute that
   preceded it was spent producing a probe. Mitigation exists (window proofs, decision plates, like-for-like
   reference panels) and is now standard, but plate *coverage* failures (M7) undercut even that.
4. **Implementation-reading friction.** Author rules arrive as prose; the integrator's [PROPOSED] readings are
   mostly right, but each wrong one (γ-scatter on depth; the 4-vs-5 falls count; U7/U8; "5 km" width-vs-length)
   costs a cycle. The verbatim-quote + flagged-reading + easy-veto protocol keeps these cheap but not free.
5. **Infrastructure drag.** Twelve hard crashes in 14 days; three Claude session kills (one destroying the
   session + handoff + environment); the Temp-scratchpad exposure; ~33 h of crash/idle in one run alone. The
   post-crash recovery work (catch-up handoff, archive, environment forensics, restore) was necessary and real,
   and none of it advanced terrain.
6. **My process failures (§2.2)** — in this window alone, roughly three days of wall clock and several
   author-review cycles spent on things that were preventable at review time.
7. **Coordination overhead of the multi-agent, multi-session structure.** Builders deliver; the integrator
   verifies hashes, diffs, nulls; rulings are recorded; handoffs written. This discipline is why nothing has
   been *silently* lost in 1.5 months — but it taxes every cycle, and when a session dies the recovery cost is
   paid again.

### 3.3 Where the terrain actually stands against the goals (honest state table)

| goal/track | state |
|---|---|
| Eleven sheets at fidelity-spec quality | F80 candidates exist, all *then-current* gates green — but **known non-compliant with H13 (D47 moats)**; rebuild with installed fixes (C v25, seam v7, driver v43) pending the S13 pilot order |
| Fjord compositions (the author's central current concern) | **Authored for all five fjord sheets** (R133 drawings); controls built through R136/R141/R144/R145 geometry; **KT carve-proven end-to-end (v10, 17 s)**; LP/KE carve previews next; ET/AU await the uniformity pass |
| LP falls/raise/Carrand system | Authored (R138/R139), registered, control-staged; chain-input only — lands at the LP rebuild |
| Basin drainage / endorheic | **Complete as design**: every basin on every continent routed or ruled endorheic (R127/R128/R130); outlet realization pending the chain |
| Bathymetry | Deliberately queued behind the fjord rule (R117); front v2 ready; untouched since |
| World islands / Stage H / stitch | F81 + base stitch `20261001_b1` stand; the stitch will re-run after the land rebuild |
| The S13 final-terrain plan (W0.5 → W7) | W0.5 done; W1 done; W2 in late flight (compositions carved/previewed); W3–W7 (outlets, rebuild, rollout, acceptance) not started |
| Acceptance contract H1–H13 | Standing; cannot pass on F80 by construction (H13); designed to pass on the rebuild |

**The shortest honest answer to "why aren't we hitting the rules": the rules as they now stand were mostly
written *after* the last full build.** The current producers (C v25, driver v43, seam v7, glacial v10,
interiors v11, the -b1 controls, the routing ledger) are, for the first time, a toolchain that implements the
*current* rule set — nothing built before Oct 6 does, by definition. The remaining distance to "done" is one
disciplined pass of: knob pick → per-district sign-off → medium rebuild on the current chain → rollout → H1–H13
→ stitch → bathymetry — *provided the rule set holds still through it* (see §3.4-1).

### 3.4 What changes the slope

1. **A rule freeze per rebuild window.** The single highest-leverage change available, and it is the author's
   lever, not mine: declare the rule set frozen for one rebuild cycle (new observations recorded as the NEXT
   batch, as R104-5 intended), so one full build can complete under one definition of done. Every prior cycle
   that tried this ("no more tuning") was amended mid-flight — each amendment was individually right, and
   collectively they are why no post-spec build has ever finished under its launch rules.
2. **Window proofs against the CURRENT contract before any full-sheet compute** (now standing practice; W0.5
   formalized it — it caught the z_start dead end for the price of one window instead of eleven sheets).
3. **Fixed-cost awareness in every batch architecture** (the v10 lesson: measure the marginal unit cost before
   multiplying by 9,406). One-invocation contracts everywhere they exist.
4. **Crash-durable persistence as a host-specific standard**: fsync anything rewritten mid-run; never delete
   sole recovery inputs; flagged anomalies are launch blockers (M2/M3 codified).
5. **Plate coverage audits** — a plate must prove it *shows everything the control contains* before the author's
   eye is spent on it (M7 codified).
6. **The hardware**, which taxes everything ~1.5–2× in wall clock: the PCIe 0x1C check, memtest, XMP-off trial,
   and if confirmed degraded silicon, RMA or moving long chains to a stable machine.

---

## §4. THE COMPENDIUM — all terrain design rules, goals and author directions

*Consolidated index with ruling citations. The ruling files are authoritative; where a later ruling amends an
earlier one, only the current form is stated. [PROPOSED] marks integrator implementation readings the author has
not individually confirmed. Era-1 extraction rules that are fully absorbed into the current pipeline are
summarized.*

### 4.1 Prime goals and the fidelity specification

- **The terrain must read the author's drawn art** — stamps, circles, coasts are canon; generated detail
  elaborates, never replaces (R3/R5/R7 era; standing).
- **Reference-grade fine detail at continent scale on every sheet and world island before the topo locks**
  (the author's direction, S11-0d): mountains must not be "blobs"; texture/dissection at Earth-comparable
  levels, judged against real references (ETOPO; Norway for fjords; like-for-like windows — memory rule).
- **The 14-point fidelity specification** (recorded verbatim in `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md`
  §0) defines "complete"; with it: maximum detail, keep the heights and illiriac sharp relief, no diffusion
  increase, preserve everything with an audit trail (R93).
- Drawn feature paths are **general direction only** — real courses meander in natural S-curves following the
  geography, on ALL sheets (R25-4); the author's strokes are **rough trend-line guides**, with the system's
  freedom exactly: number/placement of secondaries+tertiaries, and shapes/carve along the trend lines (R131,
  R136-3). Everything else (trunk count, placement, mouths, topology) is the author's.
- Rounded authored numbers carry **±3% variance** (R23, standing).

### 4.2 Physical constants and global caps

- **Maximum sustainable peak: 8,424 m** — the gravity relief ceiling ×1.10 illiriac rock strength; THE ONLY
  hard summit cap (R135-1; CEAROI_V3_CONSTANTS, author-locked). The R22 tiers were GENERAL design heights, not
  caps; base-rises lift summits with them; ranges are never squashed; if the cap binds, present terrain +
  habitability implications (ice line ~2,500–3,000 m, R112/R135).
- **No sea cliff above 1,100 m** (illiriac; world constant, R107) — enforced by the collapse pass on all sheets.
- Ocean mean depth 3,834 m; deepest trench −12,000 m (R43, canon). Canon land 155.29 M sq mi = 28.96%, lakes
  counted (R108).
- Illiriac terrain character: sharp relief is kept (erosion constants K×0.75, S_c 45°, R24); airship pass
  limits per R15.

### 4.3 Mountains, ranges, lones, passes

- A mountain stamp is mountain in full; lower-slope colour is artistic (R7). Ranges come from the author's red
  circles (60% in / 40% out); complete separations are passes, enclosed gaps are valleys; hills inside ranges
  stay hills (R7). Circle margins are foothills/hinterland (R91); range types re-ruled per range (R88-era,
  `range_types_ruled_20260925_v4`).
- Lone mountains: four tiers 60/25/10/5% with caps 3,185/3,800/4,300/5,000 m (R22); every lone above its
  surroundings (R100); one summit per lone (per-cell targets under raises, driver v43); specks exempt from the
  spike gate (R104).
- **Passes are detailed broad saddles with a PROVEN route** (R100); pass complexes take ramps where the frozen
  proof needs them (v24-era); the proof thresholds are frozen (R102).
- **Mountains sit ON and ABOVE raised surroundings** — bases ride the raised base, foothills grade continuously
  into the plain/upland; no ring-valley moats (occasional moat forgivable as a geological oddity) (**R129/D47**;
  fix: Stage C v25 + seam v7 + driver v43; H13 gates it on rebuilt sheets).
- Dissection per region kind, calibrated on windows (R104); texture: uplift noise crumples — start-relief +
  erodibility noise keeps hierarchy, gated by the coherence probe vs ETOPO (memory/standing); the small-cell
  case for sheets with sub-km cells (driver v31/v33; D30–D33 lessons).

### 4.4 Hills, rough country, regions, plateaus

- Hills/rough/badlands are VARIANCE on the local mean: ±100/±150/±200 m, random; base means near major ranges
  may reach ~1,500 m (R19). Elevated interior plains 800–1,500 m (R23).
- Continuous lone-cluster uplands with 1–3 feature systems per rough area; the **28-region regional schedule**
  ALT-1…SI-3 (R100), regional envelope 60 km (R102), region kinds/tilts per R103; the whole LP-3-era district is
  the R94 upland (R125).
- Hill regions are carved for real on every sheet (hill headroom, driver v32; R106); plateau hills ride the
  plateau fit (D27 fix, driver v16/v18).
- Canyon systems: two seeded in ET's northern plains (R99); canyon edges blend (R100); canyon plateaus rise from
  a regional apron (Stage C v15).

### 4.5 Islands

- **The island plateau contract** (R100): 3,000 m max; majority of large islands 2,000 m; 30–60% plateau cover;
  10/40/50 busy/medium/low split; 150,000 km² exclusion retired; 20–25% of eligible islands keep the
  lower-detail/lower-relief treatment (R104-7); islands without drawn mountains cap at 2,000 m (Stage C v14);
  mid-mountain-island overrides per R101. Cliff share on islands 20% (R96). Island areas remeasured canon
  (`island_areas_20261001_v2`, R107).

### 4.6 Fjords (the largest current rule set)

- **Every fjord coast is a raised upland** (R94, extended by R95): mean 2,000 / peaks 2,500 m at centre; 1,500 /
  2,000 m a third out; 700 / 1,000 m at the ends — carved to the Scandinavia references. Sheets: LP north coast
  (+LP-3, R103), Kethara, Kal Torith, AU-south ×3, ET's district; Sironia/Maris none (R104-6).
- **The 40% fjord rule runs before bathymetry on every fjord coast** (R117); fjord detail judged against the
  Norway reference, Kethara deliberately MORE detailed than LP (R104-8/R104-9).
- **All fjord-district compositions are AUTHOR-DRAWN** on marking plates (red = main fjords, orange = branches),
  elaborated by the system with organic bends and subordinate branches (R133, R131). The drawings returned for
  all five sheets are the `-b1` controls.
- **Geometry contract (R136-1):** every stroke terminates ON the shoreline; mouth widths 1–15 km correlated with
  size; branching scales with trunk length.
- **Depth contract (R136-2, amended):** drawn trend-line mouths 100–125 m below the RECEIVING water, correlated
  with drainage; computed-canyon primaries at the sea snap to 100 m; **junction continuity** — a branch's mouth
  depth = the parent's depth at the junction, then backgrades (supersedes any all-branch −100 m reading);
  backgrade 5 m per 8–15 km; U cross-section, sharp floor, 10%-of-local-max per 10 m from shore reaching max at
  100 m — **except R147: where narrowness and cliff height dictate a sharper drop to max depth, it is allowed**.
- **Mouth depth/width rank variable = the MAIN TRUNK's LENGTH** (R145); width keeps γ-skew + ±20% scatter
  (R136's width clause); depth is linear in rank, no scatter (R136-2's own text; the r145c record).
- **Subordinate density curves:** KT — middle 25% of the band 0.75–1.0× measured Norway density, flanking 25%
  each side 0.6–0.8×, outer 12.5% each side 0.25–0.5×, modulated by drawn density (R141). **LP capped by the
  same curve** along F1–F5 (R144), realizing R135-2's "densest on LP-F2/3/4"; KT/LP subordinates are
  system-generated (the author drew trunks+main branches only, R135-2).
- Kethara: fjords intersecting lakes trim or re-route; **KE_trunk_354 = lake 1's drainage fjord, KE_trunk_573 =
  lake 3's — ACCEPTED** (R134, R143).

### 4.7 Lakes, channels, waterfalls, the Carrand system

- Lakes: L3 carries SURFACES only, one level per body (R11); reviewed bodies interior freshwater, sealed; level
  = surrounding-land mean − 35 m; channels make the staircase (R12). Great-lakes rule and named LP lakes per
  R15/R16.
- **The Carrand 4-lake system (LP): all four feeding lakes' plains ≥ 500 m** (R138; Carrand +415.5 m, Saral
  +212.6 m measured); the retaining strip was an artifact, not canon; **the outlet channel drops ~400 m to sea
  level in FIVE stepped dramatic falls** [PROPOSED 150/120/60/40/30 m + plunge pools], **steps 1 and 2 isolated
  by stretches, steps 3–5 clustered** (R138/R139); over two dozen authored strokes drain into the northernmost
  lake; the waterfall channel connects ALL the system's lakes to the NE sea (R137). Chain-input only.
- **Kethara's northernmost lake is a BAY**: a 5 km channel at the narrowest land point (measured crossing
  3.865 km; depth 100 m [PROPOSED]) (R140-2); **every other KE lake drains to the shore terrain logic dictates**
  (R140-3/R143).
- Two LP clear-sea boxes (A and B; C was paste residue) become open water — a land-mask chain input (R135-3).

### 4.8 Drainage, basins, endorheic, rivers

- **Every indexed basin on every continent is routed or ruled endorheic** (R127 verbatim directives; R128
  corrections; R130 closes). **The kept endorheic set:** Altruëasia C49, C1, C38, C35 (+ALTB); Kal Torith C22;
  Kal Ushar C6 (salt); Karas Guran C3; Kethara C3; Palantine P2 (+5 Riftlands exemptions); Maris C1; Sironia C1;
  NONE on Ela Tarëm, Lishan, Ulthwain, Arisca. Polnaria moot (ice cap). Balanced-endorheic basins carry the
  balance obligation; salt lakes/marshes only where named (R117-9/R127).
- Lishan L4 drains both ways split at its internal divide (R128); U8 → the hooked bay (R130/R142).
- Super rivers: ET ≥ 1, KG ≥ 2, LP ≥ 1 (R97); riftlands/Riftlands rules per R15/R35 (hard canyon 1/3 rule);
  undrawn-lake drainage per R35; drainage integrity: hybrid breach-fill, sanctioned basins only (D29 recorded).
- Continents: LP = Lishan (west) / Palantine (east); AU = Ulthwain (west) / Arisca (east); authored yellow split
  lines authoritative; 14 continents total (R126).

### 4.9 Coasts, cliffs, reefs, sea, bathymetry

- Coastal cliffs on 3–5% of coastline, 100–300 m drops (R23); cliff shares: islands 20%, KG/KE 10%, KU 15%
  (R96). **Water-facing cliffs are not all sharp**: >50 km cliffs get seeded graded patches (~5% of length at
  50–250 km, ~10% at 250 km+) (R106-4). Isolated spikes graded (R110).
- **The seam rule (R106-2):** plateaus and cliffs grade into the land; at most 10–15% of an interior join
  extreme; Pantal the example. Stamp-upland seams graded (seam v7, D47).
- Reefs on the Eversummer / Solis / Kyvan / Isles of Fain / Farhold chains (R107); reef rule A; widths 4/10/18 km
  varying with warmth, depth, island size, type; some Solis barrier reef (R109/R116).
- Bathymetry: after the fjord rule (R117); trenches on ruled segments, B3 deep west 12–35°N, B7 Boreal spared
  (designed northern sill habitability feature, R45); B10 exact deepest point (R115/R116); shore feathering per
  Stage G; Titha's V is a bay with narrow inlet (R109); LP's R13 fjords opened by mouth cut + delta stitch
  (R116).
- The Minith throat is authored exactly (R42); marine registry anchors (hotspot Farhold, arcs Fain/Deep
  Channel/Sana Ger, CB-01 Lishan-under-Palantine) stand (R42-R45).

### 4.10 Polar

- Progressive polar flattening 15% at 84.9N → 0 at 55N; Polnaria uniform 20% (R8/R6); poleward of +84.375 is
  ocean on the OLD grids — **±84.375° is an Inkarnate export artifact, not canon; new CRS/grids span full ±90°**
  (memory/standing); southern flattening 15% at 75S → 0 at 60S (R15); no ice below ~2,500–3,000 m on Titha's
  young shield (R112).

### 4.11 The acceptance contract and gates

- **H1–H12** per `CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md` (each threshold marked RULING / IMPLEMENTATION
  READING / PROPOSED) **+ H13** (the moat detector, R129-era: ring minima below the surrounding upland flagged;
  allowed only as listed oddities) — **H13 can only gate REBUILT sheets**.
- The nine per-sheet chain gates (ceiling exceedance, one-summit, pass proofs, flatness, etc.) with the frozen
  proof thresholds (R102); glacial gates (protection/outside-domain bit-exact, only-lowering, lone summits kept,
  land above sea); the W2/W5 locality rule (corridor + 2 km; no coherent outside component > 200 cells or
  |median| > 25 m [PROPOSED]); integrity churn judged on aggregates (D29).
- Cross-section steeper than the R136-2 formula is NOT a defect where narrow/high-cliffed (R147) — reported
  descriptively.

### 4.12 Process and working rules (author-ordered)

- **Ask before any Opus work; Sonnet ≤ 5 via pinned agent definitions; lowest capable model; fresh scoped
  builders; the integrator designs, Sonnet agents run compute/checks from written runbooks; the integrator
  alone edits root files** (R115-4, R117, R118; memory).
- **Installs are requested, not made** (R15-11, R119-2); numba 0.67.0 approved (R24); the R146 restore repaired
  the approved environment.
- Every producer runs through tracked-run provenance; registry refreshed; scratchpads archived with catalogues;
  bit-exact null paths for every new producer version; one lever at a time; never adopt a lever on one metric
  (memory/R73-1).
- **Author plates carry locator, scale, lat/lon, legend, and the question; ask only authored/art choices;
  compare like-for-like windows** (R117; memory). Rulings record the author verbatim; implementation readings
  are flagged for easy veto.
- The order of work: medium update → fjords carved → bathymetry → GIS conversion → final layers/tuning (R120,
  standing); defects on rolled sheets recorded, not fixed, unless the author asks (R104-5).

---

## §5. CURRENTLY AWAITING THE AUTHOR

1. **The `mouth_admit_margin_m` knob** — the one open design input on KT: default 5 m leaves mouths near 0 m
   against −100…−122 m targets (evidence on the staged v10 profile plate). An A/B/C comparison (5/15/50) costs
   ~17 s per variant on demand.
2. **The per-district "carve this in the pilot?" sign-off** on the staged fresh plates (KT now with real v10
   evidence; KE corrected plate; LP falls schematic + density evidence; ET/AU standing).
3. Standing veto windows: the five-step falls split, the bay channel depth (100 m [PROPOSED]), the long lake-5/6
   KE routes, the LP coast-axis proxy and modulation formula [PROPOSED]s.
4. The hardware checks (§2.1) — the author's hands, not mine.
5. Whether to adopt **the rule freeze per rebuild window** (§3.4-1) for the coming medium rebuild.

*Everything in §2.2 is recorded against me in the rulings where it happened (R139, R144, R145, R146-2/3/4); this
document consolidates, it does not soften.*
