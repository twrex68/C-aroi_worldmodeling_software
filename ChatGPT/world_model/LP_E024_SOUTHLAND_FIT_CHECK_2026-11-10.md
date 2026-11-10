# LP-E024 Southland footprint: fit check against the A1 bank, 10 November 2026

**Status: evidence and options for the author; nothing changed.** This answers finding 3 of the 10 November review of PR 11 ("the Southland reference may not be plains"). It is a read-only comparison. No acquisition, mask, terrain attempt or comparison layout was used; the exclusion-mask round remains HELD.

## Method

The retained 25 m grid `nz_southland_downs_50km.npz` (50 x 50 km, north-up: the transform's row step is -25 m) and the retained 25 m grids of the four qualified A1 references with 50 km views (nebraska_loess, kansas_west, georgia_plain, iowa_till) were cut into 5 x 5 km blocks (200 x 200 cells, 100 blocks each). Per block: local relief (98th minus 2nd percentile of height) and slope RMS (first differences at 25 m). The **A1 envelope** is the central 95 percent of the reference blocks. Script: `v3_new_world/modeling/scripts/_scratch/southland_a1_fit_check_20261110.py`; it ran unowned and read-only in 0.7 s, writing no payload beyond this document.

Limitation: the envelope uses the four US references only (the Uruguay and Spanish anchors have no retained 50 km grids at 25 m), so it is a US-weighted reading of A1, not a definition of it.

## Results

| Grid | block relief p5 / p50 / p95 (m) | slope RMS p5 / p50 / p95 |
|---|---|---|
| nebraska_loess | 26.1 / 42.5 / 58.8 | 0.037 / 0.056 / 0.070 |
| kansas_west | 21.2 / 37.0 / 56.4 | 0.025 / 0.049 / 0.081 |
| georgia_plain | 26.0 / 32.7 / 40.0 | 0.037 / 0.043 / 0.048 |
| iowa_till | 28.9 / 41.2 / 58.8 | 0.050 / 0.076 / 0.101 |
| **nz_southland_downs** | **17.5 / 98.5 / 400.4** | **0.022 / 0.125 / 0.306** |

A1 envelope: block relief 23.9-59.3 m, slope RMS 0.027-0.097.

Southland: **13 of 100 blocks lie inside the envelope, 73 are rougher, 14 flatter.** No square sub-window does much better: the best 20 km sub-window is 50 percent A1-like, the best 30 km 22 percent, and the whole 50 km view 13 percent.

Block map, north row first (`.` inside the A1 envelope, `#` rougher, `_` flatter):

```
_####.._##
#######.##
#########.
##########
_#########
_#########
_.########
_.#.######
___..#####
__...__._#
```

Block relief (m), north row first:

```
 20  207  320  311   69   37   55   16  165  217
145  221  395  402  450  267   67   46   83  128
145  189  325  373  390  336  373  283   78   59
103   86  240  351  263  236  260  244  446  488
 18   64   68  156  412  342  297  400  300  288
 12  156   78  110  340  370  372  203   70   76
 12   51  138   67  171  269  299   64   94   62
 17   32  188   39   94   83   65   70   83  266
 21   13   21   46   56   63   58   89   62  209
 18   18   33   31   26   23   22   53   22  134
```

Reading: the window is centred on hill country (block relief 200-490 m through its middle and north-east, consistent with the Hokonui Hills), while the A1-like and flatter ground lies along the western edge and the southern 10 km, opening onto the Southland Plains beyond the window.

## Conclusion

As acquired, the 46.1 S 168.6 E footprint does not express the rolling-dendritic-plains signature of the bank it was approved for; only about 13 percent of it does, and that portion is too small and fragmented for the composition unit. The acquisition itself is sound (the review found its numerics correct); the issue is the footprint's position.

## Options for the author

1. **Re-centre on the Southland Plains (recommended).** Move about 25-30 km south, to roughly 46.35 S 168.50 E, where the southern blocks show A1-range relief. Run this same check on the provider's coarse overview before re-acquiring, and exclude Invercargill's urban area if the window reaches it. Same provider and source; a footprint change needs your re-approval.
2. **Keep the acquired footprint for a different category.** Its hill country (block relief 100-490 m) may suit a hill or uplands bank (for example a rounded-uplands category once that split is confirmed). Reuse across categories needs your flag.
3. **Qualify only the A1-like blocks.** About 325 km2 in fragments; below a useful composition size, so not recommended.

Options 1 and 2 can be combined: re-centre for A1 and retain the existing acquisition for a future hill category.
