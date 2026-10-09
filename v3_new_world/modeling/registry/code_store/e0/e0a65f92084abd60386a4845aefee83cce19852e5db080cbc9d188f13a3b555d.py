# -*- coding: utf-8 -*-
"""patch_master_prompt.py -- add the no-shortcuts rule to the physical master prompt.

Author instruction, 2026-09-14: "update prompts to include not to use lazy shortcuts or
reasoning when iterating and building... this sounds like the result of a re-use of old
version data/figures when not appropriate instead of updating and re-deriving, even when
given permission to update and re-derive."

The diagnosis was correct. v17 and v18 both shipped a 2-D temperature field whose entire
longitudinal pattern was read from l5_winds_v16.npz and pasted onto the current zonal
profile, under a current version label, after a full re-derivation had been authorised.
"""
import io, sys

P = "prompts/CEAROI_MASTER_PROMPT_physical.md"
NEW = u"""
**No inherited fields, and no lazy reasoning when iterating** (added 2026-09-14, author
instruction). When a re-derivation is authorised, everything the rerun touches is
re-derived. A field that is present on disk is not evidence that it is current. Three
specific failures to avoid, all of which happened:

- **Inheriting a field across versions.** v17 and v18 built the 2-D temperature field as the
  current zonal profile plus v16's longitudinal pattern, so every layer above ran on two
  calibrations at once — a different `alpha_warm`, a different `A`, and an ocean heat term one
  of them did not have. If a field is being carried forward deliberately, say so in the
  version log and state why; if it cannot be defended that way, re-derive it.
- **Deriving a quantity from a convenient subset.** `q_ocean` took `median(h where h > 0)` over
  seas that are 96–100% outcropped — 2.1% of the cells, and the least representative 2% —
  making every decay length 3.4× too long. Before taking a statistic, check what fraction of
  the population it was computed over, and whether that fraction is representative.
- **Running a loop once and calling it converged.** The chain is an outer loop: q_ocean → EBM →
  2-D field → winds → ocean → thermocline → SST → q_ocean. Run it until the quantity being
  argued about stops moving, and REPORT the movement per pass and the contraction ratio. One
  pass is a first iterate, not an answer.

Two habits that catch this class of error cheaply, and both earned their place:

- **Render the fields and look at them.** Scalar tests pass on fields with visible artifacts.
  The v19 figures found a 19.8 °C hot spot at 59°N and 15% of sea cells warmer than their own
  inflow water, after every budget and edge test had passed.
- **Prefer a bound you can prove to a clamp you have to choose.** If a term needs a clamp to
  be presentable, the clamp is the result. An upwind advection-relaxation solve carries a
  maximum principle; a local balance carries nothing, and v17's ±15 °C clamp was setting two
  of the four northern coasts.

"""
src = io.open(P, encoding="utf-8").read()
anchor = u"\n## 2. Art representation vs physical geography"
if src.count(anchor) != 1:
    sys.exit("ABORT: anchor found %d times" % src.count(anchor))
if u"No inherited fields" in src:
    sys.exit("ABORT: rule already present")
io.open(P + ".pre-v19.bak", "w", encoding="utf-8").write(src)
io.open(P, "w", encoding="utf-8").write(src.replace(anchor, NEW + anchor))
print("patched %s (+%d lines)" % (P, NEW.count("\n")))
