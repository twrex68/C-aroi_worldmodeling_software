# Author rulings — 2026-09-22 (R48)

Recorded by the integrator (S9). Authority: the author's session instruction
of 2026-09-22 to analyse scientific and worldbuilding sources, check this
session's assumptions against them, build a source list, and reference it
from the master prompt.

---

## R48-1 — STANDING REFERENCE: `CEAROI_SOURCE_LIST.md`, master prompt §3c

Created `CEAROI_SOURCE_LIST.md` and added **master prompt §3c — "Check the
source list before asserting physics"**, completing the §3 block
(§3a search prior work · §3b the new map invalidates old numbers ·
§3c check the source list).

The list puts **in-repo material first** (free to read under §3a), then
external sources grouped by the question they answer: planetary structure
and mass–radius in the super-Earth regime; atmospheric circulation at
non-Earth rotation rates and radii; ocean circulation and upwelling; and
NOAA / NIST / Copernicus / IPCC Earth baselines.

§3c carries the rule that matters most for this world: **Cëaroi is a
super-Earth with a 28-hour day, so Earth intuitions do not transfer
automatically. A deviation from an Earth value is a finding only when the
SCALING is violated, not when the value differs.**

## R48-2 — The bot-blocked source needed no bypass

`madelinejameswrites.com/worldbuilding-guide` blocks automated access. **No
circumvention was attempted, and none was needed** — the guide and its 19
sub-articles were already extracted to
`reference/external/madelinejames-worldbuilding-guide.md` (Sept 2026), along
with worldbuildingpasta, rollforfantasy and artifexian. §3a, written
yesterday, paid for itself on its first real use.

Recorded for the future: the integrator does not circumvent a site's bot
protection. Where a source is genuinely unreachable the honest options are
to use what is already held, to have the author supply the text, or to cite
an accessible equivalent.

## R48-3 — Assumptions audit: sound scalings, two refinements

`CEAROI_SCIENCE_ASSUMPTIONS_AUDIT_2026-09-22.md`.

**Confirmed:** Hadley terminus ∝ 1/(Ω·a) → 20.8° (Held–Hou; the rotation-only
estimate would have put it poleward of Earth's 30°, the classic trap);
β = 0.518× Earth; gyre transport ∝ curl(τ)/β, so a bigger slower planet gets
several× Earth's gyres; **narrow steep shelf ⇒ more intense upwelling**, so
the R47-4 ruling that *a trench can only dry a coast* is right; ocean mean
3,834 m as a deliberate **+4.1% on Earth's 3,682 m** (NOAA/WHOI 2010); the
northern circumpolar closure; and the necessity of the Godfrey island rule.

**Refined — two things understated:**

1. **Ocean Rossby broadening is 1.289×, not 1.170×.** The internal Rossby
   radius goes as √g/Ω; I quoted the rotation contribution alone. Eddies and
   boundary currents are ~29% broader than Earth's, not 17%.
2. **Hadley cell *strength* rises with gravity** (Kaspi & Showman), and at
   1.215 g that is not negligible. L5 set belt *positions* from physics but
   wind *speeds* from declared parameters, so the strength dependence is
   unmodelled — **debt recorded**.

**Stated as unchecked, so it is not mistaken for verified:** insolation and
the stellar block; the tidal evolution history of the 28-hour day;
atmospheric retention at 1.15 atm.

## R48-4 — FINDING: the planetary block is not rocky-consistent (ADQ-39)

Canon carries **M 3.306 M⊕ · R 1.650 R⊕ · g 1.215 g · CMF 36%**, which
`CEAROI_PLANETARY_REFERENCE` calls "internally consistent three ways".
**Those checks are arithmetic, not physical** — they confirm the numbers
agree with one another, not that a body of that mass can have that radius.

Against Zeng, Sasselov & Jacobsen (2016), the standard PREM rocky relation:

| | rocky prediction | canon | gap |
|---|---:|---:|---:|
| radius | 1.374 R⊕ | 1.650 | **+20.1%** |
| density | 7.03 g/cm³ | 4.06 | **−42.3%** |

A 3.3 M⊕ rocky planet is compressed and should be **denser** than Earth, not
lighter than Mars. Canon's radius implies a **volatile-rich (roughly
half-water) interior**, which contradicts both CMF 36% and a 28.9% land
surface over a 3,834 m ocean.

**This is a speculative-fiction licence call that has never been made
explicitly, not a bug.** It is raised now because **the radius is the map
scale** — circumference, degree-distances, β, the Hadley terminus via Ω·a
and every gazetteer distance rest on 10,509 km — so it should be decided
deliberately rather than re-discovered later by someone checking gravity.
Options in **ADQ-39**.

## R48-5 — PDF held pending an install

A consolidated PDF of the reference corpus was requested conditionally. No
PDF library is present (reportlab, fpdf, weasyprint, pypandoc all absent;
no pandoc binary), and installs go to the author under the R15 compute and
install policy. **Held, not silently skipped** — one word authorizes
`reportlab` and the bundle follows.

---

**Consequent open item:** ADQ-39 (the mass/radius/composition trilemma).
