# Cëaroi — science assumptions audit (2026-09-22)

**Integrator-maintained. Status: REPORTED, one finding needs an author
decision.**

Checks this session's stated assumptions about ocean geography, land
geography, heat transport, rotation, insolation and current–climate
interaction against the sources in `CEAROI_SOURCE_LIST.md` — with particular
attention to the fact that Cëaroi is a **super-Earth (3.306 M⊕)**, where
Earth intuitions are not automatically transferable.

**Verdict summary:** the *climate and ocean scalings I used are sound*, with
two refinements I understated. The serious problem is upstream of all of
them, in the **planetary block itself**.

---

## 1. THE FINDING — the canon planetary block is not rocky-consistent

### What canon says

`canon_final/01`: **M = 3.306 M⊕ · R = 1.650 R⊕ · g = 1.215 g · CMF 36%.**
`reference/CEAROI_PLANETARY_REFERENCE.md` calls this block "internally
consistent… three ways": g = M/R² gives 1.214 ✓, density = M/R³ gives
4.058 g/cm³ ✓, and the horizon distance checks ✓.

**Those checks are arithmetic, not physical.** They confirm the numbers
agree with each other. They do not ask whether a body of that mass *can*
have that radius.

### What the physics says

Zeng, Sasselov & Jacobsen (2016), the standard PREM-based rocky relation
(valid 1–8 M⊕, CMF 0–0.4):

> **R/R⊕ = (1.07 − 0.21·CMF) · (M/M⊕)^(1/3.7)**

At **M = 3.306 M⊕, CMF = 0.36**:

| | rocky prediction | canon | gap |
|---|---:|---:|---:|
| radius | **1.374 R⊕** | 1.650 | **+20.1%** |
| density | **7.03 g/cm³** | 4.06 | **−42.3%** |
| gravity | 1.752 g | 1.215 | −31% |

A 3.3 M⊕ rocky planet is *compressed* — it should be **denser** than Earth
(5.51), not lighter. Canon's 4.06 g/cm³ is below Mars (3.93 is Mars; Cëaroi
sits just above it) at more than three Earth masses. That is not a rocky
interior.

### The trilemma

You can have any **two** of {M = 3.306 M⊕, R = 1.650 R⊕, rocky CMF 0.36}:

| hold | consequence |
|---|---|
| M and rocky composition | R = **1.374 R⊕**, g = **1.75 g** — a heavier, smaller world; the map scale changes by 17% |
| R and rocky composition | M = **6.51 M⊕**, g = **2.39 g** — crushing |
| **g = 1.215 and rocky** | M = **1.49 M⊕**, R = **1.108 R⊕** — a *modest* super-Earth, and the map shrinks by a third |
| M and R (canon as written) | ρ = 4.06 ⇒ **a volatile-rich interior**: roughly a half-water world, not CMF 36% rock |

### Why this matters beyond bookkeeping

**The radius is the map scale.** Everything downstream is built on
`RADIUS_KM = 10509`: circumference, degree-distances, cell ground-scale,
β = 2Ωcosφ/a, the Hadley terminus via Ω·a, basin widths, the 1,480 km ACC
gate, every distance in the gazetteer. Changing R invalidates the map.

And the **volatile-rich reading contradicts the surface**: a ~50% water
world at 3.3 M⊕ carries a global ocean hundreds of kilometres deep with an
ice-VII mantle floor — not 28.9% exposed land over a 3,834 m mean ocean.

### What I am NOT saying

This is not a bug to fix. It is a **speculative-fiction licence call that
has never been made explicitly**, and it should be made deliberately rather
than discovered later by someone re-deriving gravity. → **ADQ-39**, with
options: accept as licence and document; revise the composition narrative to
a volatile-rich interior while keeping the drawn surface; or change the
numbers (expensive — it invalidates the map).

---

## 2. CONFIRMED — assumptions that hold up

| claim I made | verdict | source |
|---|---|---|
| **Hadley terminus ∝ 1/(Ω·a)**, giving 20.8° | **CONFIRMED.** Held–Hou axisymmetric theory scales the cell edge with the angular-momentum-conserving wind, which depends on **both** Ω and a. Radius compresses, slow rotation widens; the product governs | Showman/Cho/Menou; Kaspi & Showman 2015 |
| The rotation-only estimate would put the terminus *poleward* of Earth's 30° — the classic trap | **CONFIRMED** — and avoided | same |
| **β = 2Ωcosφ/a = 0.518× Earth** | **CONFIRMED** — 0.855/1.65 = 0.518 exactly, matching canon | textbook; consistent with the above |
| **Gyre transport ∝ curl(τ)/β**, so a bigger, slower planet gets several× Earth's gyres | **CONFIRMED** — Sverdrup balance; β at half Earth's roughly doubles transport for the same forcing. Measured S subtropical 78 Sv against canon's 75 | Stommel/Munk/Sverdrup |
| **Narrow, steep shelf ⇒ stronger upwelling ⇒ drier coast** (the ADQ-35 ruling) | **CONFIRMED, with a refinement**: a steeper shelf gives **more intense but *narrower*** upwelling; a gradual shelf gives weaker, more dispersed upwelling. So the drying is sharper and more coastally confined than I implied | Roles of shelf slope and wind on upwelling (ScienceDirect); JPO 1984 |
| **A trench can only dry a coast, never wet one** | **CONFIRMED** — the mechanism is one-directional | same |
| **Ocean mean depth 3,834 m** | **CONFIRMED as a deliberate +4.1% over Earth's 3,682 m** (NOAA/WHOI 2010). The build brief said "4.0% deeper" — the intent and the number agree | NOAA |
| **Shelf ≈ 8% of ocean area** | **PLAUSIBLE** — 7–8% is the commonly cited Earth figure, but I could not source a definitive global NOAA number. Labelled as a comparison, not a validated target | NOAA (definitions only) |
| **Northern circumpolar closure above +55°** | **CONFIRMED against canon** (canon: "land closes every circle 50–78°N") — an independent measurement agreeing with a canon claim | in-repo measurement |
| **Island rule (Godfrey) is required, not optional** | **CONFIRMED** — pinning ψ = 0 on all landmasses forbids circulation *around* any of them, which would force the ACC to zero. The prior chain's header documents the same discovery | prior work; Godfrey 1989 |

---

## 3. REFINEMENTS — things I understated

| # | what I said | what the sources say |
|---|---|---|
| 1 | **Rossby broadening ×1.170**, from 1/Ω alone | The *ocean* internal Rossby radius goes as **√(g′)/f ∝ √g/Ω**. With g = 1.215×, that is **√1.215/0.855 = 1.289×**, not 1.17×. **Eddies and boundary-current widths are ~29% broader, not 17%.** The 1.17× figure is right only for the rotation contribution in isolation |
| 2 | Hadley **width** scales with Ω·a — and I stopped there | Cell **strength** also rises with **gravity** (Kaspi & Showman). At 1.215 g, Cëaroi's Hadley circulation should be somewhat *stronger* than Earth's at the same width. My L5 set the belt *positions* from physics but the wind *speeds* from declared parameters, so the strength dependence is unmodelled — recorded as debt |
| 3 | I treated the Held–Hou scaling as clean | The full relation also carries √(gH·Δ_H) where gH = RT/M_air — independent of gravity, but **not** of temperature or atmospheric composition. It assumes Earth-like thermal structure. And axisymmetric theory is a *leading-order* estimate that eddies modify. The 20.8° is a good first number, not a precise one |

---

## 4. NOT CHECKED — stated so it is not mistaken for verified

- **Insolation and the stellar block.** Not independently verified this
  session. It is configuration-derived (so still "valid" under §3b) but
  unaudited against sources.
- **Tidal evolution of the 28-hour day.** A 3.3 M⊕ planet with a large moon
  at 508,748 km has a despinning history; whether 28 h is consistent with
  that history and the system's age was not checked.
- **Atmospheric retention and composition** at 1.15 atm with escape velocity
  ~1.42× Earth's. Plausible on its face (high escape velocity favours
  retention) but not modelled.
- **Ice-VII / high-pressure ice phases** — only relevant if the volatile-rich
  reading of §1 is adopted.

---

## 5. On the bot-blocked source

`madelinejameswrites.com/worldbuilding-guide` blocks automated access. **No
bypass was attempted, and none was needed** — the guide and its 19
sub-articles were already extracted into
`reference/external/madelinejames-worldbuilding-guide.md` (Sept 2026). This
is §3a working exactly as intended: the answer was in the repository.

I would not circumvent a site's bot protection on request; where a source is
genuinely unreachable the honest options are to use what is already held, to
have the author supply the text, or to cite an accessible equivalent.

---

## 6. What changes as a result

| item | change |
|---|---|
| ADQ-35 trench ruling | **stands** — confirmed, with the refinement that the drying is narrower and sharper than stated |
| L5 Hadley terminus | **stands** — 20.8° confirmed from first principles |
| L5 wind *strength* | **debt recorded** — gravity dependence unmodelled |
| Rossby broadening figure | **corrected 1.17× → 1.289×** for ocean features |
| Ocean mean depth target | **stands** — deliberate +4.1% over Earth |
| Planetary block | **ADQ-39 raised** — the mass/radius/composition trilemma |
| `CEAROI_SOURCE_LIST.md` | created; master prompt §3c now points at it |
