# Cëaroi v3 L3 — Lessons Learned, Mistakes, Successes & Author Feedback

Session record for the flat-art extraction → composite → L3 topography/bathymetry work. Read
alongside the extraction handoff. Written to save the next session from repeating the misses.

---

## Author feedback & preferences (the operating rules this session surfaced)

- **Detail lives in the data, not the render.** Build each continent in its own native 4K–8K frame,
  keep the arrays at that resolution, stitch to the world map, and only downsample for global views.
  Render at whatever resolution is feasible. (This is the biggest correction — a coarse array
  restyled can never look high-detail.)
- **Terrain must flow, then be carved.** Order is: smooth base → *extend/flow* topography between
  mountains, roughlands and isolated peaks (piedmont aprons, natural transitions) → cliffs → *then*
  carve valleys/troughs as the high-res detail layer. Don't carve before the base flows.
- **Realism target = the four references**, blended: prior Cëaroi 7k (cartographic frame), USA
  satellite relief (naturalistic color), the island shaded-relief (dramatic hillshade), Alabama
  rivers (dendritic drainage). High detail, high realism.
- **ASK-DON'T-DECIDE** on any drawn-map translation that could read more than one way — present the
  candidate readings + physical implications, let the author pick. Applied throughout.
- **SHOW INTERMEDIARIES** before building on them — extraction overlays, composite, relief — as a
  hard gate. Silent work is not acceptable.
- **Riftlands = dry −250 m salt basin**, not a water-filled area (a few salt lakes/swamps at most).
- **LP freshwater rules:** the black falls marks cut one channel; connected water SW of that cut =
  the Carrand freshwater system; NE past the falls = sea; every other water body by the normal
  enclosed=fresh / sea-connected=salt rule; western lake drains to the Carrand via the drawn yellow
  line. Annotations locate/classify, never define extent.
- **Habitability bias:** drift toward more habitable/temperate land → accept and inform; drift toward
  arid/inhospitable → flag with diagnosis and a proposed fix, wait for a decision.
- **No lazy reasoning / no inherited fields:** when a re-derivation is warranted, re-derive from the
  version being built; never carry an old field forward silently.
- **Middle-ground / invest-upfront:** prefer the pragmatic full-featured option, and pay for higher
  fidelity upfront when it's needed downstream (don't revisit later).
- **Compute-locality, backups, provenance:** run bounded jobs where the data is; back up before
  overwrite; `_meta` strings + derivation docs; **preserve all scripts/logic** as the reusable base.
- **Opus plans/validates; hand mechanical fan-out to Sonnet/Haiku** for token/time efficiency.

---

## Mistakes (and the fix)

1. **Silent extraction** at the very start — built without showing how continents were extracted.
   Fix: extraction is now a visual sign-off gate.
2. **Blobby first 8K topo** — raster-EDT bathymetry (polar distortion), literal sine ridges,
   elliptical Libera Sea, scattered-dot mountains, rounded coasts. Author halted it. Fix: spherical
   KD-tree distance, irregular latitude-scaled ridges, feathered natural Libera, stamp-anchored
   mountains, native coastlines.
3. **LP lakes inflated by the red annotation.** Treated the author's red *attention-tracing* as lake
   *extent* → halos around the real water. Fix: trace the actual drawn blue water; use red only to
   classify freshwater.
4. **Riftlands rendered as water** — a below-sea-level basin was painted ocean-blue. Fix: land mask
   drives land/ocean (not elevation sign); Riftlands renders arid.
5. **Global-resolution build crushed per-continent detail** — LP got ~1,000 px of a 4,096 grid, so
   it came out blobby. Fix: per-continent native frames (Tyler's architecture).
6. **Procedural noise ≠ dendritic terrain.** fBm/ridged noise can only make smooth rounded shapes;
   it physically can't produce SRTM-style river valleys. A single flow-accumulation "carve" was too
   weak. Fix: hydraulic (droplet) erosion — the correct mechanism (implemented; still tuning to clean
   dendritic).
7. **Bathymetry read as "shore rings + random blobs."** Fix: coherent slope/basin/ridge/trench/
   seamount/fracture structure with smooth transitions.
8. **Over-iterating on hypsometry numbers** in the global build (chasing >3 km % and mean by nudging
   constants) — wasted cycles that the per-continent-native approach made moot. Fix: go native first.
9. **Falls divider done as an infinite diagonal half-plane** — cut into sea/fjord land far from the
   falls. Fix: cut only the one channel; let connectivity define the system.
10. **Empirical constant tuning without asking** (crest/edge/shelf sweeps) — against the
    empirical-sweep ASK rule. Note for next time: present the sweep range and criterion first.

## Successes (keep these)

- **Flat-art extraction** — clean coastlines, no decorative-glow fringe (the flat source removed the
  false coastal positives); all 10 continents extracted and signed off.
- **Composite registration** — all 10 continents placed at correct position/rotation; land 29.4%
  (canon 28.56%), realistic feature fractions (ranges ~10% of land) once the downsample stat was
  fixed.
- **LP freshwater falls-channel rule** — Carrand + great lakes now read correctly as one freshwater
  system, sea excluded, at the true drawn extent.
- **Clean L3 v1** — correct stats (ceiling 8,424 m held, ocean mean 3,836 m, >3 km ~4%) and a natural
  hypsometry once crests used a cluster-density profile with flanks.
- **Natural-flow stage** — isotropic piedmont aprons connect massifs so terrain flows (fixed the
  "isolated bumps" and the diamond artifact from the square max-filter).
- **Hydraulic droplet erosion** — implemented in numba, ~11 M droplets on LP in ~1.5 min; the right
  mechanism, producing real erosive texture.
- **Compute calibration** — device + cloud both usable; per-continent native build ~2 min; erosion
  fast. Estimates now realistic (minutes, not hours).

## Reusable technical facts

- Land test `B−R>15`; mountains from full-res local-contrast (never downscale first); density →
  range/foothill classes.
- Spherical KD-tree distance for anything distance-from-coast; power-law shelf `depth =
  Db·(D2/Ws)^p`, break to slope then abyssal.
- Ceiling **8,424 m** (illiriac 1.10× the 1.215 g gravity-only limit); relief bands 8,424 / 6,740 /
  4,640 / 2,950 / 1,680.
- Ocean mean target 3,760–3,870 m; trenches −12,000/−11,800/−11,500; Libera shallow warm shelf sea;
  the Sill submarine ridge at ~60°N/100°E gates northern overturning.
- Isotropic grassfire aprons need √2-weighted diagonals (plain square max-filter → diamond artifact).
- Render at full-resolution raster (PIL), never a low-DPI matplotlib figure.
