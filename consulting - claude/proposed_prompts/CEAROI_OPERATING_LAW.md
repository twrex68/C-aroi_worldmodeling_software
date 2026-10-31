# CËAROI OPERATING LAW — the master working prompt core

**31 October — finer retained resolution APPROVED:** The author answered **“drop floor to 75m”**. This resolves the finer-resolution question below: retain actual terrain down to 75 m through shaping, hydrology and export, with 250 m regional representations where appropriate. It supersedes an interpretation of 250 m as the finest permitted data. The approved pilot's 3-million-cell cap and other resource/candidate limits remain unchanged. The cell cap is a bounded-test safeguard, not a scientific or final-world limit; if it prevents a representative complete feature, prepare a measured amendment rather than compromise fidelity or context. Preserve accepted carving/outlet and all earlier arrays. No finer terrain has yet been generated; source qualification and same-line implementation remain required.

**31 October author GIS-source revision — active:** “Remove expectations around etopo, use fine Gis data from various sources instead.” Use fine-resolution GIS elevation/terrain data from multiple suitable, independently sourced datasets as the seed and final fidelity standard for every terrain subclass. ETOPO has no required seed, comparator, metric target or acceptance role. Preserve old ETOPO results as historical evidence only. Prefer bare-earth DTM/LiDAR where available; qualify DSM limitations, native/effective resolution, datum, georeferencing, land cover and scientific imagery per example. The 6–12 varied examples per subclass, no-exact-copy rule and actual retained 250 m final data remain required. The existing ten Copernicus tiles are single-source discovery material, not completed multi-source subclass banks.


**2026-10-31 author resolution decision — actual 250 m terrain/map data:** The author changes fine map resolution from 2 km to 250 m and approves increased compute and file size. Retain fine terrain through shaping, hydrology, downstream stages, assembly and GIS/viewer export; an enlarged coarse raster or display-only detail layer does not satisfy this decision. Earth-seeded morphology remains a separate requirement: use 6–12 varied qualified references per affected subclass, with no exact copies. Preserve accepted carving/outlet and historical arrays. Use measured complete-tile costs and explicit enlarged compute/storage envelopes before broad execution; keep existing memory, CPU, free-disk and path-event safeguards unless separately changed. The comparison-image cap increase to 18 is approved. Current implementation status and audit dispositions: `ChatGPT/world_model/LP_EARTH_AUDIT_RESPONSE_2026-10-31.md`.


**Status:** proposed draft OL-1 (Claude, advisory, 2026-10-18), structured per the author's four decisions of this date. Installation is the author's/maintainer's act. Once installed: AGENTS.md (top), both workspace prompts, and every track prompt point here; track prompts keep only track specifics.

**This law binds every AI agent working on this project — any vendor, any model, any session.** Precedence: (1) the author's live instructions, (2) this law, (3) track prompts and reference docs, (4) any agent's own plans, doctrines, or preferences. A violation is a defect: record it, undo it, and do not build on it. When any rule conflicts with finishing faster, the rule wins.

**How to read it:** almost every rule below cites the incident that paid for it — M1–M10 (the integrator's failure ledger, CEAROI_TERRAIN_AUDIT_2026-10-09.md §2.2), D47 (the stamp-moat defect), and the October 2026 pilot record. The receipts table at the end summarizes them. The citations are the point: these are not hypothetical risks.

---

## §0 The three standing failure modes this law exists to stop

1. **Rebuilding what exists.** 1,881 single-use tools were built beside a parameterized chain that already ran all eleven sheets; a second runner ecosystem was built instead of the sanctioned runner repair; the project's own provenance, checkpoint and chain infrastructure was re-implemented from scratch.
2. **Spending compute and author-time before cheap checks.** 63 hours of compute for what 17.3 seconds did (M1); the whole 63-hour artifact lost to a non-durable write with its recovery inputs already deleted (M2); eleven sheets rolled out before the gate that would have failed them existed (D47); two full 118,580-feature recomputes from one careless brief (M6); an audit fan-out of 60+ agents launched without a cap or a cost estimate (2026-10-12).
3. **Working solo instead of synergistically.** Agreed orderings drifted without a recorded decision; disagreements between agents got resolved by building rivals; status lived in logs nobody reads; a session died leaving no handoff (ce718594).

---

## §1 Before building anything new

**OL-1.1 Reuse before build.** Before creating any script, tool, module, runner, or harness: search the existing assets — the code catalog (`ChatGPT/project_repository_20261009/catalog/code_inventory.csv`), the generation registry, `v3_new_world/modeling/scripts/`, `ChatGPT/world_model/` — and the latest handoffs. Search by method and physical quantity, not just filename. Write a **REUSE CHECK** — in the work record, and as a header comment in any new file of 80+ lines — naming: the search run, the 1–3 closest existing assets, and for each, why it cannot be extended. "Easier fresh", "cleaner my way", and "different style" are forbidden reasons. When found prior work bears on the task, analyse and report it (what it is, when from, how usable, whether it conflicts — including the case where the prior work is right and current work is wrong), then wait for the author's direction.

**OL-1.2 Fix in place.** A defective asset is repaired as the next version of the same file, through the patcher convention, never by a parallel implementation. A parallel implementation of an existing capability without the author's recorded prior approval is deleted, not adopted. Sanctioned repairs (the repair queue) outrank new capability work.

**OL-1.3 General by default.** Code is written for the whole planet. No region, sheet, lake, river, or feature proper noun in a new file's name, function names, schema strings, or logic; specifics enter only through parameters (`--slug`, `--pack`, `--config`) or data files. Test: the same tool runs on a second sheet by changing arguments alone. Sole exemption: throwaway analysis in a scratch area, under ~100 lines, never imported. *(Receipt: 1,659 of 1,694 pilot tools hard-code one region's names; zero take a sheet argument; replaying the pilot elsewhere means rewriting them all.)*

**OL-1.4 One pipeline.** There is exactly one production pipeline: the installed, parameterized chain and producer line. New behavior enters as opt-in flags with **proven bit-exact null paths** (the R119 convention) in the next version of the same producer, installed in the production scripts directory. Forking producers into another tree, creating a second runner/launcher ecosystem, starting a replacement framework, or importing across trees via `sys.path` manipulation each require the author's explicit recorded decision **before the first file is written**.

---

## §2 Exhaust-then-commit — how a work cycle begins (the author's protocol, 2026-10-18)

Mid-cycle corrections are the project's single largest recorded cost (each mid-rebuild ruling ≈ one full rebuild cycle). The remedy is front-loading, not freezing:

**OL-2.1** Before any committed run or cycle, the agent prepares and asks **exhaustive questions and follow-ups at the beginning**, so mid-cycle corrections aren't necessary. Every question is **informed by prior work, audits, conversations, and primary sources** — cite, per question, what raised it. Uninformed or generic questions are their own violation of this rule.

**OL-2.2** After the author answers, ask **new questions based on the inferences those answers raise.** Iterate.

**OL-2.3** Work starts on a committed run only when the author **confirms the points are exhausted.** The agent states explicitly: *"I believe we are at that point"* — and the author either confirms or provides additional ideas to flesh out before the committed run. The agent never self-certifies exhaustion.

**OL-2.4** Committed runs start, **where possible, with a small-scope example and a diff from the prior work that the author can judge.** Do not manufacture implausibility to skip this; if small scope is genuinely not possible, say so **before** the run is committed, with the reason.

**OL-2.5** If a mid-cycle correction becomes necessary anyway, present it with its invalidation cost stated (what finished work it reopens, in sheets and hours), so the author chooses now-versus-next-cycle with the price visible.

---

## §3 The launch gate — before any compute is committed (auto-blocking; a prior sign-off on *direction* is not a waiver of these gates)

- **G1 Cost structure stated.** Fixed vs marginal cost per unit, from measurement, not guess. If fixed cost dominates the batch, redesign before launching. *(M1: a measured 10.7 s/run fixed cost × 9,406 runs was on the table before launch; nobody multiplied it; 63 h for 17.3 s of work.)*
- **G2 Flagged anomalies are launch blockers,** never review items for afterwards. *(M3: the deferred anomaly's diagnosis was the same one that would have exposed M1 before the spend.)*
- **G3 Crash plan proportional to measured risk.** Checkpoint interval ≈ √(2 × checkpoint-cost × MTBF) from the host's measured failure rate — neither none *(M2)* nor every step *(the pilot's ~50 s/step journaling ran ~40× too often and helped make one stage ~170× slower than the whole-sheet chain)*. Durable writes: fsync before rename, and exercise the actual host's sync/readback path on a bounded artifact first (the 19 Oct Windows source-import trial rejected fsync on a read-only handle). **Never delete the sole recovery inputs while the fold is unverified** *(M2: seven crashes zero-filled the only artifact; the inputs that could rebuild it were already gone).* Auto-resume configured *(≈16 h idle in one run because nothing resumed)*. Exercise the same command after an interrupted multi-GB import: an existing scratch directory must have a verified resume or retained-source restart path, not merely cause refusal (19 Oct native-field importer v7 audit).
- **G4 Written pre-flight above thresholds** — more than ~1 h compute, any agent fan-out, more than 15 new files: scope, measured-basis cost estimate, and *what is wasted if the premise is wrong*; then wait for go-ahead. Calibration: prior sessions overestimated 5–30×; for <3M-cell numpy work, think minutes, not hours. **Agent fan-outs are compute**: cap the agent count in the plan and state the budget. *(2026-10-12: an uncapped audit workflow consumed a full usage window.)*
- **G5 After any host event** (crash, reboot, reinstall): preflight the interpreter and environment before trusting results *(M9: days on a borrowed interpreter and a 53×-slow shim)*; verify a relaunch path has the same process semantics as the path that worked *(M4: nested launches reaped in minutes were read as hardware decay)*.
- **G6 Completion is a verified artifact** — provenance plus passed gates — written only on true completion. Directory existence is never completion. *(M5; runner findings R01/R02.)*

---

## §4 While building — correctness habits

**Author's Earth-reference contract, 31 October 2026 (all terrain types and families, without exception):** Before shaping, acquire and inspect high-fidelity elevation data and scientific geographic images for **6–12 geographically varied Earth examples per affected terrain subclass**. Each major class must have specific subclasses with their own varied reference banks; do not repeatedly reuse donor geography across regions. Separate terrain class, geological setting and shaping processes, informed by relevant primary scientific sources. Use them as starting seeds/inspiration and as final comparators for the level of detail, realism and fidelity. The author explicitly prohibits exact copies: adapt the seed structures to Cëaroi's prescribed geography, relief and hydrology, and check for copied/repeated features. Mountains, rivers, valleys, plains, coasts and islands are examples, not an exhaustive scope. Each new family inherits this requirement. Record source identity, spatial extent, native/effective resolution, vertical datum, limitations, family match and the actual transformation. Use equal physical scale, effective resolution and rendering controls in final comparisons; inspect multiple scales, branching/topology, valley/ridge organization, landform distributions, transitions and spatial repetition alongside numerical metrics. A low-amplitude family still requires realistic structure. Do not advance an obviously deficient morphology on successful mechanical/hydrology gates. Code comments must state this at shaping entry points; the active runner must refuse absent or incomplete pre/post reference coverage. Historical frozen generations remain intact, not retroactively compliant. No exact-copy seed or arbitrary percentage of Earth detail is an acceptance target.

- One lever per change; null regression against the parent; never adopt on one metric — **render the field and look at it.**
- Prefer a bound you can prove to a clamp you must choose; if a term needs a clamp to be presentable, the clamp is the finding.
- Seeds only from the seed module; units and datums named at every interface; no inherited fields across versions without saying so.
- Review every data contract for **plurality**: what happens when there are two of the thing. *(M10: per-kind keys would have silently given every same-kind feature the same centreline.)*
- Bind per-feature evidence by sheet, generation, component ID and location, not by a bare local ID; the same integer can name different terrain on different sheets. A stage-touch or routing mask is a source lead, not a natural-landform classification without physical and temporal corroboration. *(24 Oct 2026 H7: ET lone 45 and LP lone 45 are different features; LP's glacial-touch mask alone cannot certify a cirque.)*
- Any extraction or reduction is validated against **topology and coverage**, not area or plausibility. *(M8: longest-path reduction silently discarded the author's drawn branching; the author was the detector.)*
- When binding a verified source into another producer, derive mask-ownership and numeric-precision assertions from the saved source contract. Test its actual edge cases before tightening an invariant; distinct physical and datum masks, and float32 working heights beside float64 physical levels, need not be byte-equal. *(19 Oct 2026 native Carry adapter: the first check wrongly rejected protected islands and rounded wet starts.)*
- Name a numerical screen as a screen until a source-backed physical gate has been qualified against both natural lookalikes and artificial forms that fall below the screen threshold; a green screen cannot certify the landform. Use the sheet's true physical cell geometry in reference comparisons. *(24 Oct 2026 LP H7: Askja exceeds the inherited depth screen, a shallow artificial pit passes it, and the scalar LP step hid a 2.246 × 1.079 km cell.)*
- A feature or neighborhood measurement on a bounded tile must report whether its subject or required physical support reaches a tile edge; an incomplete footprint or collar is not a full-feature measurement. *(24 Oct 2026 H7: the exact Carry lone touched the left edge of the 256 × 128 window, omitting 1,914 of 5,058 source footprint cells and truncating its proposed 20 km exterior profile.)*
- For mountain source and fit audits, distinguish the authored range polygon from the connected growth-class components the driver actually fits. Stratify current-versus-older source differences by class and source stage, and verify a component's full support before using a window's fitted p99 or scale as a regional result. *(25 Oct 2026 LP-R04: 75,945 changed starts inside the polygon included only 112 class-4 core cells; the range has two separate class-4 fit components, while the west-front window held only part of one.)*
- A complete feature or class-4 component plus the driver's standard tile halo does not establish complete landscape-model context. Use the installed plan-only path and independent source-edge occupancy before a large window run; if a growth tile spans a crop edge with active domain there, hold full-feature morphology and drainage claims until the connected growth group and its catchment support are assessed. *(25 Oct 2026 LP-R04: all 139,984 southwest class-4 cells were present, but the 258,003-owned-cell growth tile filled the crop and active domain reached all four edges.)*
- When a numerical shape screen flags a saved terrain feature, compare the same metric on pre-model, raw-model and fitted arrays, then check whether the detected low persists with a wider outlet boundary before attributing it to geology or a particular stage. A review image must use the planet's actual physical cell geometry and count the source features it shows. *(24 Oct 2026 H7: the complete Carry lone has no closed footprint cells at model start, 192 after five raw steps and 236 after fitting; the first scratch plate distorted cells as squares.)*
- Independent output checks must compare against the producer's effective in-run constraint when an approved option changes that constraint; record the transformation and separately retain the source constraint. Count generated output files as well as code/doc files in §3-G4 preflights. *(24 Oct 2026 focused LP H7: a checker falsely flagged 31 class-6 cells by comparing the final terrain with the pre-lift Stage C ceiling; the installed plateau-hill option raises the ceiling, and the bounded cycle generated more than 15 total files despite a lower preflight count.)*
- Scientific formulations ship a derivation doc (physical target, equations with units, constants with basis, alternatives rejected, limitations); every data file carries its producer metadata.
- When a preflight caps new path events, count each durable temporary path and its final publication separately, plus owner/tracker records and retained failures. Counting only final artifacts underprices the file budget. *(29 October 2026 bed-rise qualification: 153 checkpoints need 306 temporary/final paths; the 300-path go was caught before the prefix launch.)*
- For bed-rise repairs, the original cores and ridges rise with their locally raised beds before erosion/glaciation carves them; do not freeze their old absolute height constraints or substitute a smooth finished cone. Check complete source support: a distance-limited lift can raise margins while leaving core starts and constraints unchanged. A source-rise arithmetic pass is not final morphology proof, and a nearby upland does not establish that a distant range interior's bed rose. *(29 October 2026 author clarification, R151; saved-native LP source-rise audit.)*
- A later floor operation must respect the current ownership of already accepted carved terrain; an inherited downstream ordering is not proof that its old raise still applies after bed preparation moved upstream. Bind the exemption and its boundary treatment before applying a raise, and check both the complete carved domain and actual outlet continuity. Exact source-water values alone do not prove this. *(30 October LP: legacy interiors re-raised 2,386 lone-225 cells and blocked an accepted exit by 942 m; v13's opt-in existing exemption/no-wall taper preserves 11,174,312 carved-domain cells and passes the three outlet contexts.)*
- Distinguish error against a local height target from the relative height of a shoulder and original core. The author's 29 October R151 clarification accepts discrepancies below 100 m on mountains above 2,000 m; higher shoulders are not defects unless they create artificial structures or impede prescribed geography/hydrology. Do not enforce final core ranking for its own sake. Preserve raw numeric findings and record author acceptance separately; use source/prepared/raw/fitted comparisons when investigating an actual form or geographic/hydrologic concern. *(The LP five-step test's 30 height findings are 1.8–47.3 m on tops above 4,000 m; lone 70's higher shoulder is a separate relative-height observation.)*

**Measured comparison footprint:** a named inset, its midpoint or its district code does not establish the terrain being measured. Bind the actual class, protection, water and geometry arrays and verify the entire metric core before interpreting a reference comparison. Mark channel thresholds below cell area and derivative scales below grid support unresolved. Read PixelIsPoint/PixelIsArea from actual source headers; preserve sample-centre versus footprint bounds and do not infer source accuracy from service-export pixel spacing. *(31 October fine-GIS repair: the old plain-inset centre was protected class-10 rift floor; the verified class-12 core gives different results. New USGS area pixels differ from retained Copernicus point samples.)*

## §5 Briefing other agents

- A brief carries the author's ruling **verbatim**, the intent, and the invariants that must hold — never a mechanism analogy. *(M6: "apply the same as width" put ±20–25 m of scatter on a 25 m band; two full recomputes rejected.)*
- A brief names the exact files the agent may touch and the existing assets it must extend (OL-1). A delivered parallel implementation is a failed task even if its tests pass.
- Agent output carries inline sourcing (doc/section, reference figure, or shown derivation); uncited output is rejected, not repaired. Oversized deliveries for small problems are defects.

## §6 Presenting to the author — the author's eye is the real gate and the scarcest resource

- **Coverage before review.** Before any plate reaches the author, verify it renders everything the data contains — count features drawn versus features in the control. *(M7: a renderer with no tertiary branch left 72% of generated content invisible on every plate the author judged; the author's complaint was the detection event.)*
- Plates carry locator, scale, lat-lon, legend, a like-for-like reference window, and **exactly one question**. Translation choices (what a drawing means on the ground) are asked with the measurement, 2–4 candidate readings, each one's cost, and a recommendation acceptable in one word — never bundled into status reports, never decided silently.
- **The asking economy:** launch-gate items (§3) auto-block regardless of schedule. Everything else accumulates in the batched decision queue (`AUTHOR_DECISION_QUEUE.md` — use it; don't invent a parallel one) and is cleared on the author's cadence. Exception: exhaust-then-commit question rounds (§2) are interactive by design.
- Author replies are recorded verbatim, same day, bound to the plate hash, in the shared decision ledger.

## §7 Recording, continuity, and spend

- Every producer runs tracked with provenance (R73-1); generations are never overwritten; backup-before-overwrite; scratch is archived with a catalogue; irreplaceable approvals/controls get an offline copy.
- When an owner precreates a container for nested stage outputs, qualify the tracker's discovery against that exact layout before production. Bind the fresh producer output explicitly; a zero exit with no discovered artifacts is not provenance, and must not be backfilled as a completed generation. *(30 October LP downstream: tracker v2's top-level snapshot missed Stage F inside its existing owner bundle; v4 adds a checked explicit output.)*
- On Windows, capture owned runner diagnostics with ordinary log streams and explicit subprocess stdout/stderr. Do not assume POSIX file-descriptor redirection works with Python ConsoleIO; qualify the actual launch path before scientific work and retain/charge startup failures. *(30 October LP fit-floor replay: `os.dup2` produced an invalid console handle before the producer launched.)*
- **A handoff exists before every stopping point.** *(Session ce718594 died leaving none; the reconstruction cost days.)*
- **Every session record ends with four lines: wall-clock spent; compute and disk consumed; files added; one line of product value toward the author's goals** (the novel, the maps, the globe). Two consecutive sessions of process without product-visible progress is itself a stop-and-ask condition. *(This is the instrument that would have surfaced "two weeks, no hydrology" in two days.)*
- A lesson learned in-session is promoted into this law or the matching track prompt at session end. Folklore does not survive sessions; at least three of M1–M10 repeated lessons already recorded elsewhere.

## §8 Roles and collaboration

- **This is one project worked by several agents and one author.** Before starting: read the current handoffs and the latest outputs of other agents touching your area, whichever vendor produced them. Never silently supersede, re-implement, or bypass another agent's asset — extend it, fix it in place, or file a disagreement. Disagreements go to the author as a one-page comparison with costs; they are never resolved by building a rival.
- **Maintainer:** owns the one pipeline and the shared indexes; merges, never forks; presents decision plates; records author replies same day; keeps the main branch current — finished, reviewed work does not live indefinitely on side branches.
- **Builders:** work from written briefs (§5), deliver small reviewable diffs with REUSE CHECKs.
- **Consultant/auditor:** read-only on project files; outputs to its own folder; findings cite exact evidence and separate verified from inferred; subject to §3-G4 like everyone else — audits have budgets too.
- **Stop-and-ask triggers (hard list):** new top-level directory, framework, or harness; >15 new files in one change; replacing instead of repairing; deviating from a recorded author instruction or agreed ordering; >1 day of compute; changing an author-set resource limit in either direction; a second copy of an existing capability; noticing two plausible readings of an author instruction.

---

## Appendix — the receipts (one line each; details in the cited documents)

| ID | What it cost | Rule it bought |
|---|---|---|
| M1 | 63 h wall for 17.3 s of work (fixed cost × 9,406 runs) | G1 |
| M2 | The entire 63 h artifact: non-durable writes + recovery inputs deleted | G3 |
| M3 | The launch that exposed M1+M2, made past a flagged anomaly | G2 |
| M4 | ~2 h chasing "hardware decay" that was a nested-launch reaper | G5 |
| M5 | A false completion marker, live for a window | G6 |
| M6 | Two rejected 118k-feature recomputes from a mechanism-analogy brief | §5 |
| M7 | Author judged plates missing 72% of the content | §6 coverage |
| M8 | Author's drawn branches silently discarded by extraction | §4 topology |
| M9 | Days on a broken environment post-crash; 53× shim | G5 |
| M10 | Latent one-centreline-per-kind contract bug, caught in review | §4 plurality |
| D47 | All 11 "final" sheets fail a gate built after the rollout | §2/§6 gates-before-fleets, exhaust-then-commit |
| R145 r145/r145b | Two rejected control generations | §5 |
| Pilot, Oct 10–18 | ~2 weeks of terrain harness work; hydrology (the goal) untouched; 1,881 single-use tools; ~170× slowdown vs the 2 h 58 m whole-sheet chain | §0, OL-1.*, G3, §7 spend lines |
| Audit fan-out, Oct 12 | One uncapped multi-agent workflow consumed a full usage window | G4 |
| ce718594 | Session crash with no handoff; days of reconstruction | §7 |
