# Next-session first-action prompt

## Orientation (do this first, before anything else)

1. Read `modeling/HANDOFF_2026-09-13_session2.md` in full. Then read `modeling/derivations/SESSION_LESSONS_2026-09-13_v2.md`. Then read `prompts/CEAROI_MASTER_PROMPT_physical.md`.
2. Confirm you understand: v10 is the current canonical mask (`reference/data-archive/v12/g9_land_v10.npy`); L4–L9 pipeline products are STALE for this v10 mask; user has flagged coast issues.

## Verbatim user instruction — this is the first action to take on the substance

> positioning is still incorrect, lishan/palantine, is still colliding with ulthwain/arisca where the isthmus extends. there are other incorrect placements and shapes. take a careful look through the images in the review folder. it contains close ups of most of the major continents with their correct coast lines and general relation. It also contains several images with multiple continents that show their rough relationship to one another. We have moved them somewhat to place them with the adjusted coastlines. Cëaroi front half Geo map -general continent position.png and Southern front continents with island chain -texture and passes grid straight circled grid.png show roughly the relationship of lishan/palantine, ulthwain/arisca, Altruëasia, and Kal Ushar, it does NOT show the back half continents, polnaria, or the polar continents. those are shown in the other images in this folder, Cëaroi back side texture and passes no grid.png  and Cëaroi back side- texture and passes grid.png have the back side of the planet. Cëaroi north pole geo No Grid  and  Cëaroi north pole geohas the north polar continents we have moved these the most to avoid collisions and create /break currents. all of these maps are rectangular or square, they need to be stiched together onto a globe projection map and eventually a globe artifact. carefully scan these images first for placement and coastline. be careful and detailed. use subagents as necessary. the rule to use is images of multiple continents show rough relationship, that may not include moves based on updates we have done, ask where needed. the zoom images of a continent show its more precise coastline and geography, in some cases having significantly changed it from the larger multi-continent images shape. those changes are to be accepted and if it causes collisions with other islands, land masses, continents, etc. identify to me so we can adjust.

## How to execute that instruction

1. **List the Review folder** with `mcp__remote-devices__device_list_dir` on `C:\Users\Zakalwe\Pictures\Cëaroi\Claude output\Review\`. Enumerate everything.
2. **Stage the named images** the user cited:
   - `Cëaroi front half Geo map -general continent position.png` (multi-continent front)
   - `Southern front continents with island chain -texture and passes grid straight circled grid.png` (southern focus, strait circled)
   - `Cëaroi back side texture and passes no grid.png` and `Cëaroi back side- texture and passes grid.png` (back half)
   - `Cëaroi north pole geo No Grid` and `Cëaroi north pole geo` (north polar — check for exact filenames when listing)
   - Any single-continent zoom images the user has produced (Lishan/Palantine expanded series, Alturëasia zooms, Ela Tarëm zooms, Kal Ushar zooms, etc.)
3. **Read each image carefully** — down-sample to 3072-wide for viewing, then Read the PNG.
4. **Log observations per continent.** For each named continent, note:
   - Rough placement (relative to L/P) from the multi-continent images
   - Precise coastline (from the zoom images, if any)
   - Any change from v10's current position (HANDOFF §1.2)
5. **The interpretation rule** (per user):
   - Multi-continent images show ROUGH relationship. They may not include moves we've already done. ASK the user where a rough placement conflicts with v10's current position.
   - Zoom images show PRECISE coastline. These are ACCEPTED as canon. If a zoom's coastline causes a collision with a neighboring landmass, REPORT to user, do not silently resolve.
6. **Identify the L/P–Ulthwain collision precisely.** The isthmus at −8.5°N/38.5°E and the strait between L/P and Ulthwain (canonically lat −15 to −18°N) is where the current collision lives. Look at the front-half multi-continent image and the L/P-southern zoom to determine what canon says the strait should look like, then compare to v10's g9_land at those coordinates.
7. **Report findings BEFORE modifying anything.** Present a per-continent table with observed drift + proposed fix. Wait for user approval per continent (or batched approval if they prefer).

## Constraints and tools

- Use subagents (Task tool with `general-purpose` or `Explore` agent) where fan-out helps — e.g., one subagent per continent to compare its zoom against v10.
- Cloud VM has scipy, matplotlib, PIL. Local (user's) Linux VM does NOT have scipy but has all the pipeline scripts.
- Follow master-prompt rules: ASK-DON'T-DECIDE for translation choices, backup before overwrite (`reference/data-archive/v12/_pre-rerun/`), meta strings on any npz written, derivation doc for any new empirical constant.

## After the coast/position pass

Once positions and coasts are confirmed:

1. Present the confirmed v11 (or whatever version this pass produces) coast map for user acceptance.
2. Move to topography update: elevations for new/moved land cells, bathymetry updates, Carrand new position confirmation, fjord carving. See HANDOFF §5 for the drift list I already surfaced.
3. Then quick L4 preview on the new bathymetry. Report divergences from Sep-11 working canon.
4. Then Köppen impact estimation.

## Do NOT

- Do not treat prior canon (`layers/CEAROI_L3_TOPOGRAPHY.md` rev 6, `layers/CEAROI_L4_OCEAN_CURRENTS.md` rev 1) as authoritative where it conflicts with the more recent `canon_final/03_oceans_winds_currents_NARRATIVE.md`. User's rule: most recent notes are working canon.
- Do not update canon docs without user approval. When user approves adjustments, THEN update the canon set (constants, arrays, reference docs, narrative gazetteers) and note what was changed and why.
- Do not silently resolve collisions between reference-canon coastlines and neighboring landmasses. Report each collision.
- Do not accept my session-2 coast confirmation as valid — the user has flagged issues.
