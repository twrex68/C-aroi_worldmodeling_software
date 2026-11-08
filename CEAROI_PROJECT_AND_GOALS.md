# Cëaroi — What This Project Is, and What It Is For

**29 October 2026 author scope update:** The author ratified the [finished-globe product charter](ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md). For that release, **L9 is hazards and biomes come later** (`AUTHOR_DECISION_QUEUE.md`, 29 October full-globe scope). The September L9-biomes wording below is preserved as the historical project statement; it no longer defines this release boundary. The author requires precipitation, launch storms and winds on the **16 model phases** in the final offline browser globe.

**Written 2026-09-15.** This is the orienting document. Read it before the technical ones; it
says what the work is in service of, where it stops, and what standard it is held to.

---

## 1. Cëaroi in one page

Cëaroi is a planet of a mid-F star, and almost nothing about living there is calibrated to a
human year. It is larger than Earth — 6,530 miles of radius, 1.215 g at the surface, air half
again as dense at sea level. Its day runs **28 hours**. Its year runs **620 Earth days**, which
is **531 of its own days**, and that single fact bends everything downstream: seasons last
nearly twice as long as ours, so the land swings **1.2–1.6× further** between summer and winter
than Earth's does at the same latitude, and a harvest is a shorter, fiercer event inside a
longer, harder year.

It is a **subtropical planet**. Half its land lies within 25° of the equator — Earth manages
28% — and less than a quarter sits poleward of 40°, where Earth puts half. The consequence runs
through everything: a broad hot middle, deserts that are a fact of geography rather than a
narrative choice, narrow temperate margins that are correspondingly precious, and a modest but
real polar cap at each end.

Its temperate, rain-fed, oceanic country — the closest thing Cëaroi has to Scotland or Norway —
is **not** in the far north where it was first looked for. It is on the **western seaboard of
Maris**, between roughly 47° and 57° north, where the prevailing westerlies come off warm water
and onto the land. The far north has something different and stranger: three walled seas whose
overturning circulation keeps harbours open through a winter that freezes the land solid behind
them. A warm port on a cold continent.

## 2. What the project is for, in priority order

**First, the world itself.** Cëaroi is the project. The satisfaction is a planet that holds
together when someone pulls on it — where the deserts are where deserts must be, the rivers run
where water must run, and a reader who knows a little science finds the map answering questions
rather than dodging them.

**Second, the novel.** The world's near-term output is prose. The model exists so that when
writing reaches a region that has never been explicitly defined, the answer is already there —
what grows, when it rains, how long the winter is, what the sea does — and so that the planet
*suggests* situations: the chokepoint that must be fought over, the year the monsoon failed,
the port that stays open when every other one closes.

**Third, a game setting.** A TTRPG use is a plausible later destination and the world is being
built so as not to foreclose it — travel times, seasonal hazards and regional resources all fall
out of the same substrate — but no material is being authored for it yet.

## 3. Where the modeling stops

**The quantitative model ends at L9: biomes, plus a globe with overlays.** That is the finish
line, and it is close.

Everything above that line is **authored**, not derived: peoples, nations, languages, religions,
history, characters, the rules of illiriac manipulation. The model is the ground they stand on,
consulted as a reference — never a generator of culture. Nothing about a society will be
inferred from its rainfall.

Remaining to reach the line: **L8 hydrology** (drainage basins, river networks, lake balance)
and **L9 biomes**, then the globe. L1–L7 are built.

## 4. The diegetic principle

**The physics is in-world knowledge.** Cëaroi's inhabitants can and do reason about their
planet, and the model's findings are things people know, argue about, navigate by, and get
wrong. This is the sharpest constraint on the project, because it means the model is not
background — it is *material*.

Concretely, from what the model has already established:

- **The calendar is a live problem.** 620 Earth days to the year, 531 local days, and no clean
  division into anything. Whatever reckoning Cëaroi uses is a human invention over an awkward
  number, and competing calendars are a natural source of friction between peoples. A
  translation table between the modelling convention (30-day months) and an in-world calendar
  is a culture-layer job, and it is a *story* job as much as a bookkeeping one.
- **Sailing and campaign seasons** follow from the wind belts, the monsoon, and a calm belt
  near 31°. These are the kind of thing a navigator or a quartermaster would have opinions
  about.
- **The northern drift** that keeps three seas' harbours open is exactly the sort of fact a
  maritime culture would know empirically long before explaining it — and could lose, or
  believe it was losing.
- **Short, intense growing seasons** at high latitude mean storage, preservation and the
  seasonal calendar are load-bearing cultural facts, not set dressing.
- **The west coast of Maris is the good land**, and its north shore is not. That asymmetry sits
  on one landmass and is visible to anyone who lives there.

When the model produces a striking result, the question to ask is not only "is it right?" but
"who on Cëaroi knows this, how did they learn it, and what do they do about it?"

## 5. The standard: defensible, not perfect

The world must be **defensible to a scientifically aware reader** — someone who knows that
westerlies blow west to east, that deserts sit under subtropical highs, that warm currents make
mild coasts — **not to a climatologist.** That reader will notice a rainforest in a rain shadow.
They will not, and cannot, check whether a named coast is 5.4 °C or 6.9 °C.

This distinction is load-bearing and was earned the hard way. The rule that follows from it:
**iterate until the planetary-scale metrics stop moving, then quote the residual local spread as
an uncertainty band rather than chasing it.** Northern coastal temperatures currently carry a
stated **±1.5 °C**. The full reasoning is in `SCOPE_AND_STOPPING.md`.

What the model *is* held to: Earth benchmarking before any scaling is trusted; conservation
budgets checked before results ship; bounds proved rather than clamped; every empirical constant
documented with its basis and its sensitivity. That standard has caught real errors — a land
heat capacity that gave *Earth* a +34 °C Arctic summer, an ocean solve four versions stale, a
precipitation total compared against a threshold on the wrong length of year.

## 6. Two registers of document

Because this material is eventually headed for the **World Anvil wiki**, everything written here
belongs to one of two registers, and they should not blur:

**Canon — for readers.** What is true on Cëaroi. The year is 620 days. The Marisian west coast
is temperate and rain-fed. The northern seas stay open in winter. No model versions, no
constants, no uncertainty bands, no mention that any of it was computed.

**Scaffolding — for me and future sessions.** How we know, what it cost, what is uncertain, what
is still wrong. `VERSION_LOG.md`, the derivations, the risk register, the handoff. Never
public-facing, and never trimmed for tidiness: the failures recorded there are the reason the
results can be trusted.

A number that moves by a version is scaffolding. A number the world can be built on is canon.
**Promote deliberately, and not before the layer it came from is finished.**

## 7. Where things stand

| layer | state |
|---|---|
| L1–L3 masks, terrain, sea floor | built |
| L4 ocean circulation, thermocline, SST | built, frozen at v24 pass 2 |
| L5 winds | built |
| EBM + 2-D temperature | built |
| L6 precipitation (with monsoon) | built, v26 |
| L7 Köppen | built, v26 |
| **L8 hydrology** | **not started — next** |
| **L9 biomes** | **not started** |
| **globe + overlays** | **not started** |

Current climate, area-weighted over land: 17% tropical, 45% arid, 19% temperate, 8% continental,
11% polar. True desert is 29% — double Earth's, and geographic in origin rather than chosen.

Known open items, in priority order, are in `HANDOFF_2026-09-15.md` §6. The two that matter most
to the fiction: the winds do not reverse seasonally (so the monsoon is a forcing, not a
reversal), and the polar class is under-represented because land has no snowmelt sink.

## 8. How the work is run

Standing instructions live in `prompts/CEAROI_MASTER_PROMPT_physical.md`. The rules that matter
most in practice:

- **Ask, don't decide.** Where a hand-drawn map could reasonably mean more than one thing on the
  ground, the candidate readings and their physical consequences go to the author, who chooses.
- **No inherited fields, no lazy reasoning.** A field is derived from the version being built or
  it is not used.
- **Habitability bias is kept, and every application is logged.** The world is allowed a thumb on
  the scale toward being livable; it is not allowed an unrecorded one.
- **Report, don't tune.** Shortfalls are diagnosed and stated. Only correctness bugs are fixed.
