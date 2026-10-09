# Author ruling R28 — erosion goal is DENDRITIC CREATION, not smoothing

**Given 2026-09-20** (on the LP pilot plates; the R24 visual sign-off is NOT given).
Chain: ... R26 -> R27 -> R28.

- **The pilot is declined as-run.** The author's words: "in many cases the pre seems
  to have more roughness; the goal of the erosion run is to create dendritic
  patterns and variations, not to smooth the terrain … ensure the progressive
  erosion runs are aimed at creating this kind of realistic terrain pattern and
  not just 'wearing down' the topography." Measured confirmation: the pilot cut
  high-pass texture energy to 0.66-0.84x of pre in every treatment class.
- **The visual target is the three references in
  `Review/3rd party Reference images/`** (dendritic shaded-relief maps: branching
  valley networks at multiple scales; ridge-spur-ravine flank articulation;
  dissected plateaus and feathered escarpments; fine drainage veining even on
  plains). Erosion output is judged against that character.
- The v13 base topography is confirmed good ("the base topo maps you have built
  from the steps are excellent") — the rework is the EROSION pass only; v13 and
  everything upstream stand.
- The R24 8-12% crest magnitude stands as canon, but it is to EMERGE from (or be
  applied compatibly with) dissection — not as a smoothing/blur or a plain
  relief rescale that reads as "shrunk mountains."
- Working consequence: the pilot generation `erosion_lp_pilot_20260920_v1` is
  preserved as evidence, not signed off; the erosion pipeline is redesigned for
  incision-dominant texture creation and re-piloted through the same gates.

**Addenda (author, same day):**
- *Visual-scale rule:* the author's assessment is visual; features below the
  plate's visual scale cannot be judged. Every detail/erosion review plate must
  therefore include 1:1 native-resolution and upscaled hillshade crops.
- *Three more references added* (Washington, Oregon, ridge-and-valley sheet) —
  analyzed in `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` §1; province
  differentiation and slope fabric join the style contract.
- *Bathymetry reuse directive:* the tools built for base topography + detail
  (erosion, dendritic features, channels, valleys, ridges, cliffs) must be
  architected for reuse on the later bathymetric layer — operator/mask/seed
  architecture committed in the proposal §5.
