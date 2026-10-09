# Author ruling R129 (2026-10-04): the stamp-moat artifact — mountains must ride the raised base, foothills graded in

Recorded by the integrator (S13, session ce718594). Chain: … R127 → R128 → **R129**. Source: the author's message in
session 2026-10-04, on the review plates.

## The author, verbatim

> *"i've seen this artifact several times, it appears when a mountain range (wspecially on an island, sits insde a
> raised plateau there is a ring around the mountains that looks like a low valley seperating it from the raised
> plains instead of the mountains sitting on and above the plains. Altruëasia (you keep mispelling it differently)
> row 4 volcanic range, row 7 island 25033, and row 8 island 25032 show examples of this clearly. It is present to a
> greater or lesser extend in many ranges and mountains. it's forgivable as an odd quirk of geology occasionally like
> how it occurs in a few places in row 5 lone-cluster upland 40001. it seems an artifact of how you treat lone
> mountains and small ranges. you aren't blending them in and lifting above surrounding terrain. you appear to be
> setting them with boundaries, then uplifting terrain around it, then never going back and adjusting the mountains
> up based on the plains and grading the mountain base/foothill to the plain/upland."*

## R129-1 — the rule

- **Where surrounding ground is raised** (island plateau contract, rough-region uplands, fjord uplands, interior
  raises), the mountains inside it **sit ON and ABOVE the raised ground**: their bases ride the local raised base,
  and their foothills grade continuously into the plain/upland. No ring valley separating a range or lone from the
  raised plain around it.
- **An occasional moat is forgivable as a geological oddity** (as in a few places of lone-cluster upland 40001), not
  as a systematic treatment.
- Named clear examples (the Altruëasia review plates): row 4's volcanic range, row 7 island 25033, row 8 island 25032;
  present to a greater or lesser extent in many ranges and mountains.
- Canon spelling: **Altruëasia**.

*(impl)*
- Recorded as defect **D47** (the stamp-moat ring). The author's mechanism reading matches the code: stamps are
  protected/fit to their own (often absolute) targets while the surrounding lift tapers to zero at their boundary,
  and nothing re-seats the mountain on the new base (`--lift-remap`, which fixed D43 by giving high cells zero lift,
  is one such mechanism; the island-contract/region precedence and the lone record-summit targets are others).
- The fix goes INTO THE MEDIUM UPDATE (R120-2's "fixing grading" scope), at source where the chain rebuilds anyway:
  the raised-base contributions add to the stamp group's base/targets (summits still respect the R22 tier caps as
  CAPS, with bindings reported — if a cap binds, the base still rises and the relief compresses; R100-5 prominence
  kept), plus foothill grading to the surrounding level. A **moat detector** joins the acceptance contract (plan H13):
  ring minima around stamp components below the surrounding upland level are flagged; allowed only as listed oddities.
- First step: measure the named examples, confirm per-case which producer leaves the ring, and spec the smallest
  source fix; then the window proof on those exact sites before the pilot.
