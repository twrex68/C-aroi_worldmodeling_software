"""canon_v14_edits.py -- overwrite canon to the v14 state. Run on the device.

Every replacement is exact-match-once; a miss raises rather than silently doing nothing.
Backups were taken as _pre-v14_*.bak before this ran.
"""
import os, sys

BASE = os.path.expanduser("~") + "/mnt/Cëaroi Worldbuilding/canon_final"

EDITS = [
 # ---------------- 02 geology NARRATIVE -----------------------------------------------
 ("02_geology_and_tectonics_NARRATIVE.md",
  "- **The Sill** — a submarine ridge across the mouth of the northern sea, its crest about 1,400 ft below the surface, invisible on any chart, but the geological key to whether warm water ever reaches the far north (see the oceans document).",
  "- **The Northern Sea Walls** — the geological key to whether warm water reaches the far north, and invisible on any chart. The north polar ocean is open: the three shields stand as islands in it, and no enclosed \"northern sea\" was ever drawn. What closes it is sea floor, not coastline — a submarine ridge running right around the polar ocean at 56°N with a crest about **2,000 ft** down, and meridional ridges climbing from it to the pole. Together they partition the polar ocean into **three walled seas** — the **Marisian** (35–115°E), the **Torithic** (180–250°E) and the **Sironian** (310–30°E) — each entered over a single mouth whose crest lies about **1,400 ft** down. Nothing breaks the surface; a ship crosses all of it without seeing anything. The origin of the meridional walls is an open question for the tectonic record (see Open Items)."),

 # ---------------- 02 geology REFRESHER -----------------------------------------------
 ("02_geology_and_tectonics_REFRESHER.md",
  "The Sill (submarine ridge, crest ~1,400 ft deep, gates N overturning)",
  "The Northern Sea Walls (ring ridge at 56°N, crest ~2,000 ft, + meridional ridges to the pole; partition the polar ocean into the Marisian, Torithic and Sironian seas, each entered over a ~1,400 ft mouth; gate N overturning; nothing breaks the surface)"),

 # ---------------- 03 oceans NARRATIVE ------------------------------------------------
 ("03_oceans_winds_currents_NARRATIVE.md",
  "**The far north is waiting on the Sill.** In a purely wind-driven ocean, no warm water reaches much past 55°N, and every northern coast currently runs slightly colder than its own zonal mean. The Sill — a shallow submarine ridge across the mouth of the northern sea — is the geometry that could change that, letting warm surface water in while trapping the cold dense water forming behind it, the way Earth's Greenland–Scotland Ridge feeds the North Atlantic Drift. Modelling the overturning it enables is a later layer's job, and it matters more than older notes implied: under the current steep temperature profile a mild northern coast needs something close to the +10 to +15 °C of warming Earth's drift supplies, not the mere +4 °C the retired flat profile suggested.",
  "**The far north is warmed by three walled seas.** A purely wind-driven ocean gets no warm water much past 55°N — modelled directly, every northern coast came out at or below its own zonal mean, between −3 and −0.4 °C, which on Earth is the Labrador coast. Wind alone cannot do it, and no amount of steering changes that: a drift like Earth's North Atlantic is the surface limb of an **overturning** cell, and an overturning needs somewhere for dense water to be trapped.\n\nThe north polar ocean, as drawn, traps nothing — it is open water three quarters of the way round every latitude circle from 52°N to 64°N, with escape routes running to 6,400 m. So the trapping is built into the **sea floor**: a ring ridge at 56°N crested about 2,000 ft down, meridional ridges climbing to the pole, and three walled seas — **Marisian**, **Torithic**, **Sironian** — each entered over one mouth about 1,400 ft down. Nothing breaks the surface, so no coastline and no chart changes.\n\nEach sea then works the way Earth's Nordic Seas do. Winter cooling makes dense water; the ring traps it below the crest so it pools instead of dispersing; when the pool tops the crest it spills as a hydraulically-controlled overflow of roughly **9.5 Sv**; and continuity pulls an equal volume of warm surface water in over the mouth to replace it. That inflow is the drift. Its heat, spread across a sea of six to eight million square miles, amounts to **18–20 W/m²**.\n\nThe result is a genuinely maritime far north. **Lishan/Palantine's north fjord coast runs ~6.7 °C annual and ~1.9 °C in winter; Sironia ~6.2 and ~1.3; Maris ~4.9 and ~0.0; Kal Torith ~4.4 and ~−0.5.** On Earth the Norwegian Sea coast at the same latitudes runs 5–8 °C annual and 3–6 °C in winter, and the drift-less Labrador coast runs 0–2 and −1.8. Cëaroi's northern coasts sit at the cold end of the Norwegian range — **northern Norway rather than Bergen**, but unmistakably Scandinavian rather than subarctic.\n\n**A retired figure.** Older notes asked for \"+10 to +15 °C above the zonal mean,\" borrowing the way Earth quotes Norway's anomaly. That measure does not transfer. Earth can use it because most of that latitude band — Labrador, Siberia, the North Pacific — stays cold, so the zonal mean is a cold reference. On Cëaroi all three northern seas are warmed together, the zonal mean rises with the coasts, and the anomaly cancels to under +2 °C while the coasts themselves are mild. **Northern coast temperatures are canon in absolute terms**, as given above, not as a zonal anomaly."),

 ("03_oceans_winds_currents_NARRATIVE.md",
  "- **The overturning the Sill enables** can now be modelled, and it sets the real temperature of the northern coasts.",
  "- **The overturning the sea walls enable** has been modelled (v14) and sets the temperature of the northern coasts. What remains open is the **tectonic origin of the meridional walls**, and the **abyssal water mass** the enclosed basins imply — old, poorly ventilated and oxygen-poor, with consequences for deep biology."),

 # ---------------- 03 oceans REFRESHER ------------------------------------------------
 ("03_oceans_winds_currents_REFRESHER.md",
  "- **The Sill** (submarine ridge, N sea mouth, crest ~1,400 ft deep) gates N overturning → Layer 8 job. Under steep profile a mild N coast needs ~+10–15 °C warming (NOT the +4 °C the retired flat profile implied).",
  "- **The Northern Sea Walls** (ring ridge 56°N crest ~2,000 ft + meridional ridges to the pole) partition the open polar ocean into the **Marisian / Torithic / Sironian** seas, each entered over a ~1,400 ft mouth. Nothing breaks the surface. Each sea: ~6–8 M sq mi, overflow **~9.5 Sv**, **18–20 W/m²** of drift heat.\n- **N coast temperatures (absolute, canon):** L/P north fjord **6.7 °C** annual / **1.9** winter · Sironia **6.2 / 1.3** · Maris **4.9 / 0.0** · Kal Torith **4.4 / −0.5**. Earth's Norwegian coast 5–8 / 3–6; drift-less Labrador 0–2 / −1.8. Cëaroi = northern Norway.\n- **RETIRED:** \"+10–15 °C above the zonal mean.\" With all three seas warmed there is no cold reference at that latitude and the anomaly cancels to <+2 °C. Quote absolute temperatures."),

 ("03_oceans_winds_currents_REFRESHER.md",
  "2. Sill overturning (Layer 8) → real N-coast temperatures.",
  "2. ~~Sill overturning → real N-coast temperatures.~~ **DONE (v14).** Open instead: tectonic origin of the meridional walls; the enclosed-basin abyssal water mass; L6/L7 re-run on v14."),

 # ---------------- 00 index -------------------------------------------------------------
 ("00_INDEX_AND_REVIEW.md",
  "- **The Sill's overturning** — which sets the real temperature of the northern coasts (a Layer 8 job).",
  "- ~~The Sill's overturning~~ — **resolved (v14)**: three walled seas, ~9.5 Sv each, northern coasts 4.4–6.7 °C annual. Now open: the tectonic origin of the meridional walls, and the abyssal water mass the enclosed basins imply."),

 ("00_INDEX_AND_REVIEW.md",
  "- **The world became more Earth-like when the star brightened, not less.** The steep temperature profile gave it a real polar zone, sea ice on an Earth-like margin, and a genuine reef band — but it also means the far north now *needs* a strong ocean-overturning (like Earth's Gulf Stream) to be habitable, where the old flat-profile world did not. Habitability of the northern shields is now contingent on the Sill.",
  "- **The world became more Earth-like when the star brightened, not less.** The steep temperature profile gave it a real polar zone, sea ice on an Earth-like margin, and a genuine reef band — but it also means the far north *needs* a strong ocean overturning to be habitable, where the old flat-profile world did not. That overturning now exists: the **Northern Sea Walls** (v14) partition the open polar ocean into three walled seas whose drifts carry the northern shields from a Labrador climate to a northern-Norway one. Habitability of the northern shields rests on sea-floor structure that no surface map shows."),
]

for fn, old, new in EDITS:
    p = os.path.join(BASE, fn)
    s = open(p, encoding="utf-8").read()
    n = s.count(old)
    if n != 1:
        sys.exit("FAILED %s: pattern found %d times, expected 1\n  %s" % (fn, n, old[:90]))
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
    print("edited %-42s (+%d chars)" % (fn, len(new) - len(old)))

print("\nall %d canon edits applied" % len(EDITS))
