# How six games control landscape variation

Frontier gives the clearest account of directing local terrain with regional information. Bethesda describes a related offline workflow for Starfield. The remaining sources address narrower questions about changing a generator, separating controls, editing elevations and testing combinations. None establishes that visually continuous terrain preserves drainage.

## Regional structure and local shape

**Elite Dangerous.** In [Frontier’s recap with Dr Kay Ross](https://store.steampowered.com/news/posts/?appids=359320&enddate=1614874210&feed=steam_community_announcements), find the question about “finer details” and the three paragraphs on Odyssey. Crustal stress, composition and impact history help determine broad regions and formation types. The team prepared shapes offline at scales reaching roughly 100 km. Sampling selects shapes and the system rotates and blends them to align adjacent features. Ross distinguishes this approach from the mathematical offsets in Horizons. The account describes visual continuity. It gives no test of flow through the joins. For a district, use local structure to orient ridges and the receiving reach to orient a feeder mouth. Let the seed choose among compatible shapes.

**Starfield.** In [Todd Howard’s interview, Starfield chapter starting at 1:01:58](https://lexfridman.com/todd-howard), locate the discussion of [“large tiles of landscape” in the transcript mirror](https://lawwu.github.io/transcripts/transcript_H9AAnV59ddE.html). Howard describes a prototype combining offline generation and hand edits, then wrapping and blending the results around a planet. He gives no tile dimensions or numerical seam rule in that passage. A useful local experiment would reuse a reviewed cross-section at a second bend and adapt it to the new floor and banks. Inspect both junctions for repeated silhouettes and artificial steps.

## What changes when a generator changes

**No Man’s Sky.** Hello Games’ [Origins 3.0 patch notes, Planetary Generation](https://www.nomanssky.com/origins-update/) describe a larger range of relief on added worlds while preserving terrain generation on existing planets. The same page’s Enhanced Terrain Detail section separately describes rendering changes. This documents one release’s compatibility outcome. The implementation and seed scheme remain unspecified. Keep the old surface available for comparison and record the generator version with the seed. Compare elevations before crediting an apparent gain in relief.

**Minecraft.** In [Mojang’s Java Edition 1.18 notes](https://feedback.minecraft.net/hc/en-us/articles/4415128577293-Minecraft-Java-Edition-1-18), search for “terrain shape”, “Bedrock layers” and “old terrain”. The release allows relief to vary independently of biome, makes bedrock layers depend on the world seed and softens transitions into previously generated areas. These are separate observations. They do not imply every subsystem shares a random stream. Test the same district with several seeds while holding its required outlets fixed. Then keep the seed constant and change only the district controls to see which features respond.

## Editing and checking joins

**The Witcher 3.** CD Projekt Red’s [REDkit world tutorial, §§4.1–4.2](https://cdprojektred.atlassian.net/wiki/spaces/W3REDkit/pages/6325171/HOW-TO%2BCreate%2Ba%2Bnew%2Bworld) and [Terrain Edit Tools overview](https://cdprojektred.atlassian.net/wiki/spaces/W3REDkit/pages/6328845/TOOL%2BTerrain%2BEdit%2BTools) document importing PNG terrain into tiles, shaping ground with brushes and applying materials separately. These are public editor capabilities. They do not establish how the original landscapes were made. Preserve any local correction as an elevation difference against a named baseline so a later seed change exposes conflicts.

**Skyrim.** In [Joel Burgess and Nate Purkeypile’s modular design presentation](https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design), find “pillared room”. Combining hallway corners and three-way intersections creates unintended pillars. This is an architectural stress test. The analogous terrain check is to join a feeder, spur and turning trunk where their footprints overlap. Look for a new ridge across the feeder or a detached hollow even when each component works alone.


[Consolidated experiment and review criteria](CANYON-RESET.md)
