# Cëaroi — Polar Sheets: Mountain Stamp Extraction (rev 2)

**Supersedes:** the texture-mask extraction used for the previous revision of this document. **Source:** `polar_stamps.json` (1,532 stamp records) and `polar_passes.json` (45 pass records), folded into `g6_elev.npy` / `g6_land.npy` / `g6_masks.npz`.

---

## 1. Why the old method was wrong

The polar sheets carry mountain stamps and nothing else — no terrain coloring, no vegetation, no roads. The old extraction treated the north's silver peaks and the south's white as a texture class, and on the south it used a local-roughness threshold that caught ice-sheet texture rather than drawn mountains.

That is a corrected error, not a refinement: the southern cap's white is ice **cover** over land, not high ground. A roughness threshold tuned to catch brushstrokes also catches the mottled texture of a painted ice sheet, and the old extraction could not tell the two apart. Every south-cap figure downstream of that extraction was measuring the wrong thing.

---

## 2. The new method

Both sheets are resampled to a common **4,096 px grid**, so **1 px = 2.147 mi** and stamp sizes are directly comparable between caps — the 8,192 px native export and the 4,096 px working grid are not the same resolution, and the rescale is what makes north and south commensurable at all.

**Land is segmented per cap**, because the two sheets do not share a palette:

- **North:** by hue. Olive land sits at B−R ≈ **−70** against teal water at **+32**, with the achromatic mountain stamps falling between the two and needing separate handling.
- **South:** by a blurred hue-and-value test plus a border-connectivity rule. Hue alone fails here — dense stamp clusters otherwise read as water, because a tight run of mountain glyphs has no exposed land color between them for a simple threshold to catch.

**Stamp bodies** are found by dark-stroke detection with a local-texture test that rejects the smooth coastal shading halo — the soft gradient an artist lays down at a coastline reads as dark in places but has none of a mountain stroke's local texture. **Individual glyphs** are then located by their snow-cap apex.

**Glyph size is measured only where it is measurable.** A cone's shape is scale-invariant — a big mountain glyph and a small one are the same drawing at different scale — so only its **extent** carries size information. Inside a dense chain, the foot of each glyph is painted over by the glyph drawn in front of it, so extent cannot be read there. Extent is measured on the glyphs whose foot is exposed — **59% of north stamps, 34% of south** — and each chain's scale is carried to its buried glyphs. That transfer is correct because a chain is brushed at one size: the artist does not vary brush size glyph-by-glyph within a run.

**Three other estimators were tried and rejected**, stated plainly because a null result is still a result:

| Estimator | Result |
|---|---|
| Ink-stroke spacing | R² = 0.07 north, 0.54 south — and the calibration constant disagreed by 2× between caps |
| Multi-scale template correlation | R² negative |
| Snow-cap area | R² = 0.42 north |

Only exposed extent survived.

---

## 3. What was found

**1,532 stamps.** Glyph sizes run **17–195 mi**, median **54 mi**. Chains were matched against the axes proposed in the previous revision of this document, and the match is good — **0.1 to 2.2 degrees** between the proposed axis and what the author actually drew.

| Range | Stamps | Mean size | p10–p90 | Band |
|---|---|---|---|---|
| Transpolar Spine | 558 | 62 mi | 26–120 | 8,000–12,000 ft |
| Far Escarpment | 288 | 65 mi | 32–94 | 2,500–5,500 ft |
| Peninsula Spine | 212 | 51 mi | 24–86 | 5,000–9,000 ft |
| Rift Shoulder | 123 | 43 mi | 28–70 | 3,000–5,000 ft |
| Kaldvik Range | 118 | 68 mi | 37–108 | 4,000–6,500 ft |
| Boreal Arc | 81 | 68 mi | 43–86 | 9,000–14,000 ft |
| Great Escarpment | 68 | 48 mi | 27–60 | 3,000–7,000 ft |
| Channel Island Ridge | 21 | 54 mi | 34–82 | 5,000–8,000 ft |
| Scattered singles | 63 | 25 mi | — | 1,800–4,200 ft |

### The calibration finding

This deserves its own subsection, because it is the one result that changed how the ranges get built.

**Between ranges, drawn stamp size does not track the proposed height bands.** Regressing band midpoint on mean stamp size gives **R² = 0.19** treating each range as one attempt, or **R² = 0.07** weighting each range by the number of stamps in it. Either way the relationship is weak. Two clean counter-examples make the point without needing the statistic: Kaldvik and the Boreal Arc are drawn at an identical mean size, **68 mi**, against bands of 5,250 and 11,500 ft — nearly a 2:1 spread in height at the same drawn size. The Far Escarpment is drawn large, **65 mi**, but carries the lowest band of all.

The size variation itself is real and large — every chain spans **3 to 4×** from its p10 to its p90 — it simply lives **within** each range rather than **between** them, which is exactly what brushing along a range while varying the brush produces. Ranges do not get bigger stamps because they are taller; individual glyphs within a range get bigger stamps because the artist varied the brush along its length.

The author was shown this and ruled: **each range keeps the height band derived from its tectonics, and glyph size sets position within that band.**

---

## 4. The author's four rulings, stated as canon

1. **Bands rule; size sets the profile within each band.** A range's height band comes from its tectonic type, not from its drawn stamp size — §3's calibration finding is why.
2. **Glyphs mark where the major mountains are and, by their density, where a range runs high.** Belt width, foothills and saddles come from the tectonic type of the belt, not from the ink.
3. **A gap of more than 60 mi in the stamp line is a deliberate pass, and the crest sags through it — deeper the wider the gap.** This is what makes the pass inventory in §6 authoritative rather than an artifact of gaps between individually-drawn glyphs.
4. **Dense stamping means a broad high massif: overlapping stamps raise a shared crest rather than making a comb of separate cones.** A cluster of glyphs is one landform, not many summits.

---

## 5. The tectonic geometry table

Each belt's width and flanks (miles), used to build the finished terrain from the stamp line and the tectonic type per ruling 2:

| Range | Type | Crest half-width | Seaward flank | Inland flank |
|---|---|---|---|---|
| Kaldvik Range | suture | 70 | 170 | 190 |
| Transpolar Spine | suture | 85 | 200 | 220 |
| Channel Island Ridge | suture | 55 | 130 | 140 |
| Boreal Arc | arc | 45 | 70 | 150 |
| Peninsula Spine | arc | 50 | 80 | 160 |
| Rift Shoulder | rift | 35 | 45 | 300 |
| Great Escarpment | rift | 40 | 50 | 330 |
| Far Escarpment | rift | 38 | 48 | 320 |

**The asymmetry is the tectonics, not an accident.** Escarpments and arcs have a steep seaward face and a long gentle backslope — a rift-flank scarp or a subduction arc is steep on the side facing the ocean and sheds gradually into the interior behind it. Sutures are near-symmetric: two collided masses meeting head-on build a crest with no preferred direction to lean.

---

## 6. The pass inventory

**45 passes wider than 60 mi.** Each is classified by how high the crossing stands relative to its range's crest: **1 open ground, 21 scattered peaks, 23 high col.**

Crossing heights were found by flooding — the lowest level at which the ground on the two sides connects — not by assuming a straight chord between the flanking peaks, because these arcs curve hard enough that a chord would cut across high ground the actual pass avoids, or miss a lower crossing off the direct line.

| Cap | Range | Lat | Lon | Width (mi) | Crossing | Kind |
|---|---|---|---|---|---|---|
| N | Kaldvik Range | 66.3°N | 90.4° | 185 | 3,198 ft | scattered peaks |
| N | Boreal Arc | 55.6°N | 211.6° | 158 | 8,280 ft | scattered peaks |
| S | Great Escarpment | 75.4°S | 267.1° | 124 | 3,260 ft | scattered peaks |
| S | Far Escarpment | 68.5°S | 41.5° | 119 | 2,173 ft | open ground |
| N | Boreal Arc | 60.0°N | 212.6° | 118 | 8,293 ft | scattered peaks |
| S | Great Escarpment | 74.6°S | 256.1° | 115 | 2,818 ft | scattered peaks |
| S | Transpolar Spine | 81.3°S | 254.5° | 112 | 6,814 ft | scattered peaks |
| N | Boreal Arc | 54.6°N | 213.0° | 101 | 10,110 ft | high col |
| S | Far Escarpment | 77.8°S | 358.3° | 96 | 2,648 ft | scattered peaks |
| S | Transpolar Spine | 79.4°S | 220.4° | 94 | 5,933 ft | scattered peaks |
| S | Transpolar Spine | 78.7°S | 264.9° | 93 | 7,077 ft | scattered peaks |
| S | Peninsula Spine | 68.1°S | 130.8° | 92 | 6,738 ft | high col |
| S | Peninsula Spine | 71.8°S | 122.7° | 89 | 4,232 ft | scattered peaks |
| S | Transpolar Spine | 79.0°S | 271.8° | 88 | 8,478 ft | high col |
| S | Transpolar Spine | 77.9°S | 191.4° | 87 | 8,290 ft | high col |
| S | Peninsula Spine | 69.3°S | 119.8° | 85 | 5,548 ft | scattered peaks |
| S | Far Escarpment | 68.5°S | 53.8° | 83 | 2,387 ft | scattered peaks |
| S | Transpolar Spine | 74.3°S | 228.7° | 82 | 6,429 ft | scattered peaks |
| S | Peninsula Spine | 69.6°S | 132.4° | 74 | 6,361 ft | high col |
| N | Boreal Arc | 53.6°N | 214.0° | 73 | 8,853 ft | high col |
| S | Far Escarpment | 69.2°S | 54.1° | 73 | 3,437 ft | scattered peaks |
| S | Peninsula Spine | 68.9°S | 123.6° | 72 | 6,264 ft | high col |
| S | Far Escarpment | 74.6°S | 26.7° | 71 | 3,760 ft | scattered peaks |
| S | Transpolar Spine | 77.1°S | 317.6° | 71 | 8,461 ft | high col |
| N | Kaldvik Range | 63.6°N | 87.6° | 70 | 4,155 ft | high col |
| S | Transpolar Spine | 83.1°S | 282.7° | 70 | 7,793 ft | high col |
| S | Transpolar Spine | 80.6°S | 229.1° | 69 | 6,165 ft | scattered peaks |
| S | Transpolar Spine | 81.4°S | 224.9° | 69 | 9,143 ft | high col |
| S | Peninsula Spine | 71.4°S | 115.4° | 68 | 6,061 ft | high col |
| S | Transpolar Spine | 76.8°S | 310.3° | 68 | 5,393 ft | scattered peaks |
| N | Boreal Arc | 60.2°N | 204.0° | 67 | 12,936 ft | high col |
| S | Peninsula Spine | 69.7°S | 138.3° | 66 | 4,709 ft | scattered peaks |
| S | Transpolar Spine | 77.5°S | 236.0° | 66 | 9,801 ft | high col |
| N | Kaldvik Range | 61.7°N | 85.6° | 65 | 5,446 ft | high col |
| S | Transpolar Spine | 75.8°S | 321.5° | 65 | 8,921 ft | high col |
| S | Far Escarpment | 69.3°S | 60.7° | 64 | 2,821 ft | scattered peaks |
| S | Great Escarpment | 74.9°S | 253.4° | 64 | 3,809 ft | scattered peaks |
| S | Transpolar Spine | 79.0°S | 280.8° | 63 | 9,345 ft | high col |
| N | Kaldvik Range | 54.9°N | 99.7° | 62 | 4,646 ft | high col |
| S | Peninsula Spine | 71.0°S | 118.2° | 62 | 6,997 ft | high col |
| S | Far Escarpment | 69.2°S | 57.8° | 61 | 2,719 ft | scattered peaks |
| N | Kaldvik Range | 60.8°N | 87.5° | 60 | 5,085 ft | high col |
| N | Kaldvik Range | 58.6°N | 95.1° | 60 | 5,597 ft | high col |
| N | Rift Shoulder | 63.3°N | 8.0° | 60 | 3,403 ft | high col |
| S | Transpolar Spine | 76.0°S | 238.1° | 60 | 9,196 ft | high col |

**What it means for travel.** The Far Escarpment and the Great Escarpment are genuinely permeable: every crossing on both sits at **2,100–3,800 ft**, low enough that a rift-flank scarp with a long gentle backslope does not stop foot or pack traffic. The other ranges are walls. The Boreal Arc's widest gap, at 158 mi the second-widest pass on either sheet, still crosses at **8,280 ft** — there is no low way through an active volcanic arc, wide gap or not. The Transpolar Spine is the same story at greater length: most of its 15 gaps are high cols above **7,000 ft**, and only three drop below 6,000. A suture range this large does not hand you an easy way across just because the stamp line happens to thin out somewhere.

---

## 7. Resulting terrain

| | North cap | South cap |
|---|---|---|
| Land | 7.06 M sq mi | 15.34 M sq mi |
| Mean elevation | 1,117 ft | 4,345 ft |
| Highest | 13,035 ft | 11,676 ft |

The south cap is dominated by the ice dome — see `CEAROI_WORLD_REFERENCE.md` §2 for why its mean elevation runs four times the north cap's despite its own highest point being the lowest of any drawn region: the surface being averaged is the ice, not the bedrock under it.

**The south cap's land area grew substantially from the previous extraction** — 11.95 to 15.41 M sq mi of icecap — because the old water test misclassified dense stamp clusters as sea (§1). Ground the old method called ocean is, under the corrected extraction, ice-covered land.

---

## 8. Open items

1. **The south polar export is 8,192 × 8,192, not the 16k the author believed.** A 16k south export would resolve the smaller stamps better and is worth re-exporting — the south cap's exposed-foot rate (34%, against the north's 59%) is partly a resolution problem, not only a stamp-density one.
2. **The scattered-singles band (1,800–4,200 ft) was assigned by me, not by the author, and should be ruled on.** Every other band in §3 traces to a named range's tectonics (§5); the 63 scattered singles have no range and no tectonic type to derive a band from, so the figure stands until the author confirms or corrects it.

---

*Data: `polar_stamps.json`, `polar_passes.json`. Feeds: `CEAROI_WORLD_REFERENCE.md` §2 (topography table, by-region breakdown), `g6_elev.npy` / `g6_land.npy` / `g6_masks.npz`.*
