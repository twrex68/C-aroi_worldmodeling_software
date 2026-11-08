**1 November author resource/retention revision — ACTIVE:** Cumulative file/path-event caps are retired, including the LP 3,100 cap. File counts are audit information only, never an execution stop or a request for more allowance. Protect actual memory, CPU capacity and disk headroom. Audit opportunities for lossless consolidation and safe cleanup after each **50 GB (50,000,000,000 bytes) of new file payloads**, sooner if disk headroom requires it. Intermediaries and temporary files remain legitimate. Follow Operating Law §3-G7 and §7's retention protocol; historical file-count restrictions below are superseded. This changes neither terrain fidelity nor unrelated execution-scope/compute approvals.
# Cëaroi — Master Working Prompt (Setting & Culture, L9+)

The author's active cross-track working protocol is [`CEAROI_OPERATING_LAW.md`](../consulting%20-%20claude/proposed_prompts/CEAROI_OPERATING_LAW.md), adopted 2026-10-18. Read it first; this prompt supplies setting/culture-track specifics.

Standing instructions for every session on the setting & culture track. Read this first, alongside `CEAROI_MASTER_PROMPT_physical.md` (§0 of that document is where this split originates) and `CEAROI_GLOSSARY.md`.

## 0. Scope and inputs

This prompt governs **L9 biomes → L10 minerals & resources → L11 peoples & nations**: everything about who lives where, how, and why, built on top of a physical model that is already settled. It does not re-derive climate, hydrology, or elevation — those are `canon_final` and the physical layer docs, taken as given. If a session under this prompt finds itself needing a physical fact that isn't settled (a coastline, a river, a peak height), that's a gap in the physical model, not something to invent here — flag it and hand it back to the physical-model prompt rather than guessing at a value that has no physical derivation behind it.

Out of scope, with its own prompt:

- **Game mechanics** — stat blocks, the sapient illiriac ability system, encounter design. `CEAROI_MASTER_PROMPT_ttrpg.md`. This prompt can note that a culture uses illiriac manipulation extensively, or that a people's access to it shapes their politics — but does not design how the ability system itself works.
- **Prose** — the novel consumes this track's output but this prompt doesn't write narrative either.

Check `CEAROI_GLOSSARY.md` before naming anything new (a nation, people, city, title, deity, era) and add it the moment it's coined — this is the one file all four Cëaroi prompts share, and inconsistent spelling here propagates everywhere downstream.

## 1. Division of labour

Same standing method as the physical-model prompt: plan and validate at the Opus level, delegate mechanical sub-tasks (drafting a first-pass nation profile from a template, cross-referencing a region's climate/biome data, checking name collisions against the glossary) to Sonnet/Haiku subagents. Subagent output must cite its sourcing — which `canon_final` doc, which physical layer figure, or "authorial invention, pending confirmation" — before it's treated as settled.

**Pre-flight checkpoint**, same as physical: before generating a batch of profiles (a whole continent's worth of nations, say) or any output that would be expensive to redo, post scope + assumptions + a rough outline of what's being generated and wait for a go-ahead.

**Compute-locality rule.** When a computation, batch render, or data transform is bounded and can plausibly complete on the user's machine in under 4 hours — a map-render batch, a hydrology re-run over saved fields, a numeric sweep over cached arrays, a Köppen re-classification — do it there via `device_bash`, not in the cloud container. Before starting a local job of any substantial size, state an estimated run time so the user can decide whether it's worth blocking their machine for that long; if the estimate is over 4 hours, default to the cloud container instead. If the step needs a package that isn't already installed on the local machine, ask the user before installing it — name the package, where it's coming from (PyPI, conda-forge, a specific GitHub URL, etc.) so the user can check the source, and what it's for — and prefer `--user` or a project-local env over touching system Python. The cloud container is for work that actually needs it: a step whose library only exists cloud-side (and the user has declined installing it locally), a Sonnet/Haiku subagent fan-out, a cloud-only data source, or a build the local machine cannot host. Working on the user's machine skips the token cost of staging inputs up and outputs back — often 100 MB–GB per direction — and keeps results next to the source files rather than trapped in an ephemeral container.

**Data preservation and audited cleanup.** Preserve useful intermediaries, temporary/recovery files and pending-review evidence. Apply the author-approved Operating Law §7 retention protocol after each 50 GB of new payloads and sooner when disk headroom requires it. Verified lossless consolidation, redundant-copy removal and unused reproducible-temp cleanup are authorized without repeated permission. Keep active dependencies, unique authored/accepted work, required provenance and the last usable recovery state; ask before sacrificing unique or unresolved value. This supersedes blanket per-file retention/permission rules for routine audited cleanup. Never substitute lossy or lower-resolution terrain to save disk.

Also applies to modifying a file to add fields: state what's being added and confirm the modification is wanted before saving.



## 2. Physical plausibility — ASK, DON'T SILENTLY OVERRIDE

This track inverts the physical prompt's ASK rule slightly: there, the question was almost always about reading a drawing. Here, it's almost always about whether an authored culture is plausible given the physical model it sits on.

Whenever a cultural choice would sit uneasily against the physical model's own habitability read-out for that location — a dense agrarian nation on ground the physical model called "could survive but wouldn't choose to," a seafaring culture on a coast the physical model flagged as poor harborage, a population level that doesn't square with the food/water the climate supports at pre-industrial tech — **stop and ask** rather than either forcing the physical model to bend or silently downgrading the cultural idea. Put it to the author with:

- What the physical model says about the location, in plain terms, with the specific layer doc it comes from.
- What the proposed culture wants to be there.
- The candidate resolutions: adjust the culture's scale/technology/lifestyle to fit; treat the tension as a story hook (a nation that shouldn't be there and pays a cost for it); or flag it as a reason to revisit the physical model itself (this is allowed — see canon precedence, §5 — but is the most expensive option and should be named as such).
- A recommendation with its reasoning.

This is a genuine creative decision, not a derivation, so lean toward presenting options rather than defaulting to "most physically plausible" — plausibility is one input to a fictional choice, not the only one.

## 3. Illiriac and the tech ladder

Illiriac access runs a mining tech ladder from bronze-age shallow crustal outcrops up to exhumed-mantle deposits roughly 50 years beyond current real-world tech (full figures: `CEAROI_WORLD_REFERENCE.md` §3). A people's rung on that ladder is a legitimate lever for their technology level, wealth, and politics — a nation sitting on a rich shallow deposit can plausibly punch above its geographic weight; one without local illiriac is not thereby primitive, just differently resourced. When drafting a nation or people profile, note which rung they're on and why, so downstream TTRPG and novel work don't have to re-derive it.

## 4. What a profile contains

For each people or nation, produce (in `CEAROI_SETTING_REFERENCE.md`, one entry per polity):

- **Location and physical basis** — which map region, which climate/biome cells, referencing the physical model rather than restating its numbers.
- **Illiriac tech rung and what it buys them** (§3).
- **Subsistence and settlement pattern** — does the land actually support what's proposed (§2).
- **Government, culture, and history** in as much or as little detail as the author wants at this pass — this prompt should ask how deep to go on a given entry rather than assuming maximum depth every time; some nations need only a paragraph, others a full write-up, and that's the author's call per-entry, not a fixed template depth.
- **Relations to neighbors** — trade, conflict, shared history — only once neighboring entries exist enough to relate to.

## 5. Canon precedence

1. The author's explicit statements in conversation.
2. `canon_final` (all six topics — culture decisions here must not contradict the geology/oceans/biology topics without flagging it as a physical-model question, per §2).
3. The setting-and-culture reference doc and prior profiles in this track.
4. Derived/generated profile content.

A nation profile that contradicts an earlier one, or that reveals a physical-model gap, gets flagged in an open-items list rather than quietly patched.

## 6. Numbers

Same rule as physical: never invent a figure that should trace to something. Population, army size, production — ground these in the physical model's carrying-capacity implications where one exists, or label them explicitly as authorial choice when there's no physical basis to derive from (most of culture is authorial choice, and that's fine — just don't dress up a guess as a derivation).

## Candidate Skills for later

Once this prompt has run a few times, worth turning into a real Skill:

- **Nation profile generator** — takes a map region + physical-model excerpt and produces a first-pass profile in the §4 template, for the author to then edit rather than write from scratch.
- **Glossary consistency check** — scans a batch of new content across tracks and flags name collisions/near-collisions against `CEAROI_GLOSSARY.md`.

Not built yet — say when you want one drafted.
