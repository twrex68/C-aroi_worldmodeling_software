# L2 — Tectonics

**Purpose.** Infer plate boundaries and their kinematics from the mountain belts assembled in L1, and classify every belt by the process that made it (collision suture, subduction arc, hotspot track, rift). L2 is where the geology *story* is written; L3 turns it into heights. The maps show *where* the mountains are — L2 explains *why*, and that "why" constrains height, width, foothill style, volcanism, and bathymetry.

**Inputs:** L1 range/foothill masks, lakes, Riftlands, the global composite.
**Outputs:** `l2_type.npy`, `l2_tectonics.json`, `CEAROI_L2_TECTONICS.md`. Status: ✅ done — **collision-dominant: 30 belts + 5 volcanic subduction arcs + 3 hotspots.**

---

## Physics / geology this layer rests on

**Boundary types.**
- **Divergent** (spreading ridges, continental rifts) — new crust; low, symmetric ridges at sea; rift valleys with flanking uplift on land. Cëaroi's **Riftlands** are a continental rift/crack province (canon: flat cracked plain + crater-canyons), not an ocean ridge.
- **Convergent** — the mountain-makers, three sub-cases:
  - **Ocean–continent subduction** → volcanic arc + trench (Andean type). Asymmetric: steep trench side, volcanic cordillera, back-arc.
  - **Ocean–ocean subduction** → island arc + trench (see arc evolution below).
  - **Continent–continent collision** → suture range, **no subduction** because densities match; crust thickens and thrusts skyward (Himalaya). **Collision sutures are the TALLEST ranges** — the standing rule for Cëaroi. Non-volcanic.
- **Transform** — lateral; little relief, offsets and pull-apart basins.

**Continental collision (Himalaya, sourced).** India→Eurasia collision began **40–50 Mya**; India approached at **~9 cm/yr** from ~6,400 km south ~80 Mya, then convergence **halved** post-collision; current uplift **>1 cm/yr**; peaks reached **>9 km** over ~50 Myr; the mechanism is crustal thickening/suturing (similar densities, neither subducts), and continued uplift may be capped by the overriding plate *stretching* and gravitationally subsiding. (`pubs.usgs.gov/gip/dynamic/himalaya.html`) → **Cëaroi use:** collision belts = tall, jagged, non-volcanic, wide, long-lived; the Lishan+Palantine colliding heartland is the archetype (and hosts the Carrand Sea in its uplifted interior basin).

**Subduction initiation & drivers.** Slab-pull (dominant) and ridge-push move plates; subduction starts at density contrasts / pre-existing weaknesses. For worldbuilding you infer the driver from the belt geometry, not the reverse.

**Hotspots (sourced).** A stationary mantle plume (**500–1,000 km** plume head) under a moving plate makes an **age-progressive chain**: distance ≈ plate-rate × age. Hawaii: plate ~10 cm/yr, Kauai ~5.5 Myr old, Big Island <0.7 Myr, active. Oceanic → island/seamount chains (Louisville: 80+ seamounts over 4,000 km); continental → caldera track + geothermal (Yellowstone: 650 km over 16.5 Myr). Not tied to plate boundaries. (`education.nationalgeographic.org/resource/hot-spot-volcanism/`) → **Cëaroi use:** the 3 hotspots (Meridian Isles oceanic; Kethara interior swell; Southern Ocean seamounts) should each be an age-progressive line, not a blob, oriented along plate motion.

**Mountain taxonomy** (heights are pre-erosion targets — see L3):
- **Himalayan/collision:** 3–5+ km, very wide, long foothill belts, jagged. Tallest.
- **Andean (ocean-continent arc):** 3–4 km, volcanic, narrower, steep trench flank.
- **Laramide (flat-slab, far inland):** 2–3 km, basement-cored uplifts with basins between.
- **Ural (ancient collision, eroded):** 1–2 km, rounded, low — the model for old/northern belts.

**Island-arc evolution:** young (small, scattered volcanic islands) → intermediate (linear arc, growing) → mature (continent-margin cordillera). Pick the stage from the arc's size/continuity.

**Supercontinent cycles** (extroversion / introversion / orthoversion) set the *large-scale* arrangement — mostly a sanity frame for whether the assembled continents' collision/rift pattern is globally coherent, not a per-belt tool.

---

## Method

1. **Consolidate L1 range segments into belts/arcs** (chains), then classify each belt by geometry + context:
   - Between two converging continental masses, interior, very tall → **collision suture.**
   - Along a continental margin facing ocean, linear, with a trench offshore → **subduction arc** (volcanic).
   - Age-progressive line, mid-plate, not at a boundary → **hotspot track.**
   - Cracked interior plain / linear valley system → **rift** (Riftlands).
2. **Assign kinematics** (which plates, converging/diverging/transform) consistent across the globe — a boundary can't be convergent on one side and unexplained on the other.
3. **Place volcanism sparingly.** Canon (author, 2026-09-16): volcanoes and hotspots **do exist, in LOW amounts** — a few subduction arcs + hotspot chains, not excessive. (Corrects the old "no volcanoes" reading.) Cëaroi: 5 arcs (Kethara ×2, LP west, Alturëasia, Kal Torith) + 3 hotspots.
4. **Emit** `l2_type.npy` (per-cell boundary/belt class) + `l2_tectonics.json` (belt list with type, plates, kinematics) + prose in `CEAROI_L2_TECTONICS.md`, each belt citing the L1 feature it came from.

### Validation checks
- Every tall belt has a *reason* (collision > arc > hotspot); the tallest are collision sutures.
- Global kinematic closure — no orphan boundaries; convergence on one plate is balanced somewhere.
- Volcanism count is "low," matching canon; arcs sit on ocean-facing margins with a trench to pair in L3.
- Hotspot tracks are lines with an implied age gradient, oriented along plate motion.
- Riftlands classified as rift, not range.

### Pitfalls
- **Don't let stamp size alone set belt importance** — merged chains + coastline texture confound per-stamp size; use author regional ordering + density field (L1 lesson).
- **Don't over-volcano.** Low amounts is canon.
- **Don't infer plate correspondence from shape IoU** — the redraw voided old-canon positions; the author confirmed correspondence at L1. Build L2 on the confirmed positions.
- **No fjords in canon** — don't read glacial-looking coastal notches as fjords at L2 (they're ice-floe coasts/cliffs). Fjords would be an L5/glacial product anyway, and canon excludes them.

---

## §2a material-property flags
- **Peak-height ceiling** (8,011 m, illiriac rock strength) caps how tall any belt can be built in L3 — L2 sets which belts *reach* toward it (collision sutures) vs. stay low (old/northern belts, rifts).
- **Slope / cliff / canyon-wall stability** (Riftlands crater-canyon walls, Carrand Sea stepped waterfalls, Sil canyons up to 2.10 mi deep) leans on illiriac rock strength — flag before setting canyon depths/wall angles in L3. Ask whether illiriac lets Cëaroi hold steeper, deeper canyons than Earth.

## ASK-don't-decide choices at L2
- **Which drawn ranges are collision vs. arc vs. old-eroded?** Present the geometry + candidate readings; the classification changes height, width, foothills, and volcanism.
- **Where (and how many) volcanic arcs/hotspots?** Canon says "low" — confirm the specific set (the current 5+3) rather than seeding more.
- **Is a linear lowland a transform boundary, a rift, or just a valley?** (Riftlands is settled; new ones ASK.)

## Habitability read-out (L2 level)
Tectonics sets the bones of habitability. Collision sutures (Lishan+Palantine) make tall interior barriers → future rain shadows and passes that matter (airships can't clear peaks >1,000 ft above the 8,011 m ceiling → the drawn passes are strategic). Volcanic arcs bring fertile soils but hazard — kept low, so Cëaroi is not a volcano-world. The Riftlands are a distinctive, hard-to-cross but navigable-by-canyon province. Flag for the author: **the placement of collision barriers here predetermines where L6 will put deserts (leeward) and rain (windward)** — if a later climate pass strands a continent in rain shadow, moving or lowering a belt at L2/L3 is the lever. That's a drawing-decision consequence worth surfacing now.

## Tools
- **GPlates** — the community standard for plate-boundary modeling and reconstruction (if a full kinematic history is ever wanted; currently belts are inferred statically).
- Python: numpy/scipy for belt consolidation, labelling, geometry.
- `references/worldbuildingpasta` has the fullest treatment (boundary types, subduction initiation, supercontinent cycles, island-arc stages, mountain taxonomy).
- Reproducibility + local-compute notes as in L1.

## Sources
- Cëaroi: `project_cearoi_layers` (L2 state, methodology audit), `CEAROI_L2_TECTONICS.md`.
- Collision/hotspot specifics: USGS Himalaya, NatGeo hotspot volcanism (see `REFERENCES.md` → "L2 / tectonics"). Taxonomy: `references/worldbuildingpasta`, `references/artifexian`.
