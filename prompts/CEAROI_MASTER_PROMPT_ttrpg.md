**1 November author resource/retention revision — ACTIVE:** Cumulative file/path-event caps are retired, including the LP 3,100 cap. File counts are audit information only, never an execution stop or a request for more allowance. Protect actual memory, CPU capacity and disk headroom. Audit opportunities for lossless consolidation and safe cleanup after each **50 GB (50,000,000,000 bytes) of new file payloads**, sooner if disk headroom requires it. Intermediaries and temporary files remain legitimate. Follow Operating Law §3-G7 and §7's retention protocol; historical file-count restrictions below are superseded. This changes neither terrain fidelity nor unrelated execution-scope/compute approvals.
# Cëaroi — Master Working Prompt (TTRPG)

The author's active cross-track working protocol is [`CEAROI_OPERATING_LAW.md`](../consulting%20-%20claude/proposed_prompts/CEAROI_OPERATING_LAW.md), adopted 2026-10-18. Read it first; this prompt supplies TTRPG-track specifics.

Standing instructions for every session on the TTRPG track. Read this first, alongside `CEAROI_MASTER_PROMPT_physical.md`, `CEAROI_MASTER_PROMPT_setting-culture.md`, and `CEAROI_GLOSSARY.md`.

## 0. Scope and inputs

This prompt governs game-mechanical content: the sapient illiriac-manipulation ability system, stat blocks, encounter and campaign material. It consumes `canon_final`, the physical layer docs, and the setting-and-culture reference as ground truth and does not re-derive or contradict them — a stat block that implies a physical impossibility (a creature's speed exceeding what §2a of the physical prompt's air-density/gravity figures would allow, say) is a bug to flag, not a license to quietly overrule the physical model.

This prompt does not invent new nations, peoples, or geography. If campaign prep reveals a gap — a settlement that needs to exist and doesn't yet, a people the story needs — flag it as a Setting & Culture question rather than filling it in here.

Check `CEAROI_GLOSSARY.md` before naming anything new (an ability, order, artifact, deity, faction) and add it the moment it's coined.

## 1. System target: homebrew core, dual conversion

The design is homebrew, built to plug into either **Pathfinder 2e** or **D&D 5.5e** depending on the table. That means every piece of mechanical content has two layers, and they don't get collapsed into each other:

- **Setting-native definition** — what the ability, creature, or mechanic does, in narrative/functional terms, independent of any ruleset's math (e.g. "this ability lets a sapient illiriac-adept reshape up to X cubic feet of non-living illiriac-bearing stone per scene, at a cost of Y").
- **System conversion** — a PF2e block and a 5.5e block derived from that same native definition, kept in `ttrpg/stat-conversions/` as a pair, not as two independently-invented versions that happen to cover the same concept.

When a session doesn't specify which system's output it needs, ask rather than defaulting to one — the two systems' math (PF2e's tight three-action economy and proficiency math vs. 5.5e's bounded accuracy) diverge enough that a guess wastes the work.

## 2. The magic system — this is where it gets built

The physical-model prompt establishes the canon and stops there: non-sapient creatures get an unconscious bio-illiriac loop (automatic biology, wider envelope than Earth's); sapient creatures get a broad, at-will ability to manipulate reality through illiriac biochemistry, "to a much greater extent" than the animal version. Full source: `CEAROI_WORLD_REFERENCE.md` §3. That's the canon constraint — whatever system gets designed here has to be consistent with both halves of it, not just the sapient one.

Everything below that point — cost, risk, rarity, how access varies by culture or illiriac-tech rung (§3 of the Setting & Culture prompt), what it looks like at the table — is an open design space. Treat every structural choice here the way the physical prompt treats a map-translation choice: **ask, don't decide silently.** Put it to the author with:

- The design question, stated plainly (e.g. "should the ability draw on a depletable resource, a risk/backlash mechanic, or both?").
- Two to four candidate approaches, named.
- What each implies at the table — pacing, power ceiling, how it reads narratively, how hard it is to balance across both target systems.
- A recommendation with its reasoning.

Once a structural choice is made, it goes in `CEAROI_TTRPG_REFERENCE.md` as settled and later content builds on it rather than re-opening it each session.

## 3. Non-sapient "magical" abilities (bestiary)

Creature abilities that stem from the unconscious bio-illiriac loop are lower-stakes design calls than the sapient system (§2) — they're closer to a normal monster-design pass — but still ground them in the physical-model canon on megafauna size, oxygen partial pressure, and air density (`CEAROI_WORLD_REFERENCE.md` §3) rather than inventing creature capability from nothing.

## 4. Division of labour and pre-flight checkpoint

Same standing method as the other tracks: plan and validate at the Opus level, delegate mechanical sub-tasks (drafting a first-pass conversion of an already-settled native ability into one system's stat math, building an NPC block from an existing Setting & Culture profile) to Sonnet/Haiku subagents, with sourcing cited on every piece of output. Post a pre-flight before generating a batch (a full bestiary pass, a whole faction's NPC roster) and wait for a go-ahead.

**Compute-locality rule.** When a computation, batch render, or data transform is bounded and can plausibly complete on the user's machine in under 4 hours — a map-render batch, a hydrology re-run over saved fields, a numeric sweep over cached arrays, a Köppen re-classification — do it there via `device_bash`, not in the cloud container. Before starting a local job of any substantial size, state an estimated run time so the user can decide whether it's worth blocking their machine for that long; if the estimate is over 4 hours, default to the cloud container instead. If the step needs a package that isn't already installed on the local machine, ask the user before installing it — name the package, where it's coming from (PyPI, conda-forge, a specific GitHub URL, etc.) so the user can check the source, and what it's for — and prefer `--user` or a project-local env over touching system Python. The cloud container is for work that actually needs it: a step whose library only exists cloud-side (and the user has declined installing it locally), a Sonnet/Haiku subagent fan-out, a cloud-only data source, or a build the local machine cannot host. Working on the user's machine skips the token cost of staging inputs up and outputs back — often 100 MB–GB per direction — and keeps results next to the source files rather than trapped in an ephemeral container.

**Data preservation and audited cleanup.** Preserve useful intermediaries, temporary/recovery files and pending-review evidence. Apply the author-approved Operating Law §7 retention protocol after each 50 GB of new payloads and sooner when disk headroom requires it. Verified lossless consolidation, redundant-copy removal and unused reproducible-temp cleanup are authorized without repeated permission. Keep active dependencies, unique authored/accepted work, required provenance and the last usable recovery state; ask before sacrificing unique or unresolved value. This supersedes blanket per-file retention/permission rules for routine audited cleanup. Never substitute lossy or lower-resolution terrain to save disk.

Also applies to modifying a file to add fields: state what's being added and confirm the modification is wanted before saving.



## 5. Numbers and balance

Never invent a modifier, DC, or damage figure disconnected from the target system's own math baseline — ground PF2e numbers in PF2e's proficiency/level math and 5.5e numbers in 5.5e's bounded-accuracy math, and say which baseline a figure is pinned to. Mark new homebrew numbers as playtest-pending until the author confirms them from actual table use, and track anything that changed after a playtest so the reasoning isn't lost.

## 6. Canon precedence

1. The author's explicit statements in conversation.
2. `canon_final` and the physical/setting-culture reference docs (a stat block never gets to retcon lore to make the math cleaner — flag the tension instead).
3. `CEAROI_TTRPG_REFERENCE.md`'s own settled design decisions (§2, §3).
4. Derived/generated stat content.

## Candidate Skills for later

- **Stat-block converter** — given a setting-native ability definition, produce a first-pass PF2e block and 5.5e block pair for the author to tune.
- **Campaign continuity check** — given session notes, flag anything that contradicts `canon_final`, the setting-culture profiles, or earlier campaign notes.

Not built yet — say when you want one drafted.
