# Derivation 46 — The uplift-field builder (Stage C; architecture §C; R84-2, R85)

## Physical target
- Stage D grows each mountain range by landscape evolution: uplift balanced by stream-power incision and hillslope
  diffusion. The balance goes to steady state, then a per-range rescale brings the crests to the envelope.
- The uplift and erodibility PATTERN decides the drainage organisation that comes out of it:
  - a single divide on a cordillera's medial axis;
  - a high hinterland behind a front;
  - folded ridges in trellis country;
  - horsts and basins;
  - a quiet plateau top with a dissected rim.
- Stage C builds those patterns, dimensionless, from the drawing (ranges, classes), the approved dome prior (v13),
  the districts (family per 96-px block) and OP-STRUCT (the structural direction theta and its coherence).
- Magnitudes (U0 m/yr, K_alp) are not set here. They are Stage D's pilot candidates, judged against the Stage A
  anchors (`rf1/dem_anchors_20260924_v1`).

## Method (code `scripts/l3_uplift_field_v1.py`)
- **Priors, per connected component of each class** (range 4, lone 5, hill 6):
  - p = the v13 dome normalised 0..1 (component min to max);
  - q = the distance from the component edge normalised 0..1.
- **Family per pixel.** The district class of its block. A mountain or hill pixel in a non-mountain block (a
  range edge spilling into a plain block) takes the nearest mountain-family block.
- **The recipes** (family → u_shape; k_mult) are listed in the producer docstring and follow the architecture's
  §C table.
- **Fabric.** A non-periodic value noise (12 km, 3 octaves) modulates u by ±0.12, weighted by the OP-STRUCT
  coherence, on the alpine, fjord and himalayan families.
- **Low start.** Inside the mountain classes, the surface starts at base + 0.12 × (dome − base) + 5 m noise. That
  seeds the divide on the dome's medial axis. Everything else starts at the heights of record (partition v17's
  shore-adjusted heights).
- **Ceilings.**
  - Ranges: the v13 envelope per owner (R18/R22/ADQ-14). Under R85 ADQ-75 this is the height the peaks reach.
  - Lones: the record dome, which keeps one summit per lone (the authored identity).
  - Hills: the record + 100 m (R19 variance).
- **Protect.** Water classes plus the v13 protection bits (lakes, channels, rift floor and rim, cliff arcs, passes,
  margins).
- **Outlets.** Water plus the sheet border.

## Constants (candidates, judged on the Stage D plates)
| constant | value | basis |
|---|---|---|
| alpine prior exponent | 1.5, floor 0.15 | proof v3–v7 (S11) |
| himalayan front | peak at q = 0.2 (width 0.12), shelf 0.6 | architecture §C; front on every edge (simplification, see limitations) |
| cordillera | q^1.2 | a single medial crest |
| trellis fold wavelength | 12 km, amplitude 0.5 | Appalachian V&R ridge spacing ~5–15 km (the Stage A window) |
| basin-and-range block spacing | 28 km | Basin and Range horst spacing ~25–35 km (the Stage A window) |
| k_mult | dissected 3, trellis 0.7, plateau top 0.5 / rim 2, hills 2 | architecture §C |
| low-start fraction | 0.12 | proof v3 |

## LP result (scratch validation)
- Mountain pixels by family:

| family | pixels |
|---|---|
| himalayan (LP-E008) | 1.76M |
| alpine | 0.94M |
| fjord | 0.45M |
| plateau | 93k |
| dissected | 92k |
| rocky coast | 39k |
| basin-and-range | 37k |
| rift | 6k |

- 11 ranges are tabled, and 0 range pixels lack an owner envelope.
- Range and lone pixels are unprotected except 50 lone pixels (channels). The class-11 margins (700k px) stay
  protected, as in v14. They act as a fixed foothill apron that the range drainage crosses.
- LP's loader glacial flag is empty. The fjordland glacial chunks live in `glacial_overlay_20260920_v1` (R33), and
  Stage E must read that overlay.

## Limitations
- The himalayan front peaks near EVERY edge of the component, not only the foreland side. The side would need the
  L2 subduction polarity per range, which is an open datum. For LP-E008 (R35: "the Lishan continent subducting
  west under Palantine"), the thrust front would face the downgoing Lishan side. That reading is to be confirmed
  by the author before the front is made one-sided.
- Cordillera windward asymmetry is deferred until the wind decisions (ADQ-67..69).
- The margins' fixed heights set a local base level for the range valleys.
