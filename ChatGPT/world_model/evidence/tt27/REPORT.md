# Trunk-rooted tiles for two LP coastal drainage strips

P12 now has tile plans along its 240.29 km eastward outlet and P14 along its 628.06 km northeastern outlet. Both routes reach their previously verified native ocean cells at exactly 0 m. Each finite land cell belongs to the tile containing the first trunk station it drains into. Only that tile writes its elevation. Neighbouring tiles read overlapping terrain for their stencils. The R127 source and shore decisions, R117-9 outlets and 23 November trunk-rooted tile ruling govern these trials. [Source lookup and two-span construction](build_r1/out/TILES.json) · [Original outlet geometry and protected ground](../bc27/REPORT.md)

| Basin | Trial span | Read halo | Tiles | Owned native cells | Cells read by multiple tiles | Shared drainage exits |
|---|---:|---:|---:|---:|---:|---:|
| P12 | 30 km | 1 cell | 9 | 860 | 108 | 8 |
| P12 | 80 km | 3 cells | 4 | 860 | 106 | 3 |
| P14 | 30 km | 1 cell | 21 | 1,917 | 290 | 20 |
| P14 | 80 km | 3 cells | 8 | 1,917 | 314 | 7 |

Both seaward and inland assembly reproduced every previously saved elevation. A separate reader traced the steepest descent from each cell, recovered its first trunk station and verified that each upstream tile has exactly one drainage crossing into its downstream neighbour. The tiles agree on the elevations of all 38 crossing receivers. The two ocean contacts lie at native row/column 3344/6332 and 3085/6423 respectively. [Independent outlet, ownership and seam measurements](check_r1/out/CHECK.json)

Use a `district-carver-lp-basin-corridor-v1` request with `native_bbox: null` and `tile_plan: {"span_km": 30, "halo_cells": 1}` for the 30 km plan. The district entry returns the tile index and downstream relationships. The saved journal payload includes the owner and first receiving station for each cell. `world_model.trunk_tiles.read_trunk_tile` selects the elevations, write mask and read mask for an individual tile. Spans and halo sizes in this proof are engineering choices.

The restart test interrupted the 21-tile P14 run after publishing its terrain payload and before publishing its journal commit. Recovery produced the same 35,590-byte terrain payload and 9,733-byte commit as the uninterrupted run. [Interrupted publication and recovered hashes](restart_r1/out/RESTART.json)

These are native drainage strips, with receiving stages and grades from the bounded corridor builds. If every native trunk station is retained, subdividing the actual river segments to at most 50 m requires 4,888 intervals on P12 and 12,685 on P14. Fine bed, banks, full catchments and neighbouring district surfaces still require construction.
