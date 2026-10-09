# L6 — Precipitation

**Purpose.** Produce the annual + monthly precipitation field by combining the moisture-delivery mechanisms (ITCZ convection, orographic lift, onshore flow, frontal/polar-front lifting) with the drying mechanisms (subtropical subsidence, rain shadow, offshore/cold-current coasts, continental interior), then calibrate to the canon global mean. Precipitation + temperature are the two inputs L7 (Köppen) and L8 (hydrology) run on, so L6 largely *is* the climate.

**Inputs:** L5 winds (monthly) + ITCZ + pressure, L4 SST + oceanicity, L3 topography (orographic gradients), EBM T.
**Outputs:** `l6_precip_v12.npz` (Pann full-res, Pmon coarse). Calibration target **Pann = 980.6 mm/yr** (canon). Status: v13-era parametric method built; **v3 re-run pending**.

---

## Physics this layer rests on

**Wet drivers (cookbook).** ITCZ (rising air, convective rain — the wettest band); **orographic lift** on windward mountain slopes; **onshore wind flow** (moisture off warm seas); **warm-current coasts**; **polar-front frontal lifting** (mid-latitude cyclone storm tracks).

**Dry drivers (cookbook).** Subtropical high / **subsidence** (sinking air — the desert belt); **leeward rain shadow** (warm, dry descending föhn/chinook air behind ranges); **offshore or shore-parallel wind**; **cold-current coasts** (stabilize air, suppress rain, make fog); **continental interior** (moisture exhausted before it penetrates).

**Quantitative rules of thumb (from the reference guides):**
- **Rain shadow** needs **>2 km relief** to be strong; the leeward side is both drier *and* warmer (descending air).
- **Precipitation penetrates ~2,000 km inland** before continental interiors go dry — beyond that, interiors are arid regardless of latitude.
- **Orographic amplification** scales with windward slope and incoming moisture; it's the term most sensitive to the L3 elevation-gradient helper (helper drift → 10–15% precip drift in mountain-ITCZ intersection regions — the Karas Guran lesson).

**Aridity — precipitation vs. evaporation.** Aridity is a *balance*, not just low rainfall. **Aridity Index AI = P / PET** (precipitation / potential evapotranspiration). PET is "the drying power of the atmosphere" — what *would* evaporate given the energy and demand, independent of water availability. A region with decent rain can still be arid if PET matches or exceeds P. Deserts form from **low P** (rain shadow, subsidence) **or high PET** (high net radiation, low humidity, high wind) **or both** — a two-lever system. (`wad.jrc.ec.europa.eu/patternsaridity`; `bouldercast.com`)
- Standard AI thresholds (UNEP/Middleton & Thomas 1997 — **cite to UNEP, not to the JRC page, which didn't give numbers**): hyper-arid < 0.05; arid 0.05–0.20; semi-arid 0.20–0.50; dry-subhumid 0.50–0.65; humid > 0.65.
- Cëaroi's **denser air (1.171×) and 28-hr day** affect PET: longer clear-sky days raise daytime evaporative demand in the interior/desert zones; factor this into PET rather than using an Earth default.
- The cookbook's steppe/savanna boundary is defined as the line where **evaporation = precipitation** (AI ≈ 1) — a usable hand-check against the AI field.

**The Cëaroi parametric form.** L6 v13 builds P as a product of physically-motivated factors:
`P = P_base × oceanicity × orographic × ITCZ × subsidence × lake`
(the `_meta` string on the npz records this). Each factor is a term above; the lake term is the canon `LAKE_RAD_STRENGTH = 0.30` local moisture enhancement. This is an **empirical/parametric** formulation → it **must** ship with a derivation doc (`modeling/derivations/NN_l6_precip.md`) giving every constant's basis and sensitivity.

---

## Method (v3 re-run)

1. **Set P_base** from the zonal ITCZ/subtropical/polar-front structure (L5) — wet at ITCZ and polar front, dry at the subtropical high (computed latitude ~21° annual mean — **equatorward** of Earth's 30°, because Cëaroi's 1.65× radius compresses the Hadley cell; see L5) and poles.
2. **Apply oceanicity** (distance-from-warm-ocean decay, ~2,000 km penetration; cold-current coasts suppressed).
3. **Apply orographic** lift (windward) + rain shadow (leeward, >2 km relief) using the L3 gradient helper — **use the saved versioned helper**, not a fresh reimplementation (bit-reproducibility).
4. **Apply ITCZ monthly migration** (±tilt, larger over land) for the monthly field.
5. **Apply subsidence** (subtropical dryness) and the **lake** term.
6. **Calibrate** the global mean to **980.6 mm/yr** (report the achieved value in `_meta`, e.g. "Pann 980.7 vs canon 980.6").
7. **Cross-check aridity:** compute AI = P/PET and verify the desert/steppe/savanna boundaries fall where the cookbook wet/dry drivers say they should.

### Validation checks
- Global mean hits 980.6 mm/yr; latitudinal profile has ITCZ and polar-front maxima, subtropical minima.
- Rain shadows appear behind every >2 km range on the leeward side; windward slopes wet.
- Continental interiors beyond ~2,000 km dry; cold-current coasts dry+foggy; warm-current/onshore coasts wet.
- AI field consistent with intended biome belts; steppe/savanna boundary near AI≈1.
- **Render and look** — mountain-ITCZ intersections are where helper drift and orographic over-amplification hide; eyeball those regions specifically.

### Pitfalls
- **Unsaved/duplicate orographic helper** → 10–15% precip drift in mountain-ITCZ regions that looks like a physics change but isn't (Karas Guran, v11→v12). Save and name the helper.
- **Assuming Earth's subtropical latitude** for the dry belt — use L5's computed value.
- **PET from an Earth default** — Cëaroi's air density and day length shift it.
- **No inherited fields** — re-derive on v3 fields; don't reuse v2 precip.

---

## §2a material-property flags
None direct on precipitation physics (water/air behave normally). Indirect: the orographic term depends on L3 heights, which are §2a-capped (relief ceiling) — but that flag is resolved upstream.

## ASK-don't-decide choices at L6
- **Orographic amplitude / rain-shadow strength constants** — these are empirical; present the physical range and the calibration criterion before sweeping (empirical-sweep ASK). The A=30→40→50→60 continental-heating sweep was once done *without* asking — don't repeat that.
- **Lake moisture enhancement** (LAKE_RAD_STRENGTH) — canon 0.30; confirm before changing.
- **Where the dry belt lands** relative to drawn geography — if it strands a continent, that's a §2c drift flag + a possible drawing-decision fix.

## Habitability read-out (L6 level)
This is where habitability becomes concrete. Windward coasts and slopes → wet, green, farmable. Leeward rain shadows and deep interiors → the deserts and steppes the author wants *minimized* — so each one is worth a look: is it a genuine physical consequence, or an over-amplified orographic term? The ITCZ band → reliable tropical rain (but monsoon coasts get feast-or-famine years, amplified by long seasons + any ocean dipole). Flag per §2c: **more rain / smaller deserts than canon expected → positive, keep it and note it** (the achievement bar was 78.8% habitable vs canon 68.7%, accepted as positive drift). **A new or enlarged desert → negative flag:** diagnose the mechanism (subsidence latitude? rain shadow? cold current? interior penetration?), propose a fix, wait. Many desert outcomes trace to a **drawn mountain barrier or continent position** — name that so the author can move it if they'd rather.

## Tools
- Cëaroi: `11_l6_precip.py` (parametric), L3 gradient helpers, EBM + L5 monthly inputs. numpy/scipy.
- **ExoPlaSim** for a physical GCM precip cross-check if the parametric form is ever doubted; **koppenpasta** consumes P+T downstream.
- Estimation: the parametric precip pass over the grid is **minutes**.
- Reproducibility: **derivation doc required** (empirical form); save orographic/oceanicity helpers as versioned scripts; `_meta` string with the factor product + achieved Pann.

## Sources
- Cëaroi: `project_scripts_inventory`, `project_l4_l9_v13_rebuild`, `modeling/derivations/` (L6 derivation).
- Method: the Climate Cookbook (wet/dry drivers, evap=precip boundary), `references/worldbuildingpasta` + `references/rollforfantasy` (rain shadow, penetration, orographics), aridity/PET sources. See `REFERENCES.md` → "L6 / precipitation & aridity."
