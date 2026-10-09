### ela_tarem: island contract v18 (et_v20_s225_t)

matching: 128/128 inventory rows matched on partition_20260925_v17e_ela_tarem (partition_same True); fallback matches 0; unmatched rows 0; unmatched partition bodies 0; excluded {'not_eligible': 110, 'authored_exception': 0, 'lake_island': 0}; contract bodies 14, built 14, skipped []

texture count {'busy': 2, 'medium': 5, 'low': 7} share {'busy': 0.143, 'medium': 0.357, 'low': 0.5} area share {'busy': 0.886, 'medium': 0.054, 'low': 0.059}; levels min/p50/max [448.8, 1048.7, 2391.6]; designed cover min/p50/max [0.26, 0.531, 0.609]; large+massive by class {'2000': 3, '2500': 1}; cells 326514; fjord cells taken 0; lone-cluster cells taken 89560

| body | gazetteer | name | bin | km2 | class m | inv top m | level m | blocks (levels) | cover target | core designed | texture | cells | stamps px | fjord/lc taken | v17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 13 | ELA_TAREM-ISL-001 | Majoranas | massive | 1,231,134 | 2000 | 1874 | 1884 | 2->1 (1884/1864) | 0.37 | 0.60* | busy | 284,684 | 52,376 | 0/89,560 | >= ISL_MAX_KM2 (v17 measure) |
| 40 | ELA_TAREM-ISL-003 | Farin Island | large | 70,336 | 2000 | 1983 | 1966 | 2->3 (1966/1739) | 0.55 | 0.60* | low | 7,701 | 13,058 | 0/0 | v17 island group 20040 |
| 38 | ELA_TAREM-ISL-004 | Doras Minor | large | 44,394 | 2500 | 2326 | 2392 | 2->1 (2392/2233) | 0.49 | 0.60 | medium | 12,450 | 0 | 0/0 | v17 island group 20038 |
| 12 | ELA_TAREM-ISL-006 | Joras Island | large | 27,267 | 2000 | 1814 | 1808 | 2->1 (1808/1776) | 0.58 | 0.60 | medium | 7,361 | 0 | 0/0 | v17 island group 20012 |
| 121 | ELA_TAREM-ISL-007 | - | medium | 10,180 | 1200 | 1191 | 1174 | 2->1 (1174/1059) | 0.31 | 0.52 | busy | 5,827 | 0 | 0/0 | v17 island group 20121 |
| 116 | ELA_TAREM-ISL-011 | - | medium | 5,430 | 1200 | 1086 | 1081 | 1->1 (1081) | 0.31 | 0.38 | low | 1,956 | 0 | 0/0 | v17 island group 20116 |
| 119 | ELA_TAREM-ISL-010 | - | medium | 4,806 | 1200 | 1034 | 1016 | 1->1 (1016) | 0.42 | 0.51 | low | 2,403 | 0 | 0/0 | v17 island group 20119 |
| 124 | ELA_TAREM-ISL-008 | - | medium | 3,770 | 1200 | 1089 | 1111 | 1->1 (1111) | 0.41 | 0.57 | medium | 2,980 | 0 | 0/0 | v17 island group 20124 |
| 113 | ELA_TAREM-ISL-012 | - | small | 1,918 | 500 | 436 | 449 | 2->1 (449/422) | 0.46 | 0.56 | low | 628 | 0 | 0/0 | v17 island group 20113 |
| 72 | ELA_TAREM-ISL-013 | - | small | 562 | 500 | 460 | 470 | 1->1 (470) | 0.39 | 0.54 | medium | 176 | 0 | 0/0 | v17 island group 20072 |
| 34 | ELA_TAREM-ISL-015 | - | small | 452 | 500 | 463 | 453 | 1->1 (453) | 0.41 | 0.50 | low | 125 | 0 | 0/0 | v17 island group 20034 |
| 102 | ELA_TAREM-ISL-020 | - | small | 157 | 500 | 470 | 464 | 1->1 (464) | 0.40 | 0.49 | low | 50 | 0 | 0/0 | v17 island group 20102 |
| 120 | ELA_TAREM-ISL-019 | - | small | 123 | 500 | 470 | 457 | 1->1 (457) | 0.43 | 0.60 | medium | 64 | 0 | 0/0 | v17 island group 20120 |
| 126 | ELA_TAREM-ISL-016 | - | small | 110 | 500 | 477 | 481 | 2->1 (481/440) | 0.36 | 0.44 | low | 109 | 0 | 0/0 | v17 island group 20126 |

by class: {2000: 3, 500: 6, 2500: 1, 1200: 4}; over 3000 m: 0; above class: 0; exact at class: 0; capped cores: 2

### plain kept (v17's island recipe): 4 of 18 (share 0.2222; target 4; pool 17)

| body | gazetteer | name | bin | class m | texture | km2 | draw | v17 island cells |
|---|---|---|---|---|---|---|---|---|
| 6 | ELA_TAREM-ISL-002 | Kamsanding | large | 2000 | medium | 121,048 | 0.082 | 32,501 |
| 122 | ELA_TAREM-ISL-005 | - | medium | 1200 | medium | 19,685 | 0.799 | 12,327 |
| 115 | ELA_TAREM-ISL-009 | - | medium | 1200 | low | 6,945 | 0.039 | 2,453 |
| 92 | ELA_TAREM-ISL-014 | - | small | 500 | low | 413 | 0.142 | 130 |

not in the pool: {"v17's island loop does not build it (>= ISL_MAX_KM2 or < ISL_MIN_PX by v17's measure)": 1}
strata: {"large/low": {"pool": 1, "kept": 0}, "large/medium": {"pool": 3, "kept": 1}, "medium/busy": {"pool": 1, "kept": 0}, "medium/low": {"pool": 3, "kept": 1}, "medium/medium": {"pool": 2, "kept": 1}, "small/low": {"pool": 5, "kept": 1}, "small/medium": {"pool": 2, "kept": 0}}
