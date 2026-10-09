# Author ruling R120 (2026-10-02): the fjord scale and the NEW ORDER OF WORK

Recorded by the integrator. Chain: … R118 → R119 → **R120**.

> *"D, however, before proceeding the fine grain texture fixes need to finish. The order should be, medium updates including removing
> combs/excess artificial territory, and fixing grading (this is when I will identify additional fjord districts for Kal torith, Maris,
> Sironia and ela tarem) including items from, /C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/s12v2
> audit/AUDIT_REPORT_v1.md ask for clarifications and confirmations as needed. When that finishes, fjords will be carved to meet the sea,
> then proceed with bathymetry rollout following items from /C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi
> Worldbuilding/ChatGPT/bathymetry_creation_instructions_20260925/BATHYMETRY_CREATION_INSTRUCTIONS.md.*
>
> *The next steps will be converting this data into standard GIS/topo data standards per a plan built elsewhere before proceeding with
> final layers and the tuning feedback loop"*

## R120-1 — the fjord scale (ADQ-190): **(d)**

- **LP and Kethara:** minimum drainage area 1,500 km² (LP 160 fjords, Kethara 82).
- **Kal Torith and Arisca-Ulthwain:** 500 km² (Kal Torith 9, Arisca-Ulthwain 21).
- **Branch threshold:** 200 km² everywhere.

*(impl)* The new fjord districts the author adds on Kal Torith, Maris, Sironia and Ela Tarëm (R120-2) are scaled when they are defined. The
recommended defaults are 500 km² on the small-cell sheets (Kal Torith, Maris, Sironia) and 1,500 km² on Ela Tarëm.

## R120-2 — THE ORDER OF WORK (supersedes R114-10's order)

1. **The medium update, first.**
   - Remove the combs and excess artificial terrain.
   - Fix the grading.
   - Work through the items of `ChatGPT/s12v2 audit/AUDIT_REPORT_v1.md` (findings 1–6, plans A/B) and of
     `ChatGPT/s12v2 audit/medium_handoff_v1/`.
   - Include the R117 additions: passes as raised high plains (R117-7), outlets for large mountain basins (R117-9), and LP-level fjord
     detail on every fjord coast (R117-10).
   - During this step **the author identifies additional fjord districts** for Kal Torith, Maris, Sironia and Ela Tarëm.
   - The integrator asks for clarifications and confirmations as needed.
2. **Then the fjords are carved to meet the sea.** This is R117-1 at the R120-1 scale, on the repaired terrain, on every fjord district,
   including the new ones.
3. **Then the bathymetry rollout**, following `ChatGPT/bathymetry_creation_instructions_20260925/BATHYMETRY_CREATION_INSTRUCTIONS.md`.
4. **After that: conversion to standard GIS / topographic data standards**, per a plan the author builds elsewhere. Then come the final
   layers and the tuning feedback loop.

*(impl)*
- This matches the medium package's own physical order: repairs → fjord bed / wet mask → terrain-derived routing → collapse and integrity →
  reassembly. It also matches its fjord contract, which extracts candidates from the post-naturalness, post-glacial terrain.
- The **base stitch b2 is deferred** until steps 1–2 are done, and the stitch is then rebuilt on the repaired, fjord-carved sheets. b1 stays
  the record and the frozen baseline the medium update starts from: the F80 / F81 candidates plus the four clip coasts.
- The bathymetry front (F83–F95), the tile engine v3, the T0 trench rules (folded into B-2, R117-3), the reef widths (R119-1) and stitch lib
  v2 (F97) all carry forward unchanged.
- R118 governs the work: the integrator designs, and asks permission per Opus design task; Sonnet 5 runs and checks; nothing is installed
  without asking (R119-2).
