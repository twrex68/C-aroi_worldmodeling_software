# Dry terrain along the northeastern drawn river

The four level-plain blocks now have 264,523 new 50 m dry bank heights over 613.809982 km². Every cell descends into the constructed river. A total of 12,556 direct downhill steps cross from land into water at 11,313 distinct receiving positions. The combined two-band VRT preserves all 8,162,927 existing riverbed and water-surface positions, with the dry heights available in the terrain band. [Open terrain with water](F:/LP-terrain/terrain/northeastern-drawn-river/river-banks-v1/river-and-banks.vrt) · [Installed products](F:/LP-terrain/releases/northeastern-river-dry-banks-v1.json) · [Independent joined GIS readback](readback_r2/out/CHECK.json)

| Block | Dry samples | Dry area, km² |
| --- | ---: | ---: |
| 23/71 | 113,533 | 261.391 |
| 23/73 | 65 | 0.150 |
| 24/73 | 101,068 | 235.280 |
| 24/74 | 49,857 | 116.988 |

Each bank runs from the actual wet edge up to the regional plain crest. Local shore curvature varies the bank width. Small dry hollows taper out at the toe and shoulder. Twenty-three cells needed small adjustments to connect downslope, with the largest at 0.0471 m. Construction used the source geography, signed regional ground and exact D-115 plain ownership after looking up LP-E025 and the channel head and outlet. Existing terrain, the independent shore of the lake, the marine receiving cells and named feature footprints retain their ownership. Two different 50 m chart sizes reproduced the same bank in their common interior. [Native ownership](survey_r1/out/SURVEY.json) · [Bank shape and fixtures](fixtures_r1/out/FIXTURES.json) · [Dry terrain](banks_r1/out/BANKS.json)

Of the 37,107 cell edges around the freshwater footprint, 14,341 meet this bank and 91 meet earlier built dry terrain. The remaining 22,675 have adjoining ground assigned to D09 in LP-E025, D13 in LP-E038, or D17 in LP-E061, including boundaries at the donor lake, other water and areas reserved for existing construction. The shoreline census identifies the block for each outstanding group. It found no prior dry land at the wetted side of these edges and no double counting between the new and historical dry products. The raster-edge lengths follow the pixel staircases. The basin divides between the two authored outlets remain broader district terrain work. [Independent shore coverage and named owners](shore_r2/out/SHORE.json)

The initial GIS reader exited before creating its receipt because a script-local import was unavailable when reached through the earlier export module. The independent reader now defines the required raster metadata directly and reopened the installed tiles and VRT with all elevations exact. The numerical restart and compact receiver codes are retained with the F-drive release.
