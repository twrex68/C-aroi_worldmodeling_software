# Author rulings R117 (2026-10-02): batches 30–31 and the open S12 items

Recorded by the integrator (S12, Opus). Chain: … R115 → R116 → **R117**. The source is the author's reply in session 2026-10-02 to the
open-items index (`AUTHOR_DECISION_QUEUE.md`). The author's words are quoted exactly; *(impl)* marks the integrator's reading.

The author also gave a process warning:

> *"I am concerned based on how this is progressing that you are not being careful and are not making efficient use of lower tier
> models for subagents. If you do not do your best to produce high quality mistake free results while minimizing token and financial
> costs by efficient use of agents, and careful checking, then I will continue this session in another model and kill this one."*

## R117-1 — THE FJORD RULE APPLIES NOW, ON EVERY FJORD COAST (ADQ-183, superseding the two-mouth design)

> *"ADQ-183 there should be more new fjord mouths then this. the instruction was to traverse the existing fjord country shore, identify
> 40% of the canyons that meet the shoreline but are not fjords with the bias towards larger accounting for the tributary system and
> using the rules loaded in the beginning of the session. Then carve those down and grade back to create the new fjords. Based on that
> ruling their should be dozens if not low hundreds. The fjord mouth width should be the width of the canyon that was selected, the
> depth at that point in the center is 100m with sharp floors so Fjord bottoms are U shaped, narrow shores that drop quickly to the max
> depth at that point (say dropping by 10% of current fjord max depth per 10m from shore, so if it's 100m at that point it should drop to
> max depth 100m from shore)."*

**The rule.** Two sources combine: "the rules loaded in the beginning of the session" (`ChatGPT/s12v2 audit/medium_handoff_v1/AUTHOR_REQUEST.txt`
and its three follow-ups) and this answer.

- **Where:** the shore of the existing fjord country (the fjord regions).
- **Candidates:** the computed canyons and valleys that meet the shoreline and are not already fjords.
- **Selection:** 40% of them by count, biased toward the larger, with size measured over the whole tributary system.
- **Mouth:** the width of the selected canyon at the shore. The centre depth there is 100 m below sea level.
- **Cross-section:** U-shaped with a sharp floor. From each shore the depth increases by 10% of the local maximum depth per 10 m, so it
  reaches the maximum 100 m from the shore.
- **Upstream:**
  - the depth decreases continuously by 5 m per 8–15 km;
  - every branch of the selected system is treated, inheriting its fork depth;
  - this continues until the valley ends or the bed reaches sea level.
- **Banks:** the land is graded back to the new fjord.
- **Expected result:** "dozens if not low hundreds" of new fjords.

*(impl)*
- **Timing.** The medium-update package had scheduled this rule AFTER the bathymetry, and the integrator had not made that clear. It is now
  done BEFORE the bathymetry, so that the marine stage joins the real fjord mouths. The base stitch b2 includes it.
- **The two R13 fjords** (R116-4) are opened under the same rule, with the mouth taking the fjord's natural width at the crossing. The 4 km
  channel design (`l3_fjord_mouth_v1`) is superseded.
- **Scope.** The fjord coasts are the fjord-region sheets: LP, Kethara, Kal Torith and Arisca-Ulthwain south (R94 / R95 / R104-6). Any
  Sironia or Maris fjord country is reported, not assumed.
- **Resolution.** At the sheets' 0.4–2 km cells the 100 m walls are narrower than one cell. The channel is therefore stored as a
  flat-floored, steep-walled section, and the U profile is recorded in the ledger for the finer marine and render stages.
- **New shores** take the R107-7 1,100 m sea-cliff rule (`l3_sea_cliff_collapse_v1`).
- **Proposals.** The eligibility thresholds and the selection weight are [PROPOSED] and shown on plates (the medium package already
  separates these from the author's numbers). The 40%, −100 m, U shape, 10% per 10 m, 5 m per 8–15 km and all-branch treatment are
  AUTHORED.

## R117-2 — the plates (ADQ-184)

> *"the fjord plates do not give any context on what is being shown or asked, it is incredibly zoomed in at low resolution with little
> to no supporting information. Based on my answer for ADQ 183 I cannot tell if you have misinterpreted the fjord contracts/rules/process
> entirely or if you are trying to show a clarifying example in a manner that is impossible for me to interpret."*

ADQ-184 is withdrawn; R117-1 replaces it.

*(impl)* **Every author plate from now on carries:**
- a locator inset showing where on the continent or world;
- a readable extent with a scale bar and latitude / longitude;
- before and after;
- a legend;
- a caption that says what is shown and what is being decided.

Overview plates come first and zooms second.

## R117-3 — the old sea floor (ADQ-188)

> *"Old sea bathymetry is to be discarded unless it was part of this recent rebuilds discussion on habitability. The northern seawalls
> only purpose was to create basins in which we get proper current diversion for creating the scandinavia and scotland conditions on
> northern land."*

*(impl)*
- **What is discarded.** The new bathymetry is built FRESH on the new coasts from the province registry and the authored controls. The v7
  bed geometry (shelves, slopes, the plain, the ring trenches) is not carried.
- **What is kept.** Only the habitability and climate controls survive:
  - the sea walls' FUNCTION, meaning the walled basins and the crest and mouth gates that divert the current for the Scandinavia / Scotland
    conditions;
  - Minith;
  - the circumpolar passage;
  - the authored deeps (R43-3, R115, R116);
  - the 3,834 m mean.
- **ADQ-188 resolves as (a).** Inside the wall zone the old ring-capped floor goes. The walls are re-realized for their purpose and are
  checked by the basin, crest and mouth function, not by v7's cells.
- **T0 is not run as a tracked 65 km generation** (it would only re-patch v7). Its proven trench rules (R115-1/2, R116-1/2) go directly into
  the fresh structural realization (B-2).

## R117-4 — where ordinary trenches stop (ADQ-189)

> *"ADQ-189unclear whats being asked and what the options are and what they influence (cosmetics of sea? or real driver of currents/climate)"*

*(impl)* This is an integrator decision, now explained, not an author question.
- **Why it can be decided here.** The trench reaching the inland water body at 38–45°N was a chaining bug: it bridged over land. A trench
  belongs on an open-ocean margin. No authored climate goal depends on it.
- **The decision.** Trench pieces join only across water, and an ordinary trench stops where it faces less than about 700 km of open water.
  This applies to B3's continuation and to B7.
- **What it influences.** Mostly sea-floor shape. Depth enters the ocean model only through friction, and this affects one inland water body
  of about 0.5 M km². The effect goes into the pending coupled climate replay (R115-1). The author may override.

## R117-5 — reference downloads (ADQ-187): **yes**

> *"yes, I am also installing ArcGIS Pro on this machine"*

*(impl)* The catalogued ETOPO windows may be fetched (about 430 MB). ArcGIS Pro is noted as a tool that may become available. Nothing
depends on it, and any use of it is checked locally first.

## R117-6 — fjord-mouth sill depth (ADQ-186): **(a) 170 m**

> *"ADQ-186A"*

*(impl)* This applies to the two R13 fjords. A sill rule for the new R117-1 fjords is the marine stage's design. If it differs from 170 m,
it comes to the author on a plate.

## R117-7 — PASSES ARE RAISED HIGH PLAINS (ADQ-102, changed)

> *"ADQ-102 these should not be extreme saddles, the entire pass area should be slightly raised (so if the mountains around it have
> average ridge heights at 5000m, the pass base elevation should be 3500m, with the saddle portion rising to 4000m, these are examples not
> hard numbers.) the large map marked pass areas should be thought of as high flat plains uplifted between mountain bands. They are not as
> rough or high as the mountains they sit between, but they are significantly higher then the plains/foothils they attach too, but lower
> then the mountains."*

*(impl)*
- **The shape.** A drawn pass area becomes a raised, smoother high plain between the mountain bands. With the example's proportions, the
  base is about 70% of the flanking ridge mean and the saddle about 80%; these are guidance, not hard numbers. It stays clearly above the
  plains and foothills it joins and below the mountains.
- **When.** It is an interior land change, so it goes to the MEDIUM UPDATE (terrain), with the stitch tiles rebuilt afterward. It does not
  touch the coasts the bathymetry joins.

## R117-8 — confirmations

| item | the author | what it means |
|---|---|---|
| ADQ-103 | *"accepted"* | measured after the carving |
| ADQ-104 | *"accepted, presuming that generates detail at norway/scandinavia reference, Remember to compare against like areas, not norway against the whole of the northern portion of two large continents, when judging fidelity and detail"* | 35 Myr. *(impl)* Fidelity is judged on equal-extent windows of like terrain (a fjord window beside a Norway window of the same size and scale), never a whole region against one reference |
| ADQ-105 | *"yes"* | closed sub-basins drain underground |
| ADQ-108 | *"yes, if islands are changed in the future as needed, we will do point updates and iterations. Island changes will only be to surface geometry and never to an extent that would impact global climate."* | as built |

## R117-9 — large closed mountain basins (ADQ-109)

> *"ADQ-109 as built, for significantly large closed basins in mountains (over 1000KM squared) presume/create a valley pathway through the
> mountains that grades towards a plain or shore as an escape route for rivers/lakes in the valley. We can leave UP TO 1 large basin per
> continent as endorheic as long as we balance inflow and outflow to avoid excessive salt lakes."*

*(impl)*
- Every closed mountain basin over 1,000 km² gets an outlet valley graded through the range toward a plain or the shore.
- At most one large basin per continent may stay endorheic, with its inflow and outflow (evaporation) balanced so that no excessive salt lake
  forms.
- This goes to the MEDIUM UPDATE's terrain-derived routing (M-5), together with D38.

## R117-10 — fjord detail everywhere (ADQ-133)

> *"ADQ133 go with option that gives detail similar to LP, all fjords should have high detail and obey fjord carving rules."*

*(impl)*
- Every fjord coast reaches at least LP's level of fjord detail under the fjord carving rules. Kethara's built G5 meets it.
- Kal Torith's fjord strip (ADQ-136, below LP's level) and Arisca-Ulthwain's fjords are brought up to it in the medium update, judged on
  like-for-like windows (R117-8).

## Still open after R117

- ADQ-185, the reef-width model (not answered).
- ADQ-132 / 134, 136 (folded into R117-10), 137 + D34, 138.
- ADQ-107: recommended closed as superseded by M-5.
- The deferred items in the queue's index E.
